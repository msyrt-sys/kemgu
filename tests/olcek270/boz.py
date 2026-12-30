"""Geçici ELF'te bağımsız belirtiler üret. Derleme hatası veya zaman aşımı ret sayılmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from olcek import KAYNAK, degis, kos, oku

# Üç ayrı uygulama başlık, araç ve fare hatalarını birbirinden ayırır.
BOZ = [
    ('pnc_masa_boyutla(m,mantik_gen,mantik_yuk/16*16-MASA_CUBUK_YUK);',
     'pnc_masa_boyutla(m,mantik_gen,mantik_yuk/16*16-MASA_CUBUK_YUK); pnc_dose_yon(m,1,1,0);'),
    ('y-bas,kod,TERM_ON,1);', 'y-bas,kod,TERM_ON,1); eğer tr.tur==MENU_SAAT { ver 0; }'),
    ('x+g>son ve y>=ARAC_UST ve t.tur==MENU_DOSYALAR', 'yanlış'),
    ('t.basili=no; m.sekme=0;', 't.basili=no; eğer t.tur==MENU_DUZENLE { t.basili= -1; } m.sekme=0;'),
    ('m.fare_x=masa_mantiksal(a.fiz_x);', 'm.fare_x=0;'),
    ('ortak.arayuz_olcegi=200;', 'ortak.arayuz_olcegi=150;'),
    ('(AYAR_YUK-SATIR)/2)*tr.olcek;', '(AYAR_YUK-SATIR)/2+1)*tr.olcek;'),
    ('term_sayi_koy(yaz,4,sis_alan(oku,3));', 'term_sayi_koy(yaz,4,ef);'),
    ('term_sayi_koy(yaz,2,e|(e<<32));', 'term_sayi_koy(yaz,2,ab);'),
    ('term_sayi_koy(yaz,1,b|(b<<32));', 'term_sayi_koy(yaz,1,ab);'),
]


def dene():
    s = oku(KAYNAK)
    for eski, yeni in BOZ:
        assert eski != yeni
        s = degis(s, eski, yeni)
    with TemporaryDirectory(dir='build', prefix='boz270-') as td:
        ret = kos(Path(td).resolve(), s)
    assert 'imlec' in ret and 'kayit' in ret and 'pencere' in ret, ret
    for tur, kod in [('SAAT', 6), ('DOSYALAR', 17), ('DUZENLE', 40)]:
        assert ((1024, 768), 200, tur, kod) in ret, (tur, kod)
    assert any(a[:2] == ('Yazı', 100) for a in ret)
    for o in (125, 150, 200):
        assert any(a[:2] == ('şerit', o) for a in ret), o
    print('KIRMIZI270', len(BOZ), 'bozma')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene()
