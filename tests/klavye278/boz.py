"""Geçici kaynakta derlenen bozmalar. Derleme veya bekleme hatasını ret sayma."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from klavye import kos
from olcum import KAYNAK, degis, m, olc, oku


def aygit(w):
    ac = m.kabuk_ac

    def tablet(*args, ek, **kw):
        return ac(*args, ek=(*ek, '-device', 'virtio-tablet-device'), **kw)

    with patch.object(m, 'kabuk_ac', tablet):
        try:
            kos(w, KAYNAK, [])
        except AssertionError as e:
            assert e.args and 'tablet' in str(e.args[0]).lower(), e
            print('KIRMIZI278 aygıt', e.args[0])
        else:
            raise AssertionError('Tablet algılanmadı')


def boz(w):
    s = oku(KAYNAK)
    # Sonraki Esc odağı geri alabilsin. Döngüyü bitirmek yerine
    # ters sekmede kapat düğmesini seçili bırak.
    for eski, yeni in [
        ('m.sekme=(m.sekme+1+(mod olarak tam32))%3;', 'm.sekme=(m.sekme+1-(mod olarak tam32))%3;'),
        ('adim=64;', 'adim=32;'),
        ('(sis_alan(olay,4)&1)!=0 { adim=1;', '(sis_alan(olay,4)&1)!=0 { adim=2;'),
        ('(kod==15 veya kod==331 veya kod==333)', '(kod==15 veya kod==333)'),
        ('ver (16+i) olarak tam64;', 'ver kod;'),
        ('ham_kod==15 ve ham_mod==1) { menu.secim=', 'ham_kod==15 ve ham_mod==0) { menu.secim='),
        ('super!=0 ve ham_kod==88', 'super!=0 ve ham_kod==87'),
    ]:
        s = degis(s, eski, yeni)
    ek = [('harf', [1], f'masa_harf_kodu(50,{ord("s")})==31'),
          ('menu', [(59, 4), 336, 336, (15, 1)], 'menu.acik ve menu.secim==1'),
          ('kesit', [1, 347, (88, 1)], 'kesit.acik')]
    for ad in ('asil', 'bozuk'):
        (w/ad).mkdir()
    assert not olc(w/'asil', oku(KAYNAK), ek)
    ret = olc(w/'bozuk', s, ek)
    assert ret == ['geri', 'hizli', 'ince', 'sol', 'ters', 'harf', 'menu', 'kesit'], ret
    print('KIRMIZI278', *ret)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    for islem in (aygit, boz):
        with TemporaryDirectory(dir='build', prefix='b278-') as td:
            islem(Path(td).resolve())
