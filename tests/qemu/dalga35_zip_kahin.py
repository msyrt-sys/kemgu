"""ZIP komutlarını Python zipfile ve konuktan bağımsız FAT okuyucusuyla sınar."""
from io import BytesIO
from pathlib import Path
import struct
import sys
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from surec_imaj import imajlar


KAYNAKLAR = {'tek.txt': b'Aga\nsatir\n', 'bos.bin': b''}
TEKRAR = {'tekrar.txt': b'kemgu dalga 35\n' * 256}
UYELER = {
    'sakli.txt': b'sakli veri\n',
    'alt/akim.txt': b'deflate akim\n' * 80,
}


def girdi_zip():
    f = BytesIO()
    with ZipFile(f, 'w') as z:
        for (ad, veri), tur in zip(UYELER.items(), (ZIP_STORED, ZIP_DEFLATED), strict=True):
            z.writestr(ad, veri, compress_type=tur)
    iyi = f.getvalue()
    bozuk = bytearray(iyi)
    with ZipFile(BytesIO(iyi)) as z:
        son = z.infolist()[-1]
        assert son.compress_type == ZIP_DEFLATED
        assert z.testzip() is None
        # Yerel ve merkezi başlık aynı CRC değerini bildiriyor. Veri çözümü
        # tamamlandıktan sonra hesaplanan değer başlıklardan farklı olmalı.
        yapay_crc = son.CRC ^ 1
        struct.pack_into('<I', bozuk, son.header_offset+14, yapay_crc)
        merkez = bozuk.index(b'PK\x01\x02', son.header_offset)
        ikinci = bozuk.index(b'PK\x01\x02', merkez+4)
        struct.pack_into('<I', bozuk, ikinci+16, yapay_crc)
    with ZipFile(BytesIO(bozuk)) as z:
        assert z.testzip() == 'alt/akim.txt'
    return iyi, bytes(bozuk)


def yazilan_zip(veri, kaynaklar=KAYNAKLAR, *, tur=ZIP_STORED):
    with ZipFile(BytesIO(veri)) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(kaynaklar)
        for girdi in z.infolist():
            assert girdi.compress_type == tur, girdi
            assert z.read(girdi) == kaynaklar[girdi.filename]
            if tur == ZIP_DEFLATED:
                assert girdi.compress_size < girdi.file_size, girdi
                ad, ek = struct.unpack_from('<HH', veri, girdi.header_offset + 26)
                bas = girdi.header_offset + 30 + ad + ek
                assert (veri[bas] >> 1) & 3 == 1, 'İlk DEFLATE bloğu sabit Huffman olmalı'


def sikisan_zip(komut):
    komut('zip --deflate /ev/sikisan.zip /ev/veri/tekrar.txt', b'')
    komut('zip --deflate /ev/eksik.zip', b'HATA arsiv kaynak gerekli\n')
    komut('unzip /ev/sikisan.zip', b'')


def kos(w):
    iyi, bozuk = girdi_zip()
    usb, nvme, sata = imajlar(w, {}, dosyalar={**KAYNAKLAR, **TEKRAR, 'girdi.zip': iyi, 'crc.zip': bozuk})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('zip /ev/yerel.zip /ev/veri/tek.txt /ev/veri/bos.bin')
        c.run('zip /ev/yanlis.tar /ev/veri/tek.txt', b'HATA zip <arsiv.zip> <kaynak> ...\n')
        c.run('zip /ev/eksik.zip', b'HATA arsiv olustur <dosya.tar|.zip> <kaynak> ...\n')
        c.run('unzip /ev/veri/tek.txt', b'HATA unzip <arsiv.zip>\n')
        c.run('mkdir /ev/acilan')
        c.run('cd /ev/acilan')
        c.run('unzip /ev/veri/crc.zip', b'HATA ZIP CRC32\n')
        c.run('cat sakli.txt', b'HATA bulunamadi\n')
        c.run('cat alt/akim.txt', b'HATA bulunamadi\n')
        c.run('unzip /ev/veri/girdi.zip')
        c.run('unzip /ev/yerel.zip')
        sikisan_zip(c.run)
        c.run('sync')
        c.shutdown()

    fat = Fat(usb[1].read())
    yazilan_zip(fat.get('/yerel.zip'))
    yazilan_zip(fat.get('/sikisan.zip'), TEKRAR, tur=ZIP_DEFLATED)
    for ad, beklenen in {**KAYNAKLAR, **UYELER, **TEKRAR}.items():
        assert fat.get('/acilan/'+ad) == beklenen
    assert 'eksik.zip' not in fat.directory(fat.root) and 'yanlis.tar' not in fat.directory(fat.root)
    fsck(w, usb[1], 'zip')
    print('ZIP OK zipfile depolama, sabit Huffman, hatalı CRC ve yazmadan önce doğrulama')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
