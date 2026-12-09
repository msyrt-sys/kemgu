"""İşlevden dönüş, $? ve Ctrl+C/çıkış tuzaklarını sınar."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def kos(w):
    f = ('işlev donus {\necho giris\ndön 7; echo olmadi\necho olmadi\n}\n'
         'işlev dis {\ndonus\necho kod-$?\ndön 9\n}\n'
         'dis\necho dis-$?\n').encode()
    u, n, s = imajlar(w, {}, dosyalar={'donus.ks': f})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/veri')
        c.run('calistir donus.ks', b'giris\nkod-7\ndis-9\n')
        c.run('don 3', b'HATA don yalniz islev icinde\n')
        c.run('tuzak HATALI echo yok', b'HATA tuzak INT|CIKIS <komut veya ->\n')
        c.run('tuzak INT echo kesildi-$?')
        bas = seri.stat().st_size
        c.vurus('c', 'ctrl')
        wait_for(p, lambda: seri.read_bytes()[bas:] == b'kesildi-130\nKABUK_HAZIR\n')
        c.expected = c.output()
        c.run('echo $?', b'130\n')
        c.run('tuzak INT -')
        c.run('tuzak CIKIS echo dogru-cikis')
        bas = seri.stat().st_size
        c.input('kapat')
        wait_for(p, lambda: b'dogru-cikis\n' in seri.read_bytes()[bas:])
        v = seri.read_bytes()[bas:]
        assert v.count(b'dogru-cikis\n') == 1, v
    print('dön, $? ve INT/CIKIS tuzakları geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
