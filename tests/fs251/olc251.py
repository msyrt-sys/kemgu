"""ARM64 TCG. RAM imajını yalnız build altında kur ve konuktan geri al."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
KOK = D.parents[1]
sys.path[:0] = ['tests/aygit238', 'tests/qemu', 'tools', 'tests/drivers/uart', 'tests/drivers/disk']
import olc as sayac238
from bekle import bekle, qmp_baglan
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac
from imaj import ADET, EXT, FAT, denetle, ext2, fat32

TABAN = 'dc1336e62e495ec7cbd37b4b26d6342385ef6e67'
SURUM = {'taban': TABAN, 'bir': 'df313e7a5f64b19d50fa43a554588deb63a098e4',
         'iki': '48090a208c79a7b8e5de248736d3adc4b8df5153',
         'uc': 'f9872d63d897a7f550898a4b915ebcf5f3152b31', 'guncel': None}
IS = ('ac', 'liste', 'olustur', 'sil')
SATIR = [f'{fs}-{n}-{islem}' for n in ADET for fs in ('ext2', 'fat32') for islem in IS]


def derle(w, eski=False, boz=None, yuk='konuk', is_yuku=None):
    for ad in ('fs', 'ortak', 'disk'):
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    (w/'runtime').symlink_to(KOK/'runtime', target_is_directory=True)
    if eski:
        ref = TABAN if eski is True else eski
        for p in (w/'drivers/fs').glob('*.kem'):
            p.write_bytes(sp.check_output(['git', 'show', f'{ref}:{p.relative_to(w)}']))
    if boz:
        dosya, once, sonra = boz
        p = w/'drivers/fs'/(dosya+'.kem')
        sayac238.yaz(p, sayac238.tek(sayac238.oku(p), once, sonra))
    rt = ['kem_heap', 'kem_tahliye', 'kem_dizi_genis', 'mimari/arm64/kem_uart', 'mimari/arm64/kem_bariyer']
    s = '\n'.join(sayac238.oku(f'runtime/{ad}.kem') for ad in rt)
    vfs = sayac238.oku('runtime/mimari/arm64/kem_vfs_hw.kem')
    s += vfs[vfs.index('çıplak işlev kdl_metin_esit('):vfs.index('çıplak işlev kdl_metin_kes(')]
    yardim = sayac238.oku('runtime/kem_ag_arm.kem')
    for ad in ('kdl_panik', 'atls_kopyala'):
        s += '\n'+re.search(r'çıplak işlev '+ad+r'\([^}]+}', yardim)[0]
    s += '\n'+sayac238.oku(D/'konuk.kem.in')
    if eski:
        s = sayac238.tek(s, 'ESKI251: mantıksal=yanlış', 'ESKI251: mantıksal=doğru')
    if yuk == 'konuk':
        s += '\n'+sayac238.oku(D/'sinir.kem.in')
    else:
        ayni = vfs[vfs.index('işlev av_fat_ayni('):vfs.index('işlev av_fat_toplu_yaz(')]
        esitle = vfs[vfs.index('işlev av_esitle('):vfs.index('işlev kv_ext2_yazici(')]
        s = s[:s.index('işlev main()')]+sayac238.oku(D/(yuk+'.kem.in'))
        if is_yuku:
            s = s[:s.index('işlev main()')]+sayac238.oku(is_yuku)
        s += sayac238.tek(ayni, 'ab_bayt::bayt_esit', 'bayt_esit')+esitle
    sayac238.yaz(w/'k.kem', s)
    ir = sp.check_output([KOK/'build/kemgu', '--llvm', '--tahliye', '--mimari', 'arm64', 'k.kem'], cwd=w)
    ir = sp.check_output(['awk', '-f', 'test/strip_defined_declares.awk'], input=ir).decode()
    ir, n = re.subn(r'^(define .*@ayrac251\(.*\).*) \{', r'\1 noinline {', ir, flags=re.M)
    assert n == 1
    sayac238.yaz(w/'k.ll', ir)
    sp.run(['clang', '-target', 'aarch64-unknown-none', '-ffreestanding', '-nostdlib', '-O2',
            '-ffunction-sections', '-fdata-sections', '-Wno-override-module', '-x', 'ir', w/'k.ll',
            '-c', '-o', w/'k.o'], check=True)
    # Kesmeler kapalı. Beklenmedik istisnanın geri dönüşü yok.
    tuzak = ['--defsym=kdl_'+ad+'_isle=kem_panik' for ad in ('el0_izolasyon','irq','istisna','syscall')]
    # 5000 uzun adın geçici dizileri için 48 MiB. Bu konukta EL0 yok.
    ld = sayac238.oku('linker/bare-metal-aarch64.ld')
    if yuk == 'iz':
        # İz tamponu 0x69000008'de biter. İz konuğu 1 GiB RAM kullanır.
        ld = sayac238.tek(ld, '__heap_start = .;', '__heap_start = 0x6a000000;')
        ld = sayac238.tek(ld, '__heap_end = .;', '__heap_end = 0x7f000000;')
    else:
        ld = sayac238.tek(ld, '. = . + 0x1000000;', '. = . + 0x3000000;')
    sayac238.yaz(w/'k.ld', sayac238.tek(ld, '. = 0x42000000;', '. = 0x43800000;'))
    sp.run(['ld.lld', '-m', 'aarch64linux', '-T', w/'k.ld',
            '--gc-sections', '--defsym=__kem_yukleme_tabani=0x40080000', *tuzak,
            '-o', w/'k.elf', 'build/bm_a64_start.o', 'build/bm_a64_mmu.o', w/'k.o'], check=True)
    sp.run(['llvm-objcopy', '-O', 'binary', w/'k.elf', w/'k.img'], check=True)
    tablo = {0: 'diger'}
    for l in sp.check_output(['llvm-nm', '-nS', w/'k.elf'], text=True).splitlines():
        if len(l.split()) != 4:
            continue
        a, boy, tur, ad = l.split()
        if tur in 'Tt' and int(boy, 16):
            tablo[int(a, 16)] = ad
            if ad == 'ayrac251':
                aralik = (int(a, 16), int(a, 16)+int(boy, 16))
    if yuk == 'konuk' or is_yuku:
        sayac238.sayac(w, tablo, aralik)
    return dict(sorted(tablo.items()))


def kos(w, ex, fa, tablo, tohum=251, adet=0, eski=False):
    seri = w/'seri'
    ek = []
    if tablo:
        sayac238.sifirla(w, tablo, len(SATIR))
        ek = ['-plugin', f'{w}/say.so,yol={w}/say']
    if adet:
        ek = ['-device', f'loader,file={fa},addr=0x4c000000,force-raw=on',
              '-device', f'loader,addr=0x50fffff8,data={tohum},data-len=4',
              '-device', f'loader,addr=0x50fffffc,data={adet},data-len=4']
    yol = w/'qmp'
    argv = komut(['-m', '1024M' if adet else '256M', '-smp', '1', '-display', 'none', '-nic', 'none',
                  '-no-reboot', '-serial', 'stdio', '-monitor', 'none', '-kernel', w/'k.img',
                  '-device', f'loader,file={ex},addr=0x44000000,force-raw=on',
                  '-device', f'loader,file={fa},addr=0x49000000,force-raw=on',
                  '-qmp', f'unix:{yol},server=on,wait=off', *ek], hiz='auto' if adet else 'tcg')
    with seri.open('wb') as out, qemu_ac(argv, stdout=out, stdin=sp.DEVNULL) as p, \
            qmp_baglan(yol,p) as sock, sock.makefile('rwb', buffering=0) as f:
        q = Qmp(f, f)
        b = bekle('fs251', seri.read_bytes, lambda v: b'OK251\n' in v or b'PANIK' in v
                  or re.search(rb'HATA251\n[^\n]*\n', v),
                  sure=180 if adet else 25, surec=p, bildirim=seri)
        assert b.count(b'BAS251') == 1 and b'OK251' in b and b'HATA' not in b, seri.read_bytes()
        if tablo:
            assert b.count(b"ext2 dizin yazma siniri") == (2 if eski else 0), b
        alan = [('ext2', 0x44000000, EXT), ('fat', 0x49000000, FAT)]
        if adet:
            sayi, boy = map(int, b.splitlines()[-3:-1])
            assert sayi == adet and 0 < boy <= 0x18000000
            alan += [('sektor', 0x4c000000, FAT), ('iz', 0x51000008, boy)]
        for ad, a, n in alan:
            hedef = w/(ad+'.son')
            q.call('pmemsave', dict(val=a, size=n, filename=str(hedef)))
            assert hedef.stat().st_size == n
            if ad != 'iz':
                denetle(hedef, ad != 'ext2')
    print(b.decode(), file=sys.stderr)
    if tablo:
        say = {}
        for ad, x in zip(SATIR, sayac238.oku_sayac(w, tablo, len(SATIR)), strict=True):
            say[ad] = sum(x.values())
            if __name__ == '__main__':
                print(json.dumps([ad, say[ad], x]))
        return say


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='fs251-') as td:
        w = Path(td)
        sec = argparse.ArgumentParser()
        sec.add_argument('--surum', choices=SURUM, default='guncel')
        sec.add_argument('--taban', action='store_const', const='taban', dest='surum')
        eski = SURUM[sec.parse_args().surum]
        t = derle(w, eski)
        kos(w, ext2(w), fat32(w), t, eski=eski)
