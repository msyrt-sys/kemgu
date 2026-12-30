"""E1000 ve yerel Unix veri birimi soketi. TCP eşinin sayaçları konuktan bağımsız."""
from hashlib import sha256
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from olc213 import D, olc207
from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs, TcpEs, ethernet, ipv4, tcp_paket
from ag_tcp_kahin import MAC, MASKE, MSS

VERI = bytes((i*37+i//251) & 255 for i in range(16384))


def tur(es, boz):
    syn, b = es.al()
    assert syn.bayrak == 2 and syn.hedef_port == 9213 and not b
    port, bas, sira = syn.kaynak_port, syn.sira+1, 0xfffff001
    es.yolla(9213, port, sira-1, bas, 18, sec=MSS+b'\1\3\3\2')
    p, b = es.al()
    assert p.onay == sira and not b and p.bayrak == 16

    def yolla(i):
        es.yolla(9213, port, sira+i, bas, 24, VERI[i:i+1460])

    if boz:
        # Hatalı sağlamalı ilk kesit boşluğu kapatmamalı. İkinci
        # kesiti önce ve iki kere gönder. Kümülatif onayı telden gör.
        paket = tcp_paket(ES_IP, KONUK_IP, 9213, port, sira, bas, 24, 32768, VERI[:1460])
        bozuk = paket[:-1]+bytes([paket[-1]^1])
        es.hat.gonder(ethernet(MAC, ES_MAC, 2048, ipv4(ES_IP, KONUK_IP, 6, bozuk, 7)))
        yolla(1460)
        p, b = es.al()
        assert not b and p.onay == sira
        yolla(1460)
    for i in range(0, len(VERI), 1460):
        if not boz or i != 1460:
            yolla(i)

    # Konuğun ilk tam kesitini bir kez düşür. Sonrakileri tamponla,
    # yalnız kesintisiz öneki onayla. Tekrarın içeriği de aynı olmalı.
    veri = bytearray(len(VERI))
    dolu = bytearray(len(VERI))
    al = tekrar = 0
    kayip = False
    son = monotonic()+8
    while al < len(VERI):
        assert monotonic() < son, al
        p, b = es.al()
        assert not p.bayrak & 7
        if not b:
            continue
        i = (p.sira-bas) & MASKE
        assert p.onay == (sira+len(VERI)) & MASKE and b == VERI[i:i+len(b)]
        assert len(b) == min(1460, len(VERI)-i), (i, len(b))
        if boz and not kayip:
            assert i == 0
            kayip = True
            continue
        if kayip and i == 0:
            tekrar += 1
        veri[i:i+len(b)] = b
        dolu[i:i+len(b)] = b'\1'*len(b)
        while al < len(VERI) and dolu[al]:
            al += 1
        es.yolla(9213, port, sira+len(VERI), bas+al, 16)
    assert (tekrar > 0) == boz and veri == VERI
    es.yolla(9213, port, sira+al, bas+al, 17)
    while True:
        assert monotonic() < son
        p, b = es.al()
        if p.bayrak & 1:
            assert not b and p.onay == (sira+al+1) & MASKE
            es.yolla(9213, port, sira+al+1, bas+al+1, 16)
            break
    return sha256(veri).hexdigest()


def kos(w, pc):
    from sina import programlar, denetle
    elf = olc207.derle207(w, False, {'kayip': olc207.oku(D/'kayip.kem.in')})
    elf.update(programlar(w, 50000))
    d = w/'hat'
    with EthernetEs(dizin=w) as hat:
        ag = ['-netdev', hat.qemu_netdev(), '-device', f'e1000,netdev=n0,mac={MAC.hex(":")}']
        with olc207.pc_ac(d, pc, elf, 1, ag=ag) as (q, proc, seri), seri.open('rb') as f:
            c = olc207.Console(d, q, proc, seri)
            f.seek(0, 2)
            uart = olc207.SeriAkis(proc, f)
            assert b'AG AYAR OK' in olc207.seri_komut(uart, 'ag ayarla 192.0.2.2/24 192.0.2.1')
            es = TcpEs(hat, MAC)
            uart.gonder(b'calistir /diskler/usb0p2/bin/kayip.elf\r')
            try:
                ozet = tur(es, True)
                assert ozet == tur(es, False) == sha256(VERI).hexdigest()
                assert b'cikis=0]' in uart.bekle(b'KABUK_HAZIR\n', 8)
                print('E1000 kayıp ve sıra SHA256', ozet)
            except Exception:
                print(seri.read_bytes()[-240:])
                raise
            denetle(uart, 50000)
            c.expected = c.output()
            c.shutdown()


if __name__ == '__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='k213-') as td:
        kos(Path(td).resolve(), Path(sys.argv[1]))
