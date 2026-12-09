"""Dosyadan oku döngüsü, kısa son satır ve 4 KiB sınırını aşan satır."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def kos(w):
    metin = 'ağaç\r\n\nson satır'.encode()
    betik = b'iken oku s {\n echo satir:$s\n echo devam\n} < metin.txt\n'
    parca = b'x' * 4095 + b'\r\nikinci\n'
    dosyalar = {'metin.txt': metin, 'oku.ks': betik, 'parca.txt': parca,
                'uzun.txt': b'x' * 4097 + b'\n', 'bos.txt': b''}
    u, n, s = imajlar(w, {}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/veri')
        c.run('calistir -e oku.ks', 'satir:ağaç\ndevam\nsatir:\ndevam\nsatir:son satır\ndevam\n'.encode())
        c.run('iken oku s { echo ok; echo gec } < parca.txt', b'ok\ngec\nok\ngec\n')
        c.run('iken oku s { echo yok } < bos.txt')
        c.run('iken oku s { echo yok } < uzun.txt', b'HATA oku satir siniri\n')
        c.run('iken oku s { echo yok }', b'HATA iken oku dosya yonlendirmesi gerekli\n')
        c.run('echo $?', b'1\n')
    print('oku döngüsü boş/CRLF/sonlandırılmamış satırı ve 4 KiB sınırını doğruladı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
