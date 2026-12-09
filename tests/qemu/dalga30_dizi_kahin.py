"""Kabuğun dizileri ve _ içinde _ döngüsünü gerçek konukta sınar."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def kos(w):
    plan = ('d=(a b c)\n'
            'echo ${d[1]}\n'
            'echo ${#d[@]}\n'
            'echo ${d[@]}\n'
            'için x içinde ${d[@]} { echo dizi-$x }\n'
            'echo bos-${d[99]}\n'
            'd=()\n'
            'için x içinde ${d[@]} { echo olmadi }\n'
            'echo ${#d[@]}\n').encode()
    dosyalar = {'dizi.ks': plan, 'bozuk.ks': b'd=(a b\necho olmadi\n'}
    u, n, s = imajlar(w, {}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/veri')
        c.run('calistir -e dizi.ks', b'b\n3\na b c\ndizi-a\ndizi-b\ndizi-c\nbos-\n0\n')
        c.run('calistir -e bozuk.ks', b'HATA betik satir 1: dizi atama kapanisi eksik\n')
        c.run('echo $?', b'1\n')
    print('Dizi indeks, uzunluk, bütün elemanlar, döngü ve geçersiz atama geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
