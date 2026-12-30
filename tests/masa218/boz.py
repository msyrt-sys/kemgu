"""Altı uygulamada ayrı davranışları aynı geçici ELF içinde boz."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import olc

BOZ = {
    'son': ('hedef=dizi_boyut(t.dosya.girdiler)-1;', 'hedef=0;'),
    'bos_pano': ('Panoda dosya veya görüntü yok', 'Bilinmeyen hata'),
    'dosya_yapistir': ('dosya_cop_ad(pano_dosya.yol)', '"yanlis"'),
    'yakin': ('tarama_yakinlik(t.galeri.yakin,u olarak tam32)', '1'),
    'son_resim': ('s=dizi_boyut(t.galeri.adlar)-1;', 's=0;'),
    'yol_geri': ('erisim.girdi=erisim.onceki_girdi;', 'erisim.girdi="bozuk";'),
    'pid': ('pano=pano_sakla(masa_izleme_sayi(t.gorev.sec,is),pano_taban);', 'pano="";'),
    'geri': ('metin_uzunluk(g)==0,g);', 'metin_uzunluk(g)==0,"b");'),
    'tum_belge': ('b.sec=0; b.t.yer=b.t.boy;', 'b.sec=0; b.t.yer=0;'),
}


def boz():
    s = olc.oku(olc.KAYNAK)
    for a, b in BOZ.values():
        s = olc.degis(s, a, b)
    # İlk retten sonra da diğer uygulamaların sonuçlarını al.
    with TemporaryDirectory(dir='build', prefix='boz218-') as td:
        olc.kos(Path(td).resolve(), True, s, ret=set(BOZ))


if __name__ == '__main__':
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    boz()
