"""Dört hatanın da beklenen nedenle reddedildiğini ayrı süreçlerde göster."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


PYTHON = [sys.executable, '-IB', '-X', 'utf8']
DIZIN = Path(__file__).parent


def reddet(komut, kod, ileti):
    sonuc = subprocess.run(komut, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8')
    if sonuc.returncode != kod or ileti not in sonuc.stdout:
        raise AssertionError((komut, sonuc.returncode, ileti, sonuc.stdout))
    print(f'Beklenen ret ({kod}) {ileti}')


def denetle():
    with TemporaryDirectory(dir='build') as dizin:
        p = Path(dizin)/'bozuk.py'
        p.write_text('import eksik_modul167\n', encoding='utf-8')
        reddet([*PYTHON, DIZIN/'denetle.py', p], 1, 'Senaryo yüklenemedi')
    reddet(['bash', 'tests/drivers/dalga29_x86.sh', 'eksik_167', '--denetle'],
           2, 'Bilinmeyen QEMU senaryosu: eksik_167')
    reddet([*PYTHON, '-c', """
import sys
sys.path.insert(0, 'tests/drivers/yerlesim164')
import denetle as d
d.denetle(d.hucreler('bozuk.py', "uygulama_hucre(c, 72, 92, '> ')"), d.Counter())
"""], 1, 'modelle çelişen sabit konum (72, 92)')
    # Başarılı dönüşü koru, yalnız önkoşul iletisini sustur.
    reddet([*PYTHON, '-c', """
import sys
sys.path.insert(0, 'tests/drivers/senaryo167')
import sina
with sina.patch.object(sina.k, 'print', create=True):
    sina.Sinama('test_atlama').debug()
"""], 1, 'Sessiz atlama')


if __name__ == '__main__':
    denetle()
