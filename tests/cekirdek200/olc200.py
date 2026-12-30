"""ELF içi pencere. TCG komutları ve KVM süreleri ayrı birimlerde."""
import argparse
import os
from pathlib import Path
import re
from statistics import median
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns

from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import boot, Console
from kabuk100 import seri_komut
import olc
from psf_kahin import font_yukle
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar

D = Path(__file__).parent
MASA = Path('test/kullanici/masaustu.kem')
YUZ = Path('drivers/ekran/yuzey.kem')
IS = dict(pid=8192, sayfa=128, surec=8, boru=64, boru_akis=1, ayir=128,
          iade=128, bilesik=64, yazi=128, kaydir=64, sabit=64, cift=64)


def oku(p):
    return p.read_text(encoding='utf-8')


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    return s[s.rfind('\n', 0, i)+1:s.index('\n}', i)+2]+'\n'


def font():
    veri, (w, h, n, off, _, kod) = font_yukle()
    assert (w, h, n) == (8, 16, 16)
    return {ord(c)*16+j: veri[off+kod[ord(c)]*16+j] for c in 'KEMGU' for j in range(16)}


def kaynak(arm, masa, taban=False):
    eski = oku(olc.KOK/'is.kem.in')
    s = ''.join(govde(eski, ad) for ad in ('bildir', 'bekle186', 'boru186'))
    s += next(l for l in masa.splitlines() if l.startswith('kullan drivers::ekran::yuzey::'))+'\n'
    s += next(l for l in masa.splitlines() if l.startswith('sabit MASA_IZ_BAS:'))+'\n'
    yuk = oku(D/'yuk.kem.in')
    adlar = ['term_sayi_koy', 'masa_iz_boy', 'masa_iz_sil', 'masa_iz_kare']
    if taban:
        # Adresleri sabit tut. Eski glif çizimi ön eki kullanmaz.
        yuk = yuk.replace('MASA_GLIF_EK', '272').replace('masa_kopyala(', 'yuzey_kopyala(')
        yuk = yuk.replace('masa_doldur(', 'yuzey_doldur(')
    else:
        s += next(l for l in masa.splitlines() if l.startswith('sabit MASA_GLIF_EK:'))+'\n'
        adlar += ['masa_kopyala', 'masa_doldur', 'masa_glif_tablosu', 'masa_renkli_harf']
    s += ''.join(govde(masa, ad) for ad in [*adlar, 'masa_yazi_ciz'])
    s += 'işlev font_yukle200(g: tam64) {\n'
    s += ''.join(f'    sis_bayt_koy(g+{i},{b});\n' for i, b in font().items())+'}\n'
    s += yuk
    if arm:
        saat = olc.parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
        saat += olc.parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq')
        return saat+s.replace('    değişken kim:', '    kag_satir(metin_birlestir("hz ",tam_metin(kz_cntfrq())));\n    değişken kim:')
    saat = olc.parca('runtime/mimari/x86_64/kem_pci_hw.kem', 'bm_tsc_oku')
    return saat.replace('bm_tsc_oku', 'masa_profil_saat')+s.replace('/ev/', '/diskler/usb0p2/')


def elfler(w, arm, s):
    elf = {}
    for ad in ('bos', 'es', 'is'):
        src = w/(ad+'.kem')
        src.write_text(s if ad == 'is' else oku(olc.KOK/(ad+'.kem.in')), encoding='utf-8', newline='')
        hedef = src.with_suffix('.elf')
        derle('build/codegen', src, hedef, arm=arm)
        elf[hedef.name] = hedef.read_bytes()
    return elf


def cozum(ham):
    satir = re.findall(rb'^(\w+) (\d+)$', ham, re.M)
    veri = {k.decode(): int(v) for k, v in satir}
    assert len(veri) == len(satir) and all(veri.values()), ham
    print(veri, flush=True)
    return veri


def arm_olc(w, elf, cpu, imaj, tcg=False, gozlem=None, izle=False, ekler=()):
    ek = eklenti(w.parent, izle) if tcg else []
    with kabuk_ac(w, imaj, dosyalar={'bin': elf}, ek=('-no-reboot', *ek, *ekler)) as (c, q, ms):
        tek, = q.call('query-cpus-fast')
        assert q.call('query-kvm')['enabled'] != tcg
        if not tcg:
            os.sched_setaffinity(tek['thread-id'], {cpu})
        ham = c.komut('baslat is', sure=40)
        assert c.komut('sonuc') == b'0\n', (ham, c.seri.read_bytes()[-400:])
        v = cozum(ham)
        hz = v.pop('hz')
        if gozlem:
            gozlem(q, hz)
        if tcg:
            return v, sayim(w.parent, v), None
        return v, {k: v[k]*1e9/hz for k in IS}, ms*1e6


def eklenti(w, izle=False):
    say = w/'say.bin'
    with say.open('wb') as f:
        f.truncate(4096+4*(64+3*2**20) if izle else 512)
    so = w/'say.so'
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC', *(['-DIZ203'] if izle else []), D/'say.c', '-o', so], check=True)
    return ['-plugin', f'{so},yol={say}']


def oku_say(w):
    with (w/'say.bin').open('rb') as f:
        return struct.unpack('=64Q', f.read(512))


def sayim(w, v):
    _, n, *sinir = oku_say(w)
    assert n == 2*len(IS) and all(a < b for a, b in zip(sinir, sinir[1:n])), (n, sinir)
    assert [k for k in v if k in IS] == list(IS)
    sayilar = {k: sinir[2*i+1]-sinir[2*i] for i, k in enumerate(IS)}
    print('TCG', sayilar)
    return sayilar


def pc_olc(w, elf, pc):
    w.mkdir()
    for ad in ('k.elf', 'esp'):
        (w/ad).symlink_to((pc/ad).resolve())
    usb, nvme, sata = imajlar(w, elf)
    ek = eklenti(w)
    bas = monotonic_ns()
    with boot(w, usb[0], nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'user,model=e1000,restrict=on,ipv6=off'), qemu_ek=ek) as (q, p, seri), seri.open('rb') as f:
        c = Console(w, q, p, seri)
        ilk = oku_say(w)[0]
        print('PC istem ms', (monotonic_ns()-bas)/1e6, ilk)
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        f.seek(0, 2)
        uart = SeriAkis(p, f)
        ham = seri_komut(uart, 'calistir /diskler/usb0p2/bin/is.elf')
        print(ham)
        assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham)
        v = cozum(ham)
        sayilar = sayim(w, v)
        c.expected = c.output()
        c.shutdown()
        return v, sayilar, ilk


def linux(w, cpu):
    yol = w/'linux'
    subprocess.run(['cc', '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror', '-Wpedantic',
                    D/'linux.c', '-o', yol], check=True)
    b = bytearray(128*16)
    for i, v in font().items():
        b[i] = v
    v = cozum(subprocess.check_output([yol, str(cpu)], input=b, timeout=20))
    return v, {k: v[k] for k in IS}, None


def denetle(v):
    # Linux C'den bağımsız tek piksel kâhini. PSF'den çıkarılan bitler en soldan başlar.
    def ozet():
        n = 1
        for satir in ekran:
            for renk in satir:
                n = (n*257+renk) & 0x7fffffff
        return n
    ekran = [[163]*128 for _ in range(64)]
    for y in range(56):
        ekran[y+4][8:120] = [13*(128*y+x) for x in range(112)]
    resim = [ozet()]
    f = font()
    for i, c in enumerate('KEMGUKEMGUKEMGUK'):
        for y in range(16):
            for x in range(8):
                ekran[y][i*8+x] = 123456 if f[ord(c)*16+y] & (128 >> x) else 654321
    resim.append(ozet())
    ekran[:4] = ekran[4:8]
    resim.append(ozet())
    ekran[-1][-1] = 321
    resim.append(ozet())
    assert set(v) == IS.keys() | {f'resim{i}' for i in range(1, 5)}
    assert [v[f'resim{i}'] for i in range(1, 5)] == resim, ('ekran', v, resim)


def tablo(grup):
    def hucre(ad, islem):
        x = grup.get(ad, [])
        if not x or islem not in x[0]:
            return None
        return median(r[islem] for r in x)
    yield 'is\tarm64_kvm_ns\tlinux_ns\tarm_linux\tx86_tcg_komut'
    for k in (*IS, 'gecis', 'istem'):
        a, l, x = (hucre(ad, k) for ad in ('arm', 'linux', 'pc'))
        yield k+'\t'+'\t'.join('NA' if n is None else f'{n:.3f}' for n in
                              (a, l, a/l if a and l else None, x))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--tur', type=int, default=2)
    p.add_argument('--cpu', type=int, default=12)
    p.add_argument('--imaj', type=Path, default=Path('build/kem_os.img'))
    p.add_argument('--pc', type=Path, default=Path('build/onbellek197_pc'))
    p.add_argument('--kip', default='linux,arm,pc')
    p.add_argument('--tsv', type=Path)
    p.add_argument('--dokum', type=Path)
    p.add_argument('--taban', action='store_true', help='2253ceebc masaüstü, ARM için --imaj ile eski çekirdek gerekir')
    a = p.parse_args()
    masa = oku(MASA)
    if a.taban:
        if 'arm' in a.kip and a.imaj == Path('build/kem_os.img'):
            p.error('Taban ARM imajının yolunu verin')
        masa = subprocess.check_output(['git', 'show', f'2253ceebc:{MASA}'], encoding='utf-8')
    assert a.tur > 0
    with TemporaryDirectory(dir='build', prefix='c200-') as td:
        w = Path(td).resolve()
        print(w)
        grup = {}
        for ad in a.kip.split(','):
            assert ad in ('arm','linux','pc')
            grup[ad] = []
            arm = ad == 'arm'
            if ad != 'linux':
                elf = elfler(w, arm, kaynak(arm, masa, a.taban))
                if a.dokum:
                    with (a.dokum/(ad+'.asm')).open('wb') as f:
                        subprocess.run(['llvm-objdump', '-d', w/'is.elf'], stdout=f, check=True)
            for i in range(a.tur):
                d = w/(ad+str(i))
                if arm:
                    v, t, ilk = arm_olc(d, elf, a.cpu, a.imaj)
                elif ad == 'pc':
                    v, t, ilk = pc_olc(d, elf, a.pc)
                else:
                    v, t, ilk = linux(w, a.cpu)
                denetle(v)
                r = {k: t[k]/n for k, n in IS.items()}
                r['gecis'] = r['boru']/2
                if ilk:
                    r['istem'] = ilk
                grup[ad].append(r)
        metin = '\n'.join(tablo(grup))+'\n'
        print(metin)
        if a.tsv:
            a.tsv.write_text(metin, encoding='utf-8', newline='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
