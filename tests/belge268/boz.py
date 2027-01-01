"""Üretim kaynağının geçici kopyasında bağımsız olayları boz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from kapi import KAYNAK, degis, denetle, kos, oku


def boz():
    s = oku(KAYNAK)
    # Doğru dosyada her hata ayrı bir olayda gözlemlenir.
    for eski, yeni in [
        ('eğer kod== -12 { ver "Bellek az. Pencere kapatın"; }', 'eğer kod== -12 { ver "Belge açılamıyor"; }'),
        ('eğer n<=0 veya n>adet {', 'eğer n!=adet {'),
        ('eğer n== -19 { ver n; }', 'eğer n== -19 { ver -5; }'),
        ('eğer son!=damga { ver -116; }', 'eğer son!=damga { ver -5; }'),
        ('eğer once>0 ve once!=damga { ver -116; }', 'eğer once>0 ve once!=damga { ver -5; }'),
        ('ver "Okuma yarım kaldı. Yeniden açın.";', 'ver "Kısa okuma";'),
        ('ver "Belge çok büyük";', 'ver "Belge açılamadı";'),
        ('MENU_GORUNTULEYICI ve mod==2 ve kod==33', 'MENU_GORUNTULEYICI ve mod==2 ve kod==34'),
        # Sınırda erken dön. İletişim kutusu sonraki olayı yutmasın.
        ('metin_uzunluk(m)>BELGE_SINIRI-b.t.boy+(son-bas) { b.ileti="Tampon dolu";',
         'metin_uzunluk(m)>=BELGE_SINIRI-b.t.boy+(son-bas) { b.ileti="Dolu";'),
        ('ad=="script" veya ad=="style" veya ad=="title"', 'ad=="script" veya ad=="style" veya ad=="yok"'),
        ('değişken y: tam32=0-t.web.kaydir%WEB_GRUP;', 'değişken y: tam32=1-t.web.kaydir%WEB_GRUP;'),
    ]:
        s = degis(s, eski, yeni)
    with TemporaryDirectory(dir='build', prefix='boz268-') as td:
        ret, ram = kos(Path(td).resolve(), s, olc=False)
    beklenen = {'hazir', 'yuva_don', 'ikinci', 'yarim', 'aygit', 'degis', 'oncesi', 'fazla', 'metin_ara',
                'ekle', 'html_katla', 'html_ara', 'sik'}
    assert set(ret) == beklenen, ret
    try:
        denetle(ret, ram)
    except AssertionError as e:
        assert e.args == (ret,), e
        print('KIRMIZI', *ret)
    else:
        raise AssertionError('Kapı bozuk olayları kabul etti')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    boz()
