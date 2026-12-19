"""Yerel SOL FIFO okuyucusuna tek satır gönder, günlükte yeni tam satırı bekle."""
import argparse
import errno
import os
from pathlib import Path
import stat
import time


def komut_yolla(fifo, gunluk, komut, beklenen, sure=30):
    if not 0 < sure <= 3600:
        raise ValueError('Süre 0 ile 3600 saniye arasında olmalı')
    for s in (komut, beklenen):
        if not s or any(c in s for c in '\r\n\0'):
            raise ValueError('Komut ve beklenen satır tek satır olmalı')
    veri = komut.encode('utf-8') + b'\r'
    hedef = beklenen.encode('utf-8')
    son = time.monotonic() + sure

    def bekle(neden):
        kalan = son - time.monotonic()
        if kalan <= 0:
            raise TimeoutError(neden)
        time.sleep(min(.02, kalan))

    if not stat.S_ISFIFO(os.lstat(fifo).st_mode):
        raise ValueError('Komut yolu FIFO olmalı')
    if not stat.S_ISREG(os.stat(gunluk).st_mode):
        raise ValueError('Günlük normal dosya olmalı')
    with open(gunluk, 'rb') as kayit:
        while True:
            try:
                fd = os.open(fifo, os.O_WRONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
                break
            except OSError as hata:
                if hata.errno != errno.ENXIO:
                    raise
                bekle('FIFO okuyucusu açılmadı')
        try:
            if not stat.S_ISFIFO(os.fstat(fd).st_mode) or len(veri) > os.fpathconf(fd, 'PC_PIPE_BUF'):
                raise ValueError('FIFO veya atomik komut boyu geçersiz')
            while True:
                # Eski bir başarılı oturum yeni işleme kanıt sayılmaz.
                kayit.seek(0, os.SEEK_END)
                try:
                    if os.write(fd, veri) != len(veri):
                        raise OSError('Eksik FIFO yazımı')
                    break
                except BlockingIOError:
                    bekle('FIFO dolu')
        finally:
            os.close(fd)

        parca = bytearray()
        while time.monotonic() < son:
            b = kayit.readline(65536)
            if not b:
                bekle('Günlükte beklenen satır yok')
                continue
            if len(parca) <= len(hedef) + 1:
                parca.extend(b)
            if b.endswith(b'\n'):
                if parca in (hedef + b'\n', hedef + b'\r\n'):
                    return beklenen
                parca.clear()
        raise TimeoutError('Günlükte beklenen satır yok')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('fifo', type=Path)
    p.add_argument('gunluk', type=Path)
    p.add_argument('komut')
    p.add_argument('beklenen')
    p.add_argument('--sure', type=float, default=30)
    a = p.parse_args()
    try:
        print(komut_yolla(a.fifo, a.gunluk, a.komut, a.beklenen, a.sure))
    except (ValueError, OSError) as hata:
        p.exit(1, f'SOL komutu tamamlanamadı. {hata}\n')


if __name__ == '__main__':
    main()
