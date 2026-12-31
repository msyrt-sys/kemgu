"""Yerel uzun sınama. Her geçici konuk derlenmeli ve seri porttan hata vermeli."""
from unittest.mock import patch

import dosya
import evre
import halka
from evre import olc, tek


def kirmizi(ad, beklenen, calistir):
    bekle = olc.bekle

    def satir_bekle(kapi, oku, uygun, **ayar):
        # Olağan kapı HATA belirince durabilir. Bozmada gerekçeyi de
        # sınamak için aynı seri satırın sonuna kadar bekle.
        def bitti(b):
            return uygun(b) and (b'HATA' not in b or b'\n' in b.split(b'HATA', 1)[1])
        return bekle(kapi, oku, bitti, **ayar)

    try:
        with patch.object(olc, 'bekle', satir_bekle):
            calistir()
    except AssertionError as e:
        # Derleme, zaman aşımı ve sayaç hataları geçerli bozma değildir.
        assert e.args and isinstance(e.args[0], bytes) and beklenen in e.args[0], e
        print('RED', ad, beklenen.decode(), flush=True)
        return
    raise AssertionError(('sessiz bozma', ad))


def surucu(modul, yol, eski, yeni, beklenen, calistir):
    kur = modul.kur

    def bozuk(w, taban):
        kur(w, taban)
        p = w/'drivers'/yol
        olc.yaz(p, tek(olc.oku(p), eski, yeni))

    with patch.object(modul, 'kur', bozuk):
        kirmizi((yol, eski), beklenen, calistir)


def dene():
    for ad in ('nvme', 'ahci', 'usb'):
        yol = ad+('/depo.kem' if ad == 'usb' else '/cekirdek.kem')
        eski = 's.sonuc=s.veri;' if ad == 'usb' else 's.sonuc=y.baytlar;'
        surucu(evre, yol, eski, 's.sonuc=[];', b'HATA oku', lambda: list(evre.olcum(ad)))
    for eski, yeni in [('lfn[dst+1]=b[src+1]', 'lfn[dst+1]=b[src]'),
                       ('b[n*2+1] olarak tam32', '0 olarak tam32')]:
        surucu(dosya, 'fs/fat32_dizin.kem', eski, yeni, b'HATA FAT', dosya.calistir)
    kaynak = halka.kaynak()
    for eski, yeni in [
        ('ver (bayrak&1)==0;', 'ver doğru;'),
        ('vblk_o32(p+4)!=n+1', 'yanlış'),
        ('vblk_o8(d+232+((bit-1) olarak tam64))!=0', 'yanlış'),
        ('değilse eğer id!=0', 'değilse eğer id==2'),
        ('idx+(adet olarak dtam16)', 'idx+(1 olarak dtam16)'),
        ('(ilk olarak tam32))&65535', '(ilk olarak tam32))'),
        ('b>16384-a', 'b>16384'),
        ('vt_zincir(d,1,ikinci', 'vt_zincir(d,1,ilk'),
        ('eğer değil vt_bos(q) { ver -4;', 'eğer yanlış { ver -4;'),
        ('q.kilitli veya q.bar<=0', 'q.bar<=0'),
        ('vblk_o16(q.dma+DO_USED+2)', 'vblk_o16(q.dma+DO_AVAIL+2)'),
        ('bm_bellek_oku(d+DO_DATA,a+b)', 'bm_bellek_oku(d+DO_DATA,a+b-1)'),
    ]:
        with patch.object(halka, 'kaynak', return_value=tek(kaynak, eski, yeni)):
            kirmizi(eski, b'VIRTIO HATA', halka.calistir)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Python doğrulamaları kapalı')
    dene()
