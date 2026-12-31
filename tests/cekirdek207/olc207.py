#!/usr/bin/env python3
"""Kökten çalıştır. Aynı ELF işlerinde tek vCPU TCG veya x86 KVM TSC farkı."""
import argparse
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
os.chdir(D.parents[1])
sys.path[:0] = 'tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex tests/hizos186 tests/onbellek197 tests/cekirdek200 tests/ag196'.split()
from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import boot, Console
from hizlandirici import sec
from kabuk100 import seri_komut
from olc import AG, KOK
import olc200
from olc200 import govde, oku
from olcum import degistir, kaynak_kodu, sunucu
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar

IS = dict(bos=512, yaz=128, oku=128)
for ad, n in olc200.IS.items():
    IS[ad] = n
    if ad == 'boru_akis':
        IS.update(dort=16, altmisdort=4)
IS.update(tcp=16, tcp_akis=1, buyuk=1)


def programlar(w, arm):
    s = olc200.kaynak(arm, oku(olc200.MASA))
    s = degistir(s, '    değişken kim:', '''    değişken ilk: tam64=fd207(p);
    eğer ilk!=0 { ver ilk; }
    değişken kim:''')
    s = degistir(s, '    ver cift200(p);', '''    r=cift200(p);
    eğer r!=0 { ver r; }
    ver tcp186(p,kag_sayi(sis_argv(argv,1),65535));''')
    s = degistir(s, '    eğer sis_kapat(yaz)', '''    değişken r: tam64=tur207(p,yaz,oku,4096,16,"dort ");
    eğer r!=0 { ver r; }
    r=tur207(p,yaz,oku,65536,4,"altmisdort ");
    eğer r!=0 { ver r; }
    eğer sis_kapat(yaz)''')
    s += oku(D/'yuk.kem.in')+govde(kaynak_kodu(True), 'tcp186')
    es = degistir(oku(KOK/'es.kem.in'), 'kag_ayir(4096)', 'kag_ayir(65536)')
    es = degistir(es, '    ver 0;', '''    değişken r: tam64=yanki207(p,4096,16);
    eğer r!=0 { ver r; }
    r=yanki207(p,65536,4);
    eğer r!=0 veya sis_oku(0,p,1)!=0 { ver 9; }
    ver 0;''')
    return derle207(w, arm, {'bos': oku(KOK/'bos.kem.in'), 'es': es+oku(D/'es.kem.in'), 'is': s})


def derle207(w, arm, kaynaklar):
    elf = {}
    for ad, s in kaynaklar.items():
        src = w/(ad+'.kem')
        src.write_text(s, encoding='utf-8', newline='')
        hedef = src.with_suffix('.elf')
        derle('build/codegen', src, hedef, arm=arm)
        elf[hedef.name] = hedef.read_bytes()
    return elf


def simgeler(elf):
    for satir in subprocess.check_output(['llvm-nm', '-n', elf], encoding='utf-8').splitlines():
        m = re.fullmatch(r'([0-9a-f]+) [tT] (.+)', satir)
        if m:
            yield int(m[1], 16), m[2]


def sayac(w, cekirdek):
    simge = {0: '?', **dict(simgeler(cekirdek))}
    assert max(simge) < 0x54200000
    simge[0x54200000] = 'ELF'
    simge.update(simgeler(w/'is.elf'))
    tab = sorted(simge)
    yol = w/'say.bin'
    with yol.open('wb') as f:
        f.write(struct.pack(f'={3+len(tab)}Q', 0, len(tab), len(IS), *tab))
        f.truncate(8*(3+(1+len(IS))*len(tab)))
    so = w/'say.so'
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC', D/'say207.c', '-o', so], check=True)

    def oku207():
        b = yol.read_bytes()
        assert struct.unpack_from('=Q', b)[0] == 2*len(IS), b[:24]
        for i, ad in enumerate(IS):
            satir = struct.unpack_from(f'={len(tab)}Q', b, 8*(3+(i+1)*len(tab)))
            k = sum(satir[:tab.index(0x54200000)])
            agir = sorted(((n, simge[a]) for n, a in zip(satir, tab) if n and (a < 0x54200000 or ad not in ('surec', 'boru', 'boru_akis', 'dort', 'altmisdort'))), reverse=True)
            yield ad, (k, sum(satir)-k, ' '.join(f'{s}={n}' for n, s in agir[:int(os.environ.get("OLC_N","5"))]))
    return ['-plugin', f'{so},yol={yol}'], oku207


def pc_ac(w, pc, elf, smp, ek=(), ag=('-nic', 'user,model=e1000,ipv6=off')):
    w.mkdir()
    for ad in ('k.elf', 'esp'):
        (w/ad).symlink_to((pc/ad).resolve())
    usb, nvme, sata = imajlar(w, elf)
    return boot(w, usb[0], nvme, sata, smp=smp, klavye='ps2', seri_stdio=True,
                ag_aygitlari=ag, qemu_ek=ek)


def kos(w, pc, arm=False, kvm=False):
    elf = programlar(w, arm)
    imaj = Path('build/kem_os.img')
    ek, say = ([], None) if kvm else sayac(w, imaj.with_suffix('.elf') if arm else pc/'k.elf')
    d = w/'q'
    if arm:
        with kabuk_ac(d, imaj, dosyalar={'bin': elf}, ek=['-no-reboot', *ek], ag=AG) as (c, q, _):
            assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
            with sunucu(True) as t:
                ham = c.komut(f'baslat is {t.server_address[1]}', sure=40)
                assert c.komut('sonuc') == b'0\n', (ham, c.seri.read_bytes()[-400:])
    else:
        with pc_ac(d, pc, elf, 1, ek) as (q, p, seri), seri.open('rb') as f:
            c = Console(d, q, p, seri)
            assert len(q.call('query-cpus-fast')) == 1 and q.call('query-kvm')['enabled'] == kvm
            f.seek(0, 2)
            uart = SeriAkis(p, f)
            ayar = seri_komut(uart, 'ag ayarla 10.0.2.15/24 10.0.2.2')
            assert b'AG AYAR OK' in ayar, ayar
            with sunucu(True) as t:
                komut = f'calistir /diskler/usb0p2/bin/is.elf {t.server_address[1]}'
                uart.gonder(komut.encode()+b'\r')
                ham = uart.bekle(b'KABUK_HAZIR\n', 60)
                assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham), ham
            oran = int.from_bytes(c.mem(c.symbols['bm_cevrim_us'], 8), 'little', signed=True)
            assert oran > 0, oran
            c.expected = c.output()
            c.shutdown()
    v = olc200.cozum(ham)
    if arm:
        assert v.pop('hz') > 0
    assert [k for k in v if not k.startswith('resim')] == list(IS)
    olc200.denetle({k: n for k, n in v.items() if k in olc200.IS or k.startswith('resim')})
    if kvm:
        print('TSC/µs', oran, sep='\t')
        print('iş\tTSC/iş\tns/iş')
        for ad, n in [*IS.items(), ('gecis', 128)]:
            cevrim = v['boru' if ad == 'gecis' else ad]/n
            print(ad, cevrim, round(cevrim*1000/oran, 3), sep='\t')
        return
    sonuc = dict(say())
    print('iş\tadet\tçekirdek\tkullanıcı\ttoplam/iş\tilk beş')
    for ad, n in [*IS.items(), ('gecis', 128)]:
        k, u, agir = sonuc['boru' if ad == 'gecis' else ad]
        assert u > 0 and k+u > 0
        print(ad, n, k, u, (k+u)/n, agir, sep='\t')
    return sonuc


def main():
    p = argparse.ArgumentParser()
    kip = p.add_mutually_exclusive_group()
    kip.add_argument('--kvm', action='store_true')
    kip.add_argument('--arm', action='store_true')
    p.add_argument('--pc', type=Path)
    a = p.parse_args()
    os.environ['KEMGU_HIZLANDIRICI'] = 'auto' if a.kvm else 'tcg'
    if a.kvm:
        try:
            sec('x86_64', 'kvm')
        except ValueError as e:
            p.error(str(e))
    if not a.arm and not a.pc:
        subprocess.run(['make', '-j1', '-f', 'Makefile', '-f', 'tests/drivers/Makefile.drivers', 'onbellek197_pc'], check=True)
        a.pc = Path('build/onbellek197_pc')
    with TemporaryDirectory(dir='build', prefix='i207-') as td:
        kos(Path(td).resolve(), a.pc, a.arm, a.kvm)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
