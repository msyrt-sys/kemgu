"""KEMGU sistem bölümü imajı için Ed25519 anahtarı ve imzalı paket üretir."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


MIMARILER = {'x86_64': 62, 'aarch64': 183}
IMAJ_AZAMI = 16*1024*1024-4096
KANALLAR = {'kararli': 1, 'deneme': 2}


def anahtar_uret(ozel_yol, acik_yol):
    ozel = Ed25519PrivateKey.generate()
    if acik_yol.exists() or ozel_yol == acik_yol:
        raise ValueError('Açık anahtar dosyası zaten var veya yollar aynı')
    veri = ozel.private_bytes(serialization.Encoding.Raw,serialization.PrivateFormat.Raw,
                              serialization.NoEncryption())
    with os.fdopen(os.open(ozel_yol,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:
        f.write(veri)
    acik = ozel.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    with acik_yol.open('xb') as f:
        f.write(acik)


def paketle(ozel_yol, mimari, surum, imaj_yol, paket_yol, kanal=None):
    if not 1 <= surum < 2**63:
        raise ValueError('Sürüm 1 ile 2⁶³−1 arasında olmalı')
    with imaj_yol.open('rb') as f:
        imaj = f.read(IMAJ_AZAMI+1)
    if not 1 <= len(imaj) <= IMAJ_AZAMI:
        raise ValueError('Bölüm imajı boyut sınırının dışında')
    with ozel_yol.open('rb') as f:
        ozel = Ed25519PrivateKey.from_private_bytes(f.read(33))
    imza_ad, kod = (b'KEMUPD1\0', 0) if kanal is None else (b'KEMKAN1\0', KANALLAR[kanal])
    bildirim = struct.pack('<8sHHIQQ32s',imza_ad,1,MIMARILER[mimari],kod,surum,len(imaj),sha256(imaj).digest())
    imza = ozel.sign(bildirim)
    with paket_yol.open('xb') as f:
        f.write(bildirim)
        f.write(imza)
        if kanal is None:
            f.write(imaj)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    alt = p.add_subparsers(dest='islem',required=True)
    anahtar = alt.add_parser('anahtar')
    anahtar.add_argument('ozel',type=Path)
    anahtar.add_argument('acik',type=Path)
    for ad in ('imzala', 'bildirim'):
        paket = alt.add_parser(ad)
        paket.add_argument('ozel',type=Path)
        paket.add_argument('mimari',choices=MIMARILER)
        paket.add_argument('surum',type=int)
        paket.add_argument('imaj',type=Path)
        paket.add_argument('cikti',type=Path)
        if ad == 'bildirim':
            paket.add_argument('kanal',choices=KANALLAR)
    a = p.parse_args()
    try:
        if a.islem=='anahtar':
            anahtar_uret(a.ozel,a.acik)
        else:
            paketle(a.ozel,a.mimari,a.surum,a.imaj,a.cikti,getattr(a,"kanal",None))
    except (OSError,ValueError) as hata:
        p.exit(2,f'HATA {hata}\n')


if __name__ == '__main__':
    main()
