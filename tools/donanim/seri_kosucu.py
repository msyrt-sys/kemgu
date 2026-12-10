#!/usr/bin/env python3
"""KEMGU seri kabuğunu ham tty üzerinden sür ve zaman damgalı kayıt tut."""

import argparse
import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import select
import sys
import termios
import time

HAZIR = b'KABUK_HAZIR\n'
YENI_ACILIS = b'KEMGU EFI AYAR'
KAYIT_SINIRI = 8 * 1024 * 1024


class SeriKosucu:
    def __init__(self, hedef, gunluk, hiz=115200):
        if hedef.startswith('pty:'):
            hedef = hedef[4:]
            if not hedef.startswith('/dev/pts/') or not hedef[9:].isdigit():
                raise ValueError('PTY yolu /dev/pts/N biçiminde olmalı')
        hiz_bitleri = getattr(termios, f'B{hiz}', None)
        if hiz_bitleri is None or hiz <= 0:
            raise ValueError(f'Desteklenmeyen seri hız: {hiz}')
        self.fd = os.open(hedef, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK | os.O_CLOEXEC)
        self.gunluk = gunluk
        self.bekleyen = bytearray()
        try:
            self.eski = termios.tcgetattr(self.fd)
            ham = self.eski.copy()
            ham[0] = ham[1] = ham[3] = 0
            ham[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
            ham[4] = ham[5] = hiz_bitleri
            ham[6] = self.eski[6].copy()
            ham[6][termios.VMIN] = 1
            ham[6][termios.VTIME] = 0
            termios.tcsetattr(self.fd, termios.TCSANOW, ham)
        except BaseException:
            os.close(self.fd)
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        try:
            termios.tcsetattr(self.fd, termios.TCSANOW, self.eski)
        finally:
            os.close(self.fd)

    def kaydet(self, yon, veri):
        kayit = {
            'zaman': datetime.now(timezone.utc).isoformat(timespec='milliseconds'),
            'yon': yon,
            'baytlar': base64.b64encode(veri).decode('ascii'),
        }
        self.gunluk.write(json.dumps(kayit) + '\n')
        self.gunluk.flush()

    def bekle(self, isaret=HAZIR, sure=60):
        if not isaret:
            raise ValueError('Boş seri işaret')
        son = time.monotonic() + sure
        ilk = 0
        while True:
            konum = self.bekleyen.find(isaret, ilk)
            if konum >= 0:
                sinir = konum + len(isaret)
                veri = bytes(self.bekleyen[:sinir])
                del self.bekleyen[:sinir]
                return veri
            kalan = son - time.monotonic()
            if kalan <= 0 or not select.select([self.fd], [], [], kalan)[0]:
                raise TimeoutError(f'{sure:g} sn içinde {isaret!r} gelmedi, son çıktı {self.bekleyen[-160:]!r}')
            ilk = max(0, len(self.bekleyen) - len(isaret) + 1)
            try:
                veri = os.read(self.fd, 8192)
            except BlockingIOError:
                continue
            if not veri:
                raise EOFError('Seri bağlantı kapandı')
            self.kaydet('al', veri)
            self.bekleyen.extend(veri)
            if len(self.bekleyen) > KAYIT_SINIRI:
                raise ValueError('Seri işaret 8 MiB içinde gelmedi')

    def gonder(self, veri, sure=5):
        son = time.monotonic() + sure
        kalan = memoryview(veri)
        while kalan:
            zaman = son - time.monotonic()
            if zaman <= 0 or not select.select([], [self.fd], [], zaman)[1]:
                raise TimeoutError('Seri yazma zaman aşımı')
            try:
                n = os.write(self.fd, kalan)
            except BlockingIOError:
                continue
            if n == 0:
                raise EOFError('Seri bağlantı kapandı')
            self.kaydet('yaz', kalan[:n])
            kalan = kalan[n:]

    def komut(self, metin, isaret=HAZIR, sure=60):
        if '\r' in metin or '\n' in metin:
            raise ValueError('Her çağrıda tek kabuk satırı gönderilmeli')
        self.gonder(metin.encode() + b'\r')
        if metin.strip() in ('yeniden', 'yenidenbaslat'):
            bas = self.bekle(YENI_ACILIS, sure)
            return bas + self.bekle(isaret, sure)
        return self.bekle(isaret, sure)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hedef', required=True, help='TTY yolu veya pty:/dev/pts/N')
    p.add_argument('--gunluk', required=True, type=Path, help='UTC zamanlı JSONL dosyası')
    p.add_argument('--hiz', type=int, default=115200, help='Seri hız, varsayılan 115200')
    p.add_argument('--sure', type=float, default=60, help='İşaret başına zaman aşımı, saniye')
    p.add_argument('--isaret', default=HAZIR.decode(), help='Açılış ve komut sonu işareti')
    p.add_argument('--komut', action='append', default=[], help='Açılıştan sonra gönderilecek bir kabuk satırı')
    arg = p.parse_args()
    try:
        with arg.gunluk.open('a', encoding='utf-8') as gunluk, SeriKosucu(arg.hedef, gunluk, arg.hiz) as seri:
            isaret = arg.isaret.encode()
            sys.stdout.buffer.write(seri.bekle(isaret, arg.sure))
            sys.stdout.buffer.flush()
            for satir in arg.komut:
                sys.stdout.buffer.write(seri.komut(satir, isaret, arg.sure))
                sys.stdout.buffer.flush()
    except (ValueError, OSError, EOFError) as hata:
        p.exit(1, f'Seri koşucu: {hata}\n')


if __name__ == '__main__':
    main()
