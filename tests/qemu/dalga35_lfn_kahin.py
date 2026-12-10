"""FAT32 uzun adlarını konukta yazar, Python ve fsck.fat ile okur."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from surec_imaj import imajlar


DOSYALAR = {
    'İşğüşıçöA.txt': b'tam-yuva',
    'çağrışım_günlüğü_İzmir.txt': b'birinci',
    'çağrışım_günlüğü_İzmit.txt': b'ikinci',
}


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('mkdir /ev/lfn', b'')
        for ad, veri in DOSYALAR.items():
            c.run(f'yaz /ev/lfn/{ad} {veri.decode()}', b'')
            c.run(f'cat /ev/lfn/{ad}', veri+b'\n')
        c.run('yaz /ev/lfn/geçersiz?.txt hata', b'HATA dosya adi veya boyu\n')
        c.run('ls /ev/lfn', ''.join(ad+'\n' for ad in DOSYALAR).encode())
        c.shutdown()
    fat = Fat(usb[1].read())
    adlar = fat.get('/lfn')
    assert set(adlar) == set(DOSYALAR) | {'.', '..'}, adlar
    for ad, veri in DOSYALAR.items():
        assert fat.get('/lfn/'+ad) == veri, ad
    no = fat.directory(fat.root)['lfn'][0]
    ham = fat.chain(no)
    sira = []
    kisa = []
    for ofs in range(64, len(ham), 32):
        girdi = ham[ofs:ofs+32]
        if not girdi[0]:
            break
        if girdi[11] == 15:
            if girdi[0] & 64:
                sira.append(girdi[0] & 31)
        else:
            kisa.append(girdi[:11])
    birimler = [len(ad.encode('utf-16le'))//2 for ad in DOSYALAR]
    assert sira == [(n+12)//13 for n in birimler], (sira, birimler)
    assert len(set(kisa)) == 3 and b'~1' in kisa[1] and b'~2' in kisa[2], kisa
    fat.verify_info()
    fsck(w, usb[1], 'lfn')
    print('FAT32 LFN OK UTF-16LE, sıra, sağlama, kısa ad çakışması ve FSInfo')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
