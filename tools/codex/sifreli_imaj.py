#!/usr/bin/env python3
"""Hazır bir dosya sistemi imajından KEMGU şifreli bölüm imajı üret."""

import argparse
from getpass import getpass
from hashlib import pbkdf2_hmac
from hmac import digest
import os
from pathlib import Path
import stat
import struct
from tempfile import TemporaryDirectory

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.keywrap import aes_key_wrap


SEKTOR = 512
GPT_TURU = 'b3b36ab1-68c3-4f7b-9511-d63a46b7df17'


def uret(kaynak: Path, hedef: Path, parola: bytes, tur: int = 600_000):
    if not 1 <= len(parola) <= 256:
        raise ValueError('Parola 1–256 UTF-8 baytı olmalı')
    if not 100_000 <= tur <= 1_000_000:
        raise ValueError('PBKDF2 turu 100000–1000000 arasında olmalı')

    with kaynak.open('rb') as girdi:
        bilgi = os.fstat(girdi.fileno())
        if not stat.S_ISREG(bilgi.st_mode) or bilgi.st_size < SEKTOR or bilgi.st_size % SEKTOR:
            raise ValueError('Kaynak, 512 baytın katı boyda normal bir imaj dosyası olmalı')
        if hedef.exists():
            raise FileExistsError(hedef)
        tuz = os.urandom(16)
        anahtar = os.urandom(32)
        while anahtar[:16] == anahtar[16:]:
            anahtar = os.urandom(32)
        kok = pbkdf2_hmac('sha256', parola, tuz, tur)
        kek = digest(kok, b'KEMGU AES-KW v1', 'sha256')[:16]
        baslik = struct.pack('<8sI16s40s', b'KEMXTS1!', tur, tuz, aes_key_wrap(kek, anahtar))
        baslik = (baslik + digest(kok, baslik, 'sha256')).ljust(SEKTOR, b'\0')

        with TemporaryDirectory(dir=hedef.parent) as dizin:
            gecici = Path(dizin) / 'bolum.img'
            with os.fdopen(os.open(gecici, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as cikti:
                for lba in range(bilgi.st_size // SEKTOR):
                    blok = girdi.read(SEKTOR)
                    if len(blok) != SEKTOR:
                        raise OSError('Kaynak imaj okuma sırasında kısaldı')
                    sifre = Cipher(algorithms.AES(anahtar), modes.XTS(lba.to_bytes(16, 'little'))).encryptor()
                    cikti.write(sifre.update(blok) + sifre.finalize())
                if girdi.read(1):
                    raise OSError('Kaynak imaj okuma sırasında büyüdü')
                cikti.write(baslik)
                cikti.flush()
                os.fsync(cikti.fileno())
            os.link(gecici, hedef)

    return bilgi.st_size // SEKTOR + 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kaynak', type=Path, help='FAT32 veya ext2 dosya sistemi imajı')
    p.add_argument('hedef', type=Path, help='oluşturulacak bölüm imajı')
    p.add_argument('--tur', type=int, default=600_000, help='PBKDF2 tur sayısı')
    a = p.parse_args()
    parola = getpass('Parola: ')
    if parola != getpass('Parola tekrar: '):
        p.error('Parola tekrarı uyuşmadı')
    try:
        n = uret(a.kaynak, a.hedef, parola.encode(), a.tur)
    except (OSError, ValueError) as e:
        p.error(str(e))
    print(f'{a.hedef}  {n} sektör  GPT türü {GPT_TURU}')


if __name__ == '__main__':
    main()
