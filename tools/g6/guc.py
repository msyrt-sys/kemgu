"""G6 güç komutlarını ayrı bir parola dosyasıyla çalıştır."""
import argparse
import os
from pathlib import Path
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'amt'))
from m900 import guc, STATE

G6 = '10.57.0.2'


def parola_oku(yol):
    fd = os.open(yol, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        bilgi = os.fstat(fd)
        if (not stat.S_ISREG(bilgi.st_mode) or bilgi.st_uid != os.getuid()
                or bilgi.st_mode & 0o077):
            raise ValueError('Özel bir dosya gerekli')
        ham = f.read(1025)
    deger = ham.removesuffix(b'\n').removesuffix(b'\r')
    if not deger or len(ham) > 1024 or any(b in deger for b in (b'\0', b'\r', b'\n')):
        raise ValueError('Tek satır gerekli')
    return deger.decode('utf-8')


def uygula(komut, parola, hedef=G6, port=16992):
    if hedef not in (G6, '127.0.0.1'):
        raise ValueError('G6 veya yerel sınama adresi gerekli')
    guc(f'http://{hedef}:{port}/wsman', 'admin', parola_oku(parola), komut)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('komut', choices=STATE)
    p.add_argument('--parola', type=Path, required=True, help='Sahibine özel parola dosyasının yolu')
    try:
        uygula(**vars(p.parse_args()))
    except Exception:
        # HTTP hata metni ve sunucu yanıtı günlüğe taşınmaz.
        p.exit(1, 'G6 güç komutu uygulanamadı. Dosya izinlerini ve WS-Man durumunu inceleyin.\n')
