"""QEMU sanal RTC ve FAT32'nin ham dizin tarihini karşılaştırır."""
from datetime import datetime,timedelta
from pathlib import Path
import re
import sys

from dalga12_fat import Fat
from dalga12_kahin import Console,boot,fsck
from smp_kahin import bellek,sayac,semboller
from surec_imaj import imajlar


def kos(w):
    usb,nvme,sata=imajlar(w,{})
    taban=datetime(2031,6,15,10,20,30)
    with boot(w,usb[0],nvme,sata,rtc_baslangic=taban) as (q,p,ser):
        c=Console(w,q,p,ser)
        fadt=re.search(rb'^ACPI_TABLO FACP (\d+) (\d+)$',ser.read_bytes(),re.M)
        assert fadt and int(fadt[2])>108
        yuzyil=bellek(q,w,int(fadt[1])+108,1)[0]
        assert 14<=yuzyil<128
        assert sayac(q,w,semboller(w/'k.elf')['guc_rtc_yuzyil'],4)==yuzyil
        print('RTC_FADT Century CMOS',hex(yuzyil),flush=True)
        c.run('yaz saat.txt Deneme')
        an=[]
        c.run('saat',lambda b:an.append(datetime.strptime(b.decode().strip(),'%Y-%m-%d %H:%M:%S')))
        assert taban<=an[0]<taban+timedelta(minutes=2)
        c.shutdown()
    fat=Fat(usb[1].read())
    ad=next(ad for ad in fat.directory(fat.root) if ad.casefold()=='saat.txt')
    salise,sa,ta,_,deg_s,deg_t=fat.timestamp(ad)
    assert (sa,ta)==(deg_s,deg_t) and salise in (0,100)
    damga=datetime(1980+(ta>>9),(ta>>5)&15,ta&31,sa>>11,(sa>>5)&63,2*(sa&31)+salise//100)
    fark=abs((damga-an[0]).total_seconds())
    assert fark<=2,(an,damga)
    fsck(w,usb[1],'rtc')
    print('RTC_FAT',an[0].isoformat(),damga.isoformat(),'fark',fark,flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
