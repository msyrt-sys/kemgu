"""Altı uygulamada ayrı davranışları aynı geçici ELF içinde boz."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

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


# Her değişikliği tek başına derle. Bir önceki hata diğerini gizlemesin.
CIZIM = {
    'surukle': ('masa_acilan_seritler(h,m,o,p);', ''),
    'kaydir': ('hedef+adim*gen', 'hedef'),
    'belge': ('eğer dizi_al(olcu,0)==satir { ver dizi_al(olcu,1); }',
              'eğer dizi_al(olcu,0)==satir { ver 0; }'),
    'bos': ('iken desen!=0 {', 'iken desen<0 {'),
    'uygulama': ('masa_acilan_seritler(h,m,p,ust); ortuldu=doğru;', 'ortuldu=doğru;'),
    'resim': ('tarama_piksel(r,sx,sy);', 'tarama_piksel(r,sx,sy)^1;'),
    'izle': ('eğer sol>bas { masa_satir_doldur(taban,bas,sol,pnc_tema_renk(once,ic.tema)); }\n}',
             'eğer sol>bas ve tam218_mi() { masa_satir_doldur(taban,bas,sol,pnc_tema_renk(once,ic.tema)); }\n}'),
}


def cizim():
    for ad, (a, b) in CIZIM.items():
        with TemporaryDirectory(dir='build', prefix='boz218-') as td:
            s = olc.degis(olc.oku(olc.KAYNAK), a, b)
            try:
                olc.kos(Path(td).resolve(), True, s, rgb=True)
            except AssertionError as e:
                if not e.args or not isinstance(e.args[0], tuple) or e.args[0][:2] != (ad, 'ilk fark'):
                    raise
                print('KIRMIZI', e)
            else:
                raise AssertionError(ad)


def cop():
    # Yalnız geçici FAT içindeki f000. Hem silme hem geri alma diskte doğrulanır.
    tus = olc.tus
    adimlar = {
        'liste': (olc.OLAY['liste'], 't218.dosya.kurulu ve dizi_boyut(t218.dosya.girdiler)==1000'),
        'bas': (tus(327), 't218.dosya.sec==0 ve kag_esit(dizi_al(t218.dosya.girdiler,0).ad,"f000")'),
        'onay': (tus(339), 't218.kutu.tur==KUTU_ONAY'),
        'cop': (tus(18, 101), 'kag_esit(t218.dosya.ileti,"Çöpe taşındı") ve sis_bilgi("/ev/liste/f000",is)!=0'),
        'ac': (tus(65), 't218.dosya.cop ve dizi_boyut(t218.dosya.girdiler)==1'),
        'sec': (tus(327), 't218.dosya.sec==0'),
        'geri': (tus(44, mod=2), 'kag_esit(t218.dosya.ileti,"Geri alındı") ve sis_bilgi("/ev/liste/f000",is)==0'),
    }
    olay = {ad: o for ad, (o, k) in adimlar.items()}
    kontrol = {ad: k for ad, (o, k) in adimlar.items()}
    with patch.dict(olc.OLAY, olay, clear=True), patch.dict(olc.KONTROL, kontrol, clear=True):
        for bozuk in (False, True):
            s = olc.oku(olc.KAYNAK)
            if bozuk:
                s = olc.degis(s, 'dosya_tus(&değişken t,66,0,is);', '')
            with TemporaryDirectory(dir='build', prefix='cop218-') as td:
                try:
                    olc.kos(Path(td).resolve(), True, s, rgb=True)
                except AssertionError as e:
                    if not bozuk or 'HATA218 geri' not in str(e):
                        raise
                    print('KIRMIZI Ctrl+Z')
                else:
                    assert not bozuk


if __name__ == '__main__':
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    boz()
    cop()
    cizim()
