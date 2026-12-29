"""Dış kayıtlar için ekleme ve okuma sırasında ortak denetimler."""
import csv
from datetime import date
import re
import subprocess

from dis_kayit import git

DIS = "id tarih commit kanal kaynak sonuc kosu sha256"
FIZIKSEL = "id tarih commit sonuc kaynak olcum"
KOSU = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}"
KARMA = r"[0-9a-f]{64}"
KILAVUZ = "PXE=KABUK_HAZIR USB=KABUK_HAZIR"


def tablo(yol, baslik):
    with yol.open(encoding="utf-8", newline="") as f:
        veri = csv.DictReader(f, delimiter="\t", strict=True)
        if veri.fieldnames != baslik.split():
            raise ValueError(f"{yol} sütunları yanlış")
        for s in veri:
            if None in s or not all(x and x.strip() == x for x in s.values()):
                raise ValueError(f"{yol}:{veri.line_num} eksik veya bozuk alan")
            yield s


def commit(kisa):
    if not re.fullmatch(r"[0-9a-f]{7,40}", kisa):
        raise ValueError("commit eksik veya bozuk")
    try:
        tam = git("rev-parse", "--verify", kisa + "^{commit}")
    except subprocess.CalledProcessError:
        raise ValueError(f"commit depoda yok veya belirsiz {kisa}") from None
    if not tam.startswith(kisa):
        raise ValueError(f"commit nesnesi bekleniyor {kisa}")
    return tam


def denetle(dis, fiziksel):
    """CI koşu/iş çifti tekildir. Kılavuz iki açılışı tek ölçümde taşır."""
    gorulen = set()
    ci = {}
    for s in [*dis, *(s for s in fiziksel if s["id"] == "H8.3")]:
        if s["id"] == "H8.3":
            m = re.fullmatch(rf"({KOSU})@({KARMA}):[1-9][0-9]*", s["kaynak"])
            if not m or (s["sonuc"] == "geçti" and s["olcum"] != KILAVUZ):
                raise ValueError("H8.3 koşu kimliği, günlük karması veya iki açılış eksik")
            kosu, karma = m.groups()
        else:
            kosu, karma = s["kosu"], s["sha256"]
            if s["id"] == "H1.14":
                if kosu != s["kaynak"].replace("/", "-"):
                    raise ValueError("CI koşu ve iş kimliği uyuşmuyor")
                ortak = (s["kaynak"].partition("/")[0], s["tarih"], karma)
                if ci.setdefault(s["commit"], ortak) != ortak:
                    raise ValueError("CI işleri aynı koşu ve dosyadan gelmeli")
        if not re.fullmatch(KOSU, kosu) or kosu in gorulen:
            raise ValueError(f"Geçersiz veya yinelenen koşu kimliği {kosu}")
        gorulen.add(kosu)
        if not re.fullmatch(KARMA, karma):
            raise ValueError("Günlük karması eksik veya bozuk")
        gun = date.fromisoformat(s["tarih"])
        if gun.isoformat() != s["tarih"] or gun > date.today():
            raise ValueError("Geçersiz veya gelecekteki tarih")
        if s["sonuc"] not in ("geçti", "kaldı"):
            raise ValueError("Sonuç eksik veya bozuk")
        if commit(s["commit"]) != s["commit"]:
            raise ValueError("Tam commit gerekli")
