"""G6 güç veya açılış ayarını değiştir. sol ve bios yalnız sonraki açılışı ayarlar."""
import argparse
from getpass import getpass
import os
from pathlib import Path
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'amt'))
from m900 import guc, STATE
from acilis import hazirla

G6 = '10.57.0.2'


def parola_oku(yol):
    fd = os.open(yol, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        bilgi = os.fstat(fd)
        if (not stat.S_ISREG(bilgi.st_mode) or bilgi.st_uid != os.getuid()
                or stat.S_IMODE(bilgi.st_mode) != 0o600):
            raise ValueError('Özel bir dosya gerekli')
        ham = f.read(1025)
    deger = ham.removesuffix(b'\n').removesuffix(b'\r')
    if not deger or len(ham) > 1024 or any(b in deger for b in (b'\0', b'\r', b'\n')):
        raise ValueError('Tek satır gerekli')
    return deger.decode('utf-8')


def parola_al():
    try:
        return parola_oku(Path.home()/'.config/kemgu/amt_g6')
    except FileNotFoundError:
        parola = getpass('G6 AMT parolası: ')
        if not parola:
            raise ValueError('Boş parola')
        return parola


def uygula(komut, parola, hedef=G6, port=16992):
    if hedef not in (G6, '127.0.0.1'):
        raise ValueError('G6 veya yerel sınama adresi gerekli')
    adres = f'http://{hedef}:{port}/wsman'
    if komut in ('sol', 'bios'):
        hazirla(adres, parola, komut == 'bios')
    else:
        guc(adres, 'admin', parola, komut)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('komut', choices=(*STATE, "sol", "bios"))
    try:
        uygula(p.parse_args().komut, parola_al())
    except Exception:
        # HTTP hata metni ve sunucu yanıtı günlüğe taşınmaz.
        p.exit(1, 'G6 güç komutu uygulanamadı. Dosya izinlerini ve WS-Man durumunu inceleyin.\n')
