"""x86 süreç, FAT32 ve yerel TCP kaynaklarının ömrünü QMP ile ölç."""
import argparse
from pathlib import Path
import re
import struct
import time

from dalga12_kahin import boot, fsck, wait_for
from surec_imaj import imajlar
from surec_kahin import SurecConsole


YOL = '/ev/bin/omur.elf'
ISTEM = b'KABUK_HAZIR\n'


def sayaclar(c, *, bosta=False):
    c.q.call('stop')
    try:
        # Bir kesme sırasında geçici tahsisleri canlı kaynak olarak sayma.
        if bosta and 'HLT=1' not in c.q.call('human-monitor-command', {'command-line': 'info registers'}):
            return None
        taban = c.symbols['__heap_start']
        uzunluk = c.heap()
        heap = c.mem(taban, uzunluk)
        p = c.sayi('kem_bos')
        bos = 0
        goruldu = set()
        while p:
            assert taban <= p <= taban + uzunluk - 16 and not (p & 15)
            assert p not in goruldu, ('serbest liste döngüsü', hex(p))
            goruldu.add(p)
            boy, sonraki = struct.unpack_from('<QQ', heap, p-taban)
            assert 16 <= boy <= taban + uzunluk - p and not (boy & 15)
            bos += boy
            p = sonraki
        assert bos <= uzunluk
        sk = c.sayi('sk_alan')
        soketler = sum(bool(int.from_bytes(c.mem(sk+i*53248, 8), 'little'))
                       for i in range(16))
        return (uzunluk-bos, c.bos_cerceve(), c.sayi('kxs_havuz_dolu'),
                soketler, int.from_bytes(c.mem(c.symbols['ag_tcp_etkin'], 4), 'little'))
    finally:
        c.q.call('cont')


def komut(c, kip, adet, sure, *, tur_butcesi=None):
    hedef = YOL if kip == 'surec' else '/ev/omur.tmp'
    ms = time.monotonic()
    ek = ' ornekle' if tur_butcesi is not None else ''
    c.input(f'calistir {YOL} {kip} {adet} {hedef}{ek}')
    ornekler = []
    if tur_butcesi is not None:
        for tur in (10, 40):
            etiket = f'OMUR ORNEK {tur}\n'.encode()
            def ornek_geldi():
                cikti = c.output()[len(c.expected):]
                assert not cikti.endswith(ISTEM), cikti
                return etiket in cikti
            wait_for(c.p, ornek_geldi, seconds=sure)
            ornekler.append((c.sayi('kxs_pid_son'), sayaclar(c)[0]))
            c.vurus('spc')
    son = wait_for(c.p, lambda: b if (b := c.output()[len(c.expected):]).endswith(ISTEM) else None,
                   seconds=sure)
    etiket = f'OMUR {kip} {adet}\n'.encode()
    assert etiket in son and re.search(rb'\[omur.elf pid=\d+ cikis=0\]\n', son), son
    c.expected += son
    print(f'OMUR {kip} {adet} {time.monotonic()-ms:.2f} sn', flush=True)
    if ornekler:
        (pid1, ilk), (pid2, son) = ornekler
        assert pid1 == pid2
        fark = son - ilk
        print(f'OMUR CANLI {kip} pid={pid1}: {ilk} -> {son} bayt, '
              f'{fark / 30:.1f} bayt/tur (sınır {tur_butcesi})', flush=True)
        assert fark <= 30*tur_butcesi, (kip, ilk, son)


def karisik(c, saniye):
    def son(yanit):
        assert b'KARISIK_OK\n' in yanit and b'DF ' in yanit, yanit
        for kip in ('surec', 'dosya', 'tcp'):
            assert f'OMUR {kip} 5\n'.encode() in yanit, yanit
        assert len(re.findall(rb'\[omur\.elf pid=\d+ cikis=0\]\n', yanit)) == 3, yanit

    c.run('calistir -e /ev/bin/karisik.ks', son)
    wait_for(c.p, lambda: c.mem(c.symbols['ag_tcp_etkin'], 4) == bytes(4), seconds=10)
    once = sayaclar(c)
    bas = time.monotonic()
    turlar = 0
    while time.monotonic()-bas < saniye:
        c.run('calistir -e /ev/bin/karisik.ks', son)
        wait_for(c.p, lambda: c.mem(c.symbols['ag_tcp_etkin'], 4) == bytes(4), seconds=10)
        turlar += 1
    sonra = sayaclar(c)
    print(f'KARIŞIK {time.monotonic()-bas:.2f} sn {turlar} tur '
          f'heap/çerçeve/süreç/soket/TCP {once} -> {sonra}', flush=True)
    assert turlar and sonra[1:] == once[1:], (turlar, once, sonra)


def kos(w, adet, kipler, karisik_saniye, isinma, betik, tur_butcesi=None):
    programlar = {'omur.elf': (w/'omur.elf').read_bytes()}
    if karisik_saniye:
        programlar['karisik.ks'] = betik.read_bytes()
    usb, nvme, sata = imajlar(w, programlar)
    ag = ('-netdev', 'user,id=n0,restrict=on', '-device', 'e1000,netdev=n0')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        if karisik_saniye:
            karisik(c, karisik_saniye)
        for kip in kipler:
            if tur_butcesi is not None:
                komut(c, kip, adet, 1200, tur_butcesi=tur_butcesi)
                continue
            komut(c, kip, isinma, 1200)
            tcp_bos = lambda: c.mem(c.symbols['ag_tcp_etkin'], 4) == bytes(4)
            wait_for(p, tcp_bos, seconds=10)
            once = sayaclar(c)
            pid = c.sayi('kxs_pid_son')
            komut(c, kip, adet, 1200)
            wait_for(p, tcp_bos, seconds=10)
            sonra = sayaclar(c)
            print(f'OMUR KAYNAK {kip}: heap/çerçeve/süreç/soket/TCP {once} -> {sonra}', flush=True)
            assert once == sonra, (kip, once, sonra)
            if kip == 'surec':
                assert c.sayi('kxs_pid_son') == pid+adet+1
        c.shutdown()
    fsck(w, usb[1], 'omur')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--adet', type=int, default=1000)
    p.add_argument('--isinma', type=int, default=5)
    p.add_argument('--kip', action='append', choices=('surec', 'dosya', 'tcp', 'boru'))
    p.add_argument('--karisik-saniye', type=int, help='betik yükünün süresi (1..1800)')
    p.add_argument('--betik', type=Path, default=Path('tests/drivers/karisik.ks'))
    p.add_argument('--tur-butcesi', type=int, help='tek süreçte tur başına canlı heap sınırı (bayt)')
    a = p.parse_args()
    if not 1 <= a.adet <= 1000 or not 1 <= a.isinma <= 1000:
        p.error('adet ve ısınma 1..1000 olmalı')
    if a.karisik_saniye is not None and not 1 <= a.karisik_saniye <= 1800:
        p.error('karışık süre 1..1800 sn olmalı')
    kipler = a.kip or (() if a.karisik_saniye else ('surec', 'dosya', 'tcp'))
    if a.tur_butcesi is not None and (a.adet < 40 or a.tur_butcesi < 0 or 'surec' in kipler):
        p.error('canlı ölçüm en az 40 tur ve çocuk başlatmayan kip gerektirir')
    kos(a.dizin.resolve(), a.adet, kipler, a.karisik_saniye, a.isinma, a.betik, a.tur_butcesi)
