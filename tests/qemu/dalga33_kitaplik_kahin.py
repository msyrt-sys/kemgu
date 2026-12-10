"""Kaynaklanan işlevleri, konumsal kapsamı ve özyinelemeyi QEMU'da denetle."""

from pathlib import Path
import re
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


KITAPLIK = b"""echo yuk-$1-$2
islev sayac {
 yerel N=$1
 echo gir-$N
 eger kosul $N -gt 0
  sayac $(($N-1))
 son
 echo cik-$N
}
islev durumkod {
 yerel N=donus
 don 7
 echo ulasilmaz
}
islev sonsuz {
 yerel N=$1
 echo $N
 sonsuz $1
}
"""

BOZUK = b"""hata_durdur
islev durumkod {
 echo bozuk
}
islev sizinti {
 echo sizinti
}
cat /ev/olmayan
"""

CAGIRAN = b"""echo once-$1-$2
kaynak kitap.ks ic bir
echo sonra-$1-$2
"""



def kos(w):
    usb, nvme, sata = imajlar(w, {}, dosyalar={'kitap.ks': KITAPLIK, 'bozuk.ks': BOZUK, 'cagiran.ks': CAGIRAN})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('kaynak', b'HATA kaynak <betik> [arguman...]\n')
        c.run('cd /diskler/usb0p2/veri')
        c.run('kaynak kitap.ks dis iki', b'yuk-dis-iki\n')
        c.run('ayarla N=dis')
        c.run('sayac 3', b'gir-3\ngir-2\ngir-1\ngir-0\ncik-0\ncik-1\ncik-2\ncik-3\n')
        c.run('echo $N', b'dis\n')
        c.run('echo $#', b'0\n')
        c.run('durumkod')
        c.run('echo $?', b'7\n')
        c.run('calistir -e cagiran.ks dis iki', b'once-dis-iki\nyuk-ic-bir\nsonra-dis-iki\n')
        c.run('yerel N=yok', b'HATA yerel yalniz islev icinde\n')

        def derinlik(sonuc):
            satirlar = sonuc.splitlines()
            assert satirlar[:-1] == [b'sinir'] * 8, satirlar
            assert re.fullmatch(rb'HATA (?:betik satir \d+: )?islev derinlik siniri', satirlar[-1]), satirlar

        c.run('sonsuz sinir', derinlik)
        c.run('echo $?', b'1\n')
        c.run('echo $N', b'dis\n')
        c.run('sayac 1', b'gir-1\ngir-0\ncik-0\ncik-1\n')
        c.run('kaynak bozuk.ks', b'HATA betik satir 8: bulunamadi\n')
        c.run('durumkod')
        c.run('echo $?', b'7\n')
        c.run('sizinti', b'HATA bilinmeyen komut\n')
        c.shutdown()
    print('KITAPLIK OK kaynak argümanları, yerel kapsam, özyineleme sınırı ve yükleme geri alımı', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
