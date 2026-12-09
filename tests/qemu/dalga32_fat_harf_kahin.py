"""Unicode uzun adlar: Python kâhini, FAT32 diski ve konuk yol çözümü."""

from pathlib import Path
import shutil
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, sha
from surec_imaj import imajlar


DOSYALAR={
    'Москва.txt':b'kirilik\n',
    'Κόσμος.txt':b'sigma\n',
    'Straße.txt':b'almanca\n',
    'Işık.txt':b'noktasiz\n',
    'İş.txt':b'noktali\n',
    '𐐀.txt':b'deseret\n',
}

ARAMALAR=('мОСКВА.TXT','ΚΌΣΜΟΣ.TXT','STRASSE.txt','ışık.TXT','iş.TXT',
          'İŞIK.TXT','ış.TXT','𐐨.TXT')


def katla(ad):
    return ad.translate(str.maketrans('Iİ','ıi')).casefold()


def konak(kaynak):
    subprocess.run(['fsck.fat','-n',kaynak],check=True,capture_output=True)
    fat=Fat(kaynak.read_bytes())
    mtype=shutil.which('mtype')
    for ad,veri in DOSYALAR.items():
        assert fat.get(f'/VERI/{ad}')==veri, ad
        if mtype:
            assert subprocess.check_output([mtype,'-i',kaynak,f'::/VERI/{ad}'])==veri, ad
    if not mtype:
        print('ATLANDI (mtools yok): mtype ile uzun ad okuma. Python ve fsck.fat doğruladı.')


def kos(w):
    karsilik={katla(ad):veri for ad,veri in DOSYALAR.items()}
    olumlu=[ad for ad in ARAMALAR if katla(ad) in karsilik]
    olumsuz=[ad for ad in ARAMALAR if katla(ad) not in karsilik]
    assert len(olumlu)==6 and len(olumsuz)==2
    def betik(adlar):
        return ''.join(f'cat /diskler/nvme0p1/VERI/{ad}\n' for ad in adlar).encode()
    programlar={'harf.ks':betik(olumlu),'nokta.ks':betik(olumsuz[:1]),'ayri.ks':betik(olumsuz[1:])}
    usb,nvme,sata=imajlar(w,programlar,dosyalar=DOSYALAR)
    once=sha(nvme.disk)
    konak(w/'surec.fat')
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        c.run('calistir /ev/bin/harf.ks',b''.join(karsilik[katla(ad)] for ad in olumlu))
        c.run('calistir /ev/bin/nokta.ks',b'HATA betik satir 1: bulunamadi\n')
        c.run('calistir /ev/bin/ayri.ks',b'HATA betik satir 1: bulunamadi\n')
        c.shutdown()
    assert once==sha(nvme.disk)
    print('FAT32 HARF OK altı eşleşme, iki Türkçe ret ve değişmeyen disk')


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
