"""Yalnız geçici ELF'i boz. Bir derleme ya da açılış hatası ret sayılmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from unittest.mock import patch

from gunluk import senaryolar, KAYNAK, Ret, degis, kos, oku

# Birbiriyle çakışmayan klavye eylemlerini aynı konukta sına.
BOZ = {
    'sonraki': ('belge_bul(&değişken b,b.aranan);', 'b.sec=-1;'),
    'kelime': ('(kod==331 veya kod==333) ve (mod&2)!=0',
               '(kod==331 veya kod==333) ve (mod&3)==3'),
    'yinele': ('belge_kisayol(&değişken b,21,is);', 'b.sec=-1;'),
    'tumunu_sec': ('t.dosya.capa=0; t.dosya.ileti="";', 't.dosya.capa=1; t.dosya.ileti="";'),
    'coklu': ('t.dosya.capa=capa;', 't.dosya.capa=-1;'),
    'f_yanlis': ('harf==101 veya (kod==28 ve t.tur==MENU_DOSYALAR)',
                 'kod==18 veya (kod==28 ve t.tur==MENU_DOSYALAR)'),
}


def dene(bozmalar):
    s = oku(KAYNAK)
    for eski, yeni in bozmalar.values():
        s = degis(s, eski, yeni)
    # Çakışmadan sonra dizin değişirse sonraki senaryoların başlangıcı
    # geçersizdir. O deneyde yalnız çakışmaya kadar ilerle.
    dizi = list(senaryolar())
    if 'on_kontrol' in bozmalar:
        dizi = dizi[:1+[ad for ad, _, _ in dizi].index('on_kontrol')]
    with TemporaryDirectory(dir='build', prefix='b254-') as td, patch('gunluk.senaryolar', lambda: dizi):
        try:
            kos(Path(td).resolve(), s, kare=False)
        except Ret as hata:
            assert set(bozmalar) <= set(hata.args[0]), hata
            print('KIRMIZI', *bozmalar)
        else:
            raise AssertionError('Bozma sessiz kaldı')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene(BOZ)
    dene({'on_kontrol': ('toplu:toplu,denetle:toplu', 'toplu:toplu,denetle:yanlış')})
