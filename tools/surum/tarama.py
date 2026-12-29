"""Arşive giren adlar, metinler, nesneler ve disklerde yerel izleri ara."""
import os
from pathlib import Path
import pwd
import re

EPOSTA = re.compile(rb"(?<=[\w+%.-])@[a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z]{2,}")
ADRES = re.compile(rb"(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|169\.254)\.\d{1,3}\.\d{1,3}")
EV = re.compile(rb"/(?:home|Users)/[^/\s\0]+|[A-Za-z]:[\\/]Users[\\/]", re.I)
GENIS = re.compile(rb"(?:[ -~]\x00){4,}")


def dizgiler(ad, veri):
    yield ad.encode()
    # Boş disk alanını atla. NUL sonlu iki ayrı sembolü birleştirme.
    for i in range(0, len(veri), 1024**2):
        parca = veri[i:i+1024**2+1024]
        if parca.count(0) == len(parca):
            continue
        yield parca
        if b"\0" in parca:
            # EFI içindeki UTF-16LE dizgiler.
            yield b"\n".join(m[0][::2] for m in GENIS.finditer(parca))


def tara(ad, veri):
    kisi = pwd.getpwuid(os.getuid())
    adlar = {kisi.pw_name, os.getenv("USER"), os.getenv("LOGNAME")}
    evler = {str(Path.home()), kisi.pw_dir}
    for d in dizgiler(ad, veri):
        for ev in evler:
            if ev and ev != "/" and ev.encode() in d:
                raise ValueError(f"Ev dizini: {ad}")
        for isim in adlar:
            if isim and isim.encode() in d and re.search(
                    rb"(?<![\w-])" + re.escape(isim.encode()) + rb"(?![\w-])", d):
                raise ValueError(f"Kullanıcı adı: {ad}")
        if EV.search(d):
            raise ValueError(f"Ev dizini: {ad}")
        if b"@" in d and EPOSTA.search(d):
            raise ValueError(f"E-posta: {ad}")
        for m in ADRES.finditer(d):
            if all(int(p) <= 255 for p in m.group().split(b".")):
                raise ValueError(f"Yerel ağ adresi: {ad}")
