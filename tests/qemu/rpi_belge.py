"""Kart listesini doğrula. Örnek dnsmasq ayarını başlatmadan ve sistem ayarlarını okumadan denetle."""
from pathlib import Path
import re
import shutil
import subprocess
from calisma_dizini import calisma_dizini


def kart_listesi():
    d = Path('docs/drivers/rpi4_sinama.md').read_text(encoding='utf-8')
    a = Path('belgeler/KEMGU_Raspberry_Pi.md').read_text(encoding='utf-8')
    for f in re.findall(r'[\w/.-]+\.(?:img|elf|dat|dtbo?|bin|txt)\b', Path('boot/rpi/dosyalar.txt').read_text(encoding='utf-8')):
        assert f in d, f
    for x in Path('boot/rpi/config.txt').read_text(encoding='ascii').splitlines():
        assert x in d, x
    for x in ['GPIO14', 'GPIO15', '3,3 V', '5 V 3 A', 'sha256sum -c', 'PLATFORM Pi 4']:
        assert x in d, x
    for x in ['0x80000', '0xfe340000', '0x3f201000', '0xfe201000', '0x00030058']:
        assert x in a, x
    print('Donanım listesi, ürün yazılımı, config ve adresler OK')


def denetle(metin):
    kart_listesi()
    assert 'BOOT_ORDER=0xf12' in metin
    blok, = re.findall(r'```ini\n([^`]+)```', metin)
    assert {'port=0', 'bind-interfaces', 'enable-tftp=eth0', 'interface=eth0',
            'tftp-root=/srv/kemgu/pi'} <= set(blok.splitlines())
    if shutil.which('dnsmasq'):
        with calisma_dizini(prefix='pi-net-', soket=False) as td:
            ornek = Path(td)/'ornek.conf'
            ornek.write_text(blok, encoding='ascii')
            subprocess.run(['dnsmasq', '--test', f'--conf-file={ornek}'], check=True)
    else:
        print('ATLANDI (dnsmasq yok): Pi belgesi dnsmasq sözdizimi')


if __name__ == '__main__':
    denetle(Path('docs/drivers/rpi4_tftp.md').read_text(encoding='utf-8'))
