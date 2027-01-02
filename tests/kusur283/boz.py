"""Yalnız geçici konuk ELF'ini değiştir. Derleme hatası bozma sayılmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import kapi
from boy import TAVAN, sinir


def dene():
    sinir(TAVAN)
    for n in (TAVAN+1, 1573520):
        try:
            sinir(n)
        except ValueError:
            print('RED imaj', n)
        else:
            raise AssertionError(n)
    try:
        kapi.eslik(['2000'], ['1999'])
    except AssertionError as e:
        assert e.args[0][0] == 'mimari farkı'
        print('RED eşlik')
    else:
        raise AssertionError('Tek taraflı fark kaçtı')

    s = kapi.kod()
    for eski, yeni, iz in (
        ('sis_alan(adres+i,0)!=sis_alan(is+i,0)', 'yanlış', '0\n0\n0\n-116\nFD330\nSON283'),
        ('&255)!=sis_bayt_al(is+i)', '&255)!=sis_bayt_al(is+i) ve yanlış', '97'),
        ('once[i]!=sonra[i]', 'yanlış', '94'),
        ('metinsel ve bayt==0', 'yanlış', '96'),
        ('fd== -105 ve i<butce', 'fd== -104 ve i<butce', '81'),
        ('i<butce', 'i<=butce', '82'),
        ('fd== -105 ve i<butce', 'fd<0 ve i<butce', '83'),
        ('eğer r<0 { ver r; }\n        fd=bagla283', 'fd=bagla283', '84'),
    ):
        assert s.count(eski) == 1, eski
        with TemporaryDirectory(dir='build', prefix='boz283-') as td, patch.object(
                kapi, 'kod', return_value=s.replace(eski, yeni)):
            try:
                kapi.kos(Path(td).resolve()/'arm')
            except AssertionError as e:
                if iz.isdigit():
                    assert e.args[0][0] == 'çıkış' and e.args[0][1] == (iz+'\n').encode(), e
                else:
                    assert iz in e.args[0], e
                print('RED', eski)
            else:
                raise AssertionError(('Bozma kaçtı', eski))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene()
