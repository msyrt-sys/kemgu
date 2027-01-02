"""durum, oku ve kaynak komutlarını gerçek kullanıcı oturumunda sınar."""
from pathlib import Path
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def kos(w):
    dosyalar = {
        'girdi.txt': '  Ağaç ve İş  \r\nsonraki\n'.encode(),
        'bos.txt': b'',
        'ayar.ks': b'ayarla K=profil\ncd /ram\nislev gosterge {\necho islev-$K\n}\n',
        'satir.ks': b'oku BETIK <<BIT\nburada\nikinci\nBIT\necho $BETIK\n',
    }
    usb, nvme, sata = imajlar(w, {}, dosyalar=dosyalar)
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/veri')
        c.run('ayarla x=b')
        c.run('durum $x { a|b) echo secilen; *) echo varsayilan; }', b'secilen\n')
        c.run('eşleş ağaç { a?) echo hayir; a*) echo desen; }', b'desen\n')
        c.run('durum ağ { a?) echo unicode; }', b'unicode\n')
        c.run('durum z { a) echo hayir; }')
        c.run('durum b { b) echo hayir; |*) echo bozuk; }', b'HATA durum bos desen\n')
        c.run('oku AD <girdi.txt')
        # Değer boşluklarıyla saklanır. Tırnaksız genişleme sözcüklere ayrılır.
        c.run('echo "$AD"', '  Ağaç ve İş  \n'.encode())
        c.run('echo $AD', 'Ağaç ve İş\n'.encode())
        c.run('oku AD <bos.txt', b'HATA oku girdi sonu\n')
        c.run('oku 4AD <girdi.txt', b'HATA oku degisken adi\n')
        c.run('calistir satir.ks', b'burada\n')
        c.run('kaynak ayar.ks')
        c.run('pwd; echo $K; gosterge', b'/ram\nprofil\nislev-profil\n')
        once = seri.stat().st_size
        c.input('oku B')
        wait_for(p, lambda: b'OKU HAZIR\n' in seri.read_bytes()[once:])
        c.input('klavyeden')
        wait_for(p, lambda: seri.read_bytes()[once:].endswith(b'KABUK_HAZIR\n'))
        assert komut(c, 'echo $B') == b'klavyeden\nKABUK_HAZIR\n'
    print('durum desenleri, ilk satır ve betiğin çağıran kapsama alınması doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
