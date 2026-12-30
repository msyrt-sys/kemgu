"""Yalnız geçici ELF'i boz. Derleme, açılış ve zaman aşımı ret sayılmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from masa import KAYNAK, degis, kos, oku

# Her bozmaya ayrı sonuç adı gerekir. Onay iptalinde isteği gönderme.
BOZ = {
    'basa_sec': ('kod==327 { ver satir_sec_ok(d,328,mod);', 'kod==327 { ver yanlış;'),
    'sona_sec': ('kod==335 { ver satir_sec_ok(d,336,mod);', 'kod==335 { ver yanlış;'),
    'kalici': ('a.tema=sis_bayt_al(is);', 'a.tema=0;'),
    'tavan': ('geri=t.konsol.gecmis_boy;', 'geri=0;'),
    'pid': (' ve değil kag_esit(ileti,"Süreç numarası panoda")', ''),
    'kilit': ('t.gorev.onay=t.gorev.sec;', 't.gorev.onay=t.gorev.sec; t.gorev.sec=0;'),
    'yakin': ('t.galeri.yakin=tarama_yakinlik(t.galeri.yakin,u olarak tam32);', 't.galeri.yakin=1;'),
    'ters': ('secim=gecis_adim+n-1;', 'secim=gecis_adim+1;'),
}


def dene():
    s = oku(KAYNAK)
    for eski, yeni in BOZ.values():
        s = degis(s, eski, yeni)
    with TemporaryDirectory(dir='build', prefix='b261-') as td:
        hata = kos(Path(td).resolve(), s)
        assert set(BOZ) <= set(hata), hata
        print('KIRMIZI', *hata)


def kare(ad, eski, yeni):
    # İlk farklı pikselin beklenen adı olmalı. Derleyici tanısı ya da
    # zaman aşımı bu deneyi geçiremez.
    s = degis(oku(KAYNAK), eski, yeni)
    with TemporaryDirectory(dir='build', prefix='k261-') as td:
        try:
            kos(Path(td).resolve(), s)
        except AssertionError as e:
            if not e.args or not isinstance(e.args[0], tuple) or e.args[0][:2] != (ad, 'ilk fark'):
                raise
            print('KIRMIZI', *e.args[0])
        else:
            raise AssertionError(('Kare bozması sessiz', ad))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene()
    kare('tavan', 'bos=h.kod==32 ve h.arka==PNC_IC;', 'bos=h.arka==PNC_IC;')
    kare('saat', 'ust+ayar_y(ayar_sira(eski))*t.olcek;', 'ust+ayar_y(ayar_sira(yeni))*t.olcek;')
