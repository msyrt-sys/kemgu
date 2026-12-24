"""Betik döngü ve koşullarını QMP klavyeli gerçek konukta sınar."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar

BETIK = """ayarla D=bir
için x içinde a b c {
    echo $x
    için y içinde $D iki { echo $x-$y }
}
icin x icinde { echo gorunmez }
eğer koşul -f /diskler/usb0p2/notlar/günlük.txt
    echo dosya
son
eğer kosul -d /diskler/usb0p2/notlar
    echo dizin
son
eger kosul -d /diskler/usb0p2/notlar/günlük.txt
    echo gorunmez
degilse
    echo dosya-dizin-degil
son
eger kosul dosya != dizin
    echo farkli
son
eger kosul kardes = kardes
    echo esit
son
eger kosul -9223372036854775808 -lt -1
    echo sayi-kucuk
son
eger kosul +5 -ge 5
    echo sayi-esit
son
"""
KOTU = """echo gorunmez
için 4x içinde a b {
    echo gorunmez
}
"""
BEKLENEN = b'a\na-bir\na-iki\nb\nb-bir\nb-iki\nc\nc-bir\nc-iki\ndosya\ndizin\ndosya-dizin-degil\nfarkli\nesit\nsayi-kucuk\nsayi-esit\n'


def main(w):
    usb, nvme, sata = imajlar(w, {'dongu.ks': BETIK.encode(), 'hata.ks': KOTU.encode()})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('calistir -e /diskler/usb0p2/bin/dongu.ks', BEKLENEN)
        c.run('calistir /diskler/usb0p2/bin/hata.ks', b'HATA betik satir 2: gecersiz dongu degiskeni\n')
        c.run('kosul -f /diskler/usb0p2/notlar/yok', b'')
        c.run('echo $?', b'1\n')
        c.run('kosul 9223372036854775808 -gt 0', b'HATA kosul gecersiz sayi\n')
        c.run('kosul 1 -xx 2', b'HATA kosul isleci\n')
        c.shutdown()
    print('BETIK DONGU KOSUL OK')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
