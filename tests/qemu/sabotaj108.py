"""Yalnız geçici çekirdeklerde eski kusurları geri getir. Özgül karşı örneği ara."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from sabotaj104 import degistir, imaj
from sabotaj107 import kayit, yakala
from surec108 import sinav
from ilk108 import CEKIRDEK, kos
from yuk.masa108 import Masa, beklenen, ILK


def arm(w, d):
    # Beş ayrı kullanıcı senaryosu aynı imajda. Hiçbiri öbürünün sonucunu kabul etmez.
    k = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    for eski, yeni in (
            ('kg_yaz64(kg_oku64(c+144)+200,AEL_OKSUZ);', 'ael_kapat(c);'),
            ('ekran.son=kg_oku64(zaman);', ''),
            ('ael_ac(d,y,argv,ael_ortam(r),pid)', 'ael_ac(d,y,argv,[],pid)'),
            ('eğer av_paket_sahibi==r { av_paket_sahibi=0; }', '')):
        k = degistir(k, eski, yeni)
    bekle = k[k.index('işlev av_ag_bekle('):k.index('işlev av_elf_tcp(')]
    k = degistir(k, bekle, bekle.replace('t+8', 's+24'))
    img = imaj(w, k, d)
    adlar = ['zincir', 'soket', 'ekran', 'paket', 'ortam']
    yakala('ARM süreç', AssertionError, str([(1, a) for a in adlar]),
           lambda: sinav(img, d, 1, adlar, (1,)))


def x86(w, d):
    kayit()
    for gen, yuk in ((1024, 768), (1920, 1080)):
        ekran = Masa(None, gen, yuk)
        veri = b'\n'.join(beklenen(gen, yuk, ILK))
        ekran.denetle('Sağlam', veri=veri)
        bozuk = veri[:-1]+bytes([veri[-1] ^ 1])
        yakala('Piksel', ValueError, 'ekran farkı', lambda: ekran.denetle('Bozuk', veri=bozuk))
    k = degistir(CEKIRDEK.read_text(encoding='utf-8'),
                 'KS_PROGRAM_ONBELLEK_BOYU: tam64 = 1572864;',
                 'KS_PROGRAM_ONBELLEK_BOYU: tam64 = 32768;')
    yakala('ELF tekrar okundu', AssertionError, "('ELF isabeti', 0, 1)", lambda: kos(w, d, k))


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='sabotaj108-') as td:
        {'aarch64': arm, 'x86_64': x86}[sys.argv[1]](Path(td).resolve(), sys.argv[2])
