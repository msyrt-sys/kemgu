"""Klavye, GOP imleci ve FAT'taki kalıcı baytlar üzerinden düzenleyici geçmişi."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from duzenle_kahin import du_ekran, tamam, tus, yaz
from surec_imaj import imajlar


YOL = '/ev/veri/duz.txt'
KOMUT = 'baslat duzenle /ev/veri/duz.txt'
ILK = ['ilk', 'ara ara ara', 'son', '']
TEK = ['ilk', 'yeni ara ara', 'son', '']
HEPSI = ['ilk', 'yeni is is', 'son', '']


def kos(w):
    usb, nvme, sata = imajlar(w, {'duzenle.elf': (w/'duzenle.elf').read_bytes()},
                             dosyalar={'duz.txt': '\n'.join(ILK).encode()})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)

        def ekran(satirlar, y, x, kirli=False, ileti=''):
            du_ekran(c, YOL, satirlar, y, x, kirli, ileti)

        def bul(arama, yon):
            tus(c, yon, ctrl=True)
            yaz(c, arama+'\n')

        def degistir(eski, yeni, kip, onay='e'):
            tus(c, 'h', ctrl=True)
            for metin in (eski, yeni, kip):
                yaz(c, metin+'\n')
            tus(c, onay)

        c.input(KOMUT)
        ekran(ILK, 0, 0)
        bul('', 'f')
        ekran(ILK, 0, 0, ileti='  Arama metni boş')
        bul('ara', 'f')
        ekran(ILK, 1, 0, ileti='  Bulundu')
        bul('ara', 'b')
        ekran(ILK, 1, 8, ileti='  Bulundu')
        tus(c, 'g', ctrl=True)
        yaz(c, '1\n')
        ekran(ILK, 0, 0)
        degistir('ara', 'yeni', '1', onay='h')
        ekran(ILK, 0, 0, ileti='  İptal')
        degistir('ara', 'yeni', '1')
        ekran(TEK, 1, 4, True, '  Değiştirilen 1')
        tus(c, 'z', ctrl=True)
        ekran(ILK, 0, 0)
        tus(c, 'y', ctrl=True)
        ekran(TEK, 1, 4, True)
        degistir('ara', 'is', '2')
        ekran(HEPSI, 3, 0, True, '  Değiştirilen 2')
        tus(c, 'z', ctrl=True)
        ekran(TEK, 1, 4, True)
        tus(c, 'y', ctrl=True)
        ekran(HEPSI, 3, 0, True)
        tus(c, 's', ctrl=True)
        ekran(HEPSI, 3, 0, ileti='  Kaydedildi')

        # Aynı baytlarla değişim ayrı bir geri alma adımı veya kirli belge yaratmaz.
        degistir('is', 'is', '2')
        ekran(HEPSI, 3, 0, ileti='  Değiştirilen 2')
        tus(c, 'z', ctrl=True)
        ekran(TEK, 1, 4, True)
        tus(c, 'y', ctrl=True)
        ekran(HEPSI, 3, 0)
        tus(c, 'q', ctrl=True)
        tamam(c, 'duzenle', 1)
        c.shutdown()

    assert Fat(usb[1].read()).get('/VERI/duz.txt') == '\n'.join(HEPSI).encode()
    fsck(w, usb[1], 'duzenle-gecmis')
    print('DUZENLE OK ileri/geri ara, tek/tümünü değiştir, imleç, kaydet ve geçmiş')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
