"""Örnek dnsmasq ayarını başlatmadan ve sistem ayarlarını okumadan denetle."""
from pathlib import Path
import re
import shutil
import subprocess
from calisma_dizini import calisma_dizini


def denetle(metin):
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
        print('ATLANDI dnsmasq sözdizimi (araç yok)')


if __name__ == '__main__':
    denetle(Path('docs/drivers/rpi4_tftp.md').read_text(encoding='utf-8'))
