#!/usr/bin/env python3
"""KEMGU şifreli bölüm imajı üret veya imajın parolasını değiştir."""

import argparse
from contextlib import contextmanager
from getpass import getpass
from hashlib import pbkdf2_hmac
from hmac import compare_digest, digest
import os
from pathlib import Path
import stat
import struct
from tempfile import TemporaryDirectory

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.keywrap import InvalidUnwrap, aes_key_unwrap, aes_key_wrap


SEKTOR = 512
GPT_TURU = 'b3b36ab1-68c3-4f7b-9511-d63a46b7df17'
KAPAK = struct.Struct('<8sI16s40s')
IMZA = b'KEMXTS1!'


def parola_gecerli(parola):
    if not 1 <= len(parola) <= 256:
        raise ValueError('Parola 1–256 UTF-8 baytı olmalı')


def tur_gecerli(tur):
    if not 100_000 <= tur <= 1_000_000:
        raise ValueError('PBKDF2 turu 100000–1000000 arasında olmalı')


def ac(kaynak):
    return os.fdopen(os.open(kaynak, os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0)), 'rb')


def imaj_bilgisi(girdi, en_az):
    bilgi = os.fstat(girdi.fileno())
    if not stat.S_ISREG(bilgi.st_mode) or bilgi.st_size < en_az or bilgi.st_size % SEKTOR:
        raise ValueError('Kaynak, 512 baytın katı boyda normal bir imaj dosyası olmalı')
    return bilgi


def anahtarlar(parola, tuz, tur):
    kok = pbkdf2_hmac('sha256', parola, tuz, tur)
    return kok, digest(kok, b'KEMGU AES-KW v1', 'sha256')[:16]


def baslik_yap(parola, anahtar, tur):
    tuz = os.urandom(16)
    kok, kek = anahtarlar(parola, tuz, tur)
    baslik = KAPAK.pack(IMZA, tur, tuz, aes_key_wrap(kek, anahtar))
    return (baslik + digest(kok, baslik, 'sha256')).ljust(SEKTOR, b'\0')


@contextmanager
def yeni_imaj(hedef):
    if hedef.exists():
        raise FileExistsError(hedef)
    with TemporaryDirectory(dir=hedef.parent) as dizin:
        gecici = Path(dizin) / 'bolum.img'
        with os.fdopen(os.open(gecici, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as cikti:
            yield cikti
            cikti.flush()
            os.fsync(cikti.fileno())
        os.link(gecici, hedef)


def uret(kaynak: Path, hedef: Path, parola: bytes, tur: int = 600_000):
    parola_gecerli(parola)
    tur_gecerli(tur)
    with ac(kaynak) as girdi, yeni_imaj(hedef) as cikti:
        bilgi = imaj_bilgisi(girdi, SEKTOR)
        anahtar = os.urandom(32)
        while anahtar[:16] == anahtar[16:]:
            anahtar = os.urandom(32)
        for lba in range(bilgi.st_size // SEKTOR):
            blok = girdi.read(SEKTOR)
            if len(blok) != SEKTOR:
                raise OSError('Kaynak imaj okuma sırasında kısaldı')
            sifre = Cipher(algorithms.AES(anahtar), modes.XTS(lba.to_bytes(16, 'little'))).encryptor()
            cikti.write(sifre.update(blok) + sifre.finalize())
        if girdi.read(1):
            raise OSError('Kaynak imaj okuma sırasında büyüdü')
        cikti.write(baslik_yap(parola, anahtar, tur))
    return bilgi.st_size // SEKTOR + 1


def parola_degistir(kaynak: Path, hedef: Path, eski: bytes, yeni: bytes, tur: int = 600_000):
    parola_gecerli(eski)
    parola_gecerli(yeni)
    tur_gecerli(tur)
    if compare_digest(eski, yeni):
        raise ValueError('Yeni parola eski paroladan farklı olmalı')
    with ac(kaynak) as girdi:
        bilgi = imaj_bilgisi(girdi, 2 * SEKTOR)
        veri_boyu = bilgi.st_size - SEKTOR
        girdi.seek(veri_boyu)
        baslik = girdi.read(SEKTOR)
        if len(baslik) != SEKTOR:
            raise OSError('Şifreli başlık eksik')
        imza, eski_tur, tuz, sarili = KAPAK.unpack_from(baslik)
        if imza != IMZA or not 100_000 <= eski_tur <= 1_000_000:
            raise ValueError('Şifreli başlık geçersiz')
        kok, kek = anahtarlar(eski, tuz, eski_tur)
        beklenen = digest(kok, baslik[:KAPAK.size], 'sha256')
        if not compare_digest(beklenen, baslik[KAPAK.size:KAPAK.size + len(beklenen)]):
            raise ValueError('Eski parola veya şifreli başlık geçersiz')
        try:
            anahtar = aes_key_unwrap(kek, sarili)
        except InvalidUnwrap:
            raise ValueError('Sarılı veri anahtarı geçersiz') from None

        with yeni_imaj(hedef) as cikti:
            girdi.seek(0)
            kalan = veri_boyu
            while kalan:
                b = girdi.read(min(kalan, 1024 * 1024))
                if not b:
                    raise OSError('Kaynak imaj okuma sırasında kısaldı')
                cikti.write(b)
                kalan -= len(b)
            son_baslik = girdi.read(SEKTOR)
            son = os.fstat(girdi.fileno())
            if (son_baslik != baslik or son.st_size != bilgi.st_size
                    or son.st_mtime_ns != bilgi.st_mtime_ns or son.st_ctime_ns != bilgi.st_ctime_ns):
                raise OSError('Kaynak imaj kopyalama sırasında değişti')
            cikti.write(baslik_yap(yeni, anahtar, tur))
    return bilgi.st_size // SEKTOR


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kaynak', type=Path, help='dosya sistemi veya şifreli bölüm imajı')
    p.add_argument('hedef', type=Path, help='oluşturulacak bölüm imajı')
    p.add_argument('--tur', type=int, default=600_000, help='PBKDF2 tur sayısı')
    p.add_argument('--parola-degistir', action='store_true', help='kaynak şifreli imajı yeni parolayla bir kopyaya yaz')
    a = p.parse_args()
    eski = getpass('Eski parola: ') if a.parola_degistir else None
    parola = getpass('Yeni parola: ' if a.parola_degistir else 'Parola: ')
    if parola != getpass('Parola tekrar: '):
        p.error('Parola tekrarı uyuşmadı')
    try:
        if a.parola_degistir:
            n = parola_degistir(a.kaynak, a.hedef, eski.encode(), parola.encode(), a.tur)
        else:
            n = uret(a.kaynak, a.hedef, parola.encode(), a.tur)
    except (OSError, ValueError) as e:
        p.error(str(e))
    print(f'{a.hedef}  {n} sektör  GPT türü {GPT_TURU}')


if __name__ == '__main__':
    main()
