"""H6/H7. Yalnız build altındaki geçici kopyaları boz ve beklenen karşı örneği ara."""
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

import ag105
import smp105
from arm_ramfb_kahin import kabuk_ac
from dalga43_arm import EK
from arm_tlb_kahin import yayin_dogrula
from sabotaj104 import degistir, imaj
from surec_elf import derle
from yuk.kabul_egilim import egilim


def sonuc(w, img, d, betik=False, boz=False):
    ad = 'masaustu' if betik else 'merhaba'
    kaynak = Path('test/kullanici')/(ad+'.kem')
    elf = w/(ad+'.elf')
    if boz:
        s = kaynak.read_text(encoding='utf-8')
        kaynak = w/kaynak.name
        kaynak.write_text(degistir(s, '    ver kod;\n}\n\nişlev term_baslat',
                                   '    ver 0;\n}\n\nişlev term_baslat'), encoding='utf-8')
    derle(d, kaynak, elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes(), 'a.ks': b'echo cikti\nkosul 2 = 3\n'}}
    with kabuk_ac(w/'vm', img, dosyalar=veri, ek=('-no-reboot',)) as (c, _, _):
        cikti = c.komut('baslat masaustu --betik /ev/bin/a.ks' if betik else 'baslat merhaba iki')
        return cikti, c.komut('sonuc')


def yakala(ad, dene, beklenen):
    try:
        dene()
    except AssertionError as hata:
        if not hata.args or not beklenen(hata.args[0]):
            raise
        print('Yakalandı', ad, hata, flush=True)
    else:
        raise AssertionError(('Yakalanmadı', ad))


def kos(d):
    kaynak = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    asil = Path('build/kem_os.img').resolve()
    for ad, eski, yeni in (
        ('TLB', 'tlbi aside1is, $0', 'tlbi aside1, $0'),
        ('CPU', 'cpu: tam64=(kg_oku64(r+64)-1)%adet;', 'cpu: tam64=0;'),
        ('kuyruk', 'n>=(*l).kuyruk', 'n>(*l).kuyruk'),
        ('kayıt', 'i>=64 veya sk_alan==0', 'i>=48 veya sk_alan==0'),
        ('argv', 'argv: Dizi<metin> = [ad];', 'argv: Dizi<metin> = [metin_kes(ad,8,metin_uzunluk(ad)-8)];'),
    ):
        with TemporaryDirectory(dir='build', prefix='s105-') as td:
            w = Path(td).resolve()
            img = imaj(w, degistir(kaynak, eski, yeni), d)
            if ad == 'TLB':
                yayin_dogrula(asil.with_suffix('.elf'))
                yakala(ad, lambda: yayin_dogrula(img.with_suffix('.elf')),
                       lambda e: e[0] == 'yayın kapsamı' and e[1].startswith('tlbi aside1,'))
            elif ad == 'CPU':
                yakala(ad, lambda: smp105.kos(w, img, d, tur=1), lambda e: e == ('işlemciler', [1]*8))
            elif ad == 'kayıt':
                yakala(ad, lambda: ag105.kos(w, d, True, img), lambda e: e == ('ek kayıt', b'!'))
            elif ad == 'kuyruk':
                yakala(ad, lambda: ag105.kos(w, d, True, img), lambda e: e == ('kuyruk', 25))
            else:
                ok = (b'/ev/bin/merhaba.elf\niki\n', b'2\n')
                gercek = sonuc(w, img, d)
                assert gercek == (b'merhaba.elf\niki\n', ok[1]) and gercek != ok, gercek
                print('Yakalandı', ad, gercek, flush=True)
    for boz in (False, True):
        with TemporaryDirectory(dir='build', prefix='s105-') as td:
            gercek = sonuc(Path(td).resolve(), asil, d, betik=True, boz=boz)
            assert gercek == (b'cikti\n', b'0\n' if boz else b'1\n'), gercek
            print('Betik', 'yakalandı' if boz else 'normal', gercek, flush=True)
    # Olay süresinin kesme sayısından bağımsız 60 ms sınırı korunmalı.
    with TemporaryDirectory(dir='build', prefix='s105-') as td:
        w = Path(td).resolve()
        k = Path('test/kullanici/ekranden.kem').read_text(encoding='utf-8')
        p = w/'ekranden.kem'
        p.write_text(degistir(k, 'bekle(p,2,60)', 'bekle(p,2,10)'), encoding='utf-8')
        elf = w/'ekranden.elf'
        derle(d, p, elf, arm=True)
        with kabuk_ac(w/'vm', asil, True, dosyalar={'bin': {elf.name: elf.read_bytes()}},
                      ek=(*EK, '-no-reboot')) as (c, _, _):
            c.komut('baslat ekranden', b'')
            c.komut('sonuc', b'2\n')
        print('Yakalandı, ekran bekleme süresi 10 ms')
    x = list(range(60))
    e = egilim(x, [1024*t for t in x])
    assert e['egim'] > e['sinir']
    print('Yakalandı, tur başına 1024 bayt', e)


if __name__ == '__main__':
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): sabotaj105')
    else:
        kos(sys.argv[1])
