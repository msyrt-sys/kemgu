"""İki vCPU'da gerçek kökleri, ELF izinlerini ve kirli çerçeve devrini denetle."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from olc210 import D, derle207, oku, kabuk_ac, pc_ac, SeriAkis, Console
from bekle import bekle
import omur
from imaj197 import bagla
from olc210 import dene
from smp_kahin import bellek, semboller

ALT, HEAP, SON, YIGIN, UST = 0x54200000, 0x54600000, 0x54e00000, 0x54f00000, 0x55000000
MASKE = (1 << 48)-4096
IMAJ = Path('build/kem_os.img')
PC = Path('build/onbellek197_pc')


def diz(ham):
    return struct.unpack(f'<{len(ham)//8}Q', ham)


def duzen(elf, arm):
    def kod(ad):
        s = subprocess.check_output(['llvm-objdump', '-d', '--disassemble-symbols='+ad, elf], encoding='utf-8')
        assert '<'+ad+'>:' in s
        return ' '.join(s.split())

    if arm:
        s = kod('ael_iade')
        assert re.search(r'dsb ishst .*?tlbi aside1is, .*?dsb ish .*?isb .*?serbest_ardisik', s), 'ASID sırası'
    else:
        s = kod('smp_alan_degistir')
        assert re.search(r'cli .*?lock incq %gs:0x80 .*?, %cr3 .*?, %gs:0x58 .*?lock incq %gs:0x80 .*?popfq', s)
        s = kod('ks_birak')
        assert s.index('%cr3') < s.index('<kg_elf_birak>') < s.index('<uefi_hazir_birak>')


@contextmanager
def ac(w, arm, dosya, imaj=IMAJ, pc=PC, cpu=2):
    d = w/'q'
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    kernel = imaj.with_suffix('.elf') if arm else pc/'k.elf'
    duzen(kernel, arm)
    sim = semboller(kernel)

    def izle(q, p, f):
        assert sorted(v['cpu-index'] for v in q.call('query-cpus-fast')) == list(range(cpu))
        assert not q.call('query-kvm')['enabled']
        f.seek(0, 2)
        return q, sim, lambda a, n: bellek(q, w, a, n), SeriAkis(p, f)

    if arm:
        with kabuk_ac(d, imaj, dosyalar={'bin': dosya}, ek=['-no-reboot', '-smp', str(cpu)]) as (c, q, _):
            with c.seri.open('rb') as f:
                yield izle(q, c.surec, f)
    else:
        ag = ('-nic', 'user,model=e1000,restrict=on,ipv6=off')
        with pc_ac(d, pc, dosya, cpu, ag=ag) as (q, p, seri), seri.open('rb') as f:
            Console(d, q, p, seri)
            yield izle(q, p, f)


def kokler(arm, sim, mem):
    if arm:
        tablo, = diz(mem(sim['ael_isler'], 8))
        for r in diz(mem(tablo, 64)):
            if r:
                kayit = diz(mem(r, 80))
                yield kayit[8], kayit[1]
    else:
        for i in range(8):
            durum, pid, _, _, kok = diz(mem(sim['kdl_dilim_tablo']+272*i+160, 40))
            if durum and kok:
                yield pid, kok


def yapraklar(arm, mem, kok):
    # x86'da yalnız kullanıcı bitli dalları, ARM'da bütün geçerli dalları gez.
    def yuru(pa, bas, kay):
        for i, g in enumerate(diz(mem(pa, 4096))):
            if not g & 1 or (not arm and not g & 4):
                continue
            va = bas+(i << kay)
            if kay>12 and (g & 2 if arm else not g & 128):
                yield from yuru(g & MASKE, va, kay-9)
            elif not arm or g & 64:
                assert kay == 12 and ALT <= va < UST, ('çekirdek açık', hex(va))
                if arm:
                    assert g & 2048 and g & 2
                    yaz, kos = not g & 128, not g & (1 << 54)
                else:
                    assert not g & 256
                    yaz, kos = bool(g & 2), not g & (1 << 63)
                assert not (yaz and kos), ('W^X', hex(va))
                yield va, (g & MASKE, yaz, kos)

    return dict(yuru(kok & MASKE, 0, 30 if arm else 39))


def izinler(elf, tablo, mem):
    ph, = struct.unpack_from('<Q', elf, 32)
    boy, n = struct.unpack_from('<HH', elf, 54)
    beklenen = {}
    for j in range(n):
        tip, izin, off, va, _, miktar, uzun = struct.unpack_from('<II5Q', elf, ph+j*boy)
        if tip != 1:
            continue
        for i in range(0, uzun, 4096):
            beklenen[va+i] = (bool(izin & 2), bool(izin & 1))
            if not izin & 2:
                sayfa = elf[off+i:off+min(i+4096, miktar)].ljust(4096, b'\0')
                assert mem(tablo[va+i][0], 4096) == sayfa, 'ELF kuyruğu'
    for va, (_, yaz, kos) in tablo.items():
        if va < HEAP:
            assert beklenen[va] == (yaz, kos)
        else:
            assert (va < SON or va >= YIGIN) and yaz and not kos
    assert beklenen.keys() <= tablo.keys() and all(a in tablo for a in range(YIGIN, UST, 4096))


def kardes(arm, elf, q, sim, mem, uart):
    uart.gonder(b'baslat e\n' if arm else b'calistir /diskler/usb0p2/bin/e.elf\r')
    def isaret():
        b = uart.cikti.read()
        assert b'KABUK_HAZIR' not in b and b'kemgu> ' not in b, b
        uart.kalan += b
        return b'KARDES210\n' in uart.kalan
    bekle('12 temiz devir', isaret, sure=15, surec=uart.surec)

    def gor():
        q.call('stop')
        try:
            kayit = sorted(kokler(arm, sim, mem))
            assert len(kayit) == 3, kayit
            (_, a), (_, b) = kayit[1:]
            assert (a & MASKE) != (b & MASKE)
            if arm:
                assert a >> 48 != b >> 48
            ozel = set()
            kod = []
            for pid, kok in kayit[1:]:
                t = yapraklar(arm, mem, kok)
                if 0x54c00000 not in t or diz(mem(t[0x54c00000][0], 8)) != (pid,):
                    return False
                izinler(elf, t, mem)
                yaz = {p for p, w, _ in t.values() if w}
                assert len(yaz) == sum(w for _, w, _ in t.values()) and not ozel & yaz, 'ortak RW'
                ozel |= yaz
                kod.append(t[ALT][0])
                for va in (0x54c01000, YIGIN):
                    assert mem(t[va][0], 4096) == bytes([pid % 251+1])*4096
            assert kod[0] == kod[1] and not ozel.intersection(kod), 'ortak RX'
            print('KARDES210 OK', arm, kayit, 'RX', hex(kod[0]), 'özel RW', len(ozel), flush=True)
            return True
        finally:
            q.call('cont')
    bekle('iki ayrı PID damgası', gor, sure=10, surec=uart.surec)


def programlar(w, arm):
    s = oku(D/'ebeveyn.kem.in')
    if not arm:
        s = s.replace('/ev/', '/diskler/usb0p2/')
    elf = derle207(w, arm, {'k': oku(D/'kardes.kem.in'), 'e': s})
    # RW segmentin sonuna bir tam BSS sayfası. Dosya boyu değişmez.
    k = bytearray(elf['k.elf'])
    ph, = struct.unpack_from('<Q', k, 32)
    boy, n = struct.unpack_from('<HH', k, 54)
    rw, = [i for i in range(ph, ph+n*boy, boy) if struct.unpack_from('<II', k, i) == (1, 6)]
    assert 0 < struct.unpack_from('<Q', k, rw+40)[0] <= 4096
    struct.pack_into('<Q', k, rw+40, 8192)
    elf['k.elf'] = bytes(k)
    return elf


def kos(arm):
    with TemporaryDirectory(dir='build', prefix='k210-') as td:
        w = Path(td).resolve()
        pc = w/'pc'
        if not arm:
            bagla(pc)
        olcum = w/'olcum'
        olcum.mkdir()
        sayi = dene(olcum, arm, False, pc, IMAJ, None)
        # 210 tabanında üst ortanca 439127 ve 2134050 komut.
        assert 0 < sayi <= (439127/1.5 if arm else 2134050/4), sayi
        print('KOMUT210 OK', sayi, flush=True)
        elf = programlar(w, arm)
        elf.update(omur.program(w, arm))
        with ac(w, arm, elf, pc=pc) as konuk:
            omur.dene(arm, *konuk)
            kardes(arm, elf['k.elf'], *konuk)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    t = monotonic()
    p = argparse.ArgumentParser()
    p.add_argument('mimari', choices=('arm', 'pc'))
    ad = p.parse_args().mimari
    kos(ad == 'arm')
    print('SUREC210 OK', ad, round(monotonic()-t, 2), 'sn')
