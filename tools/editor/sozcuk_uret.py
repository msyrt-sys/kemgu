"""KEMGU sözcüklerini derleyicinin tablosundan ve gerçek --token çıktısından üret."""
import json
import os
from pathlib import Path
import re
import string
import subprocess
import sys

DIZIN = Path(__file__).resolve().parent
KOK = DIZIN.parents[1]
sys.path.insert(0, str(KOK / "tools/belge"))
from dil_uret import anahtarlar  # noqa: E402
SOZLUK = DIZIN / "kemgu_sozcukler.json"
TIP_KURAN = {"BOS", "GOREV", "ISLEV", "KANAL", "SABITSURE", "SECIMLIK", "SONUC", "TEKKEZ", "VEKTOR", "YETKI"}


def olc(parcalar):
    veri = "\n".join(parcalar).encode()
    arac = KOK / "build" / ("kemgu.exe" if os.name == "nt" else "kemgu")
    cikti = subprocess.run([arac, "--token"], input=veri, check=True,
                           capture_output=True).stdout
    for satir in cikti.splitlines():
        tur, _, _, konum, boy = satir.split(b"\t")
        i = int(konum)
        if int(boy):
            yield veri[i:i+int(boy)].decode(), tur.decode()


def uret():
    anahtar = dict(anahtarlar())
    if dict(olc(anahtar)) != anahtar:
        raise ValueError("sözcük tablosu ile --token farklı")
    # Tip konumunda yazılan adlar: yerleşik tipler ve tip kuran anahtar sözcükler.
    tipler = sorted([*(o + n for o in ("tam", "dtam") for n in ("8", "16", "32", "64")), "kesirli32", "kesirli64",
                     "mantıksal", "karakter", "metin", "bos", "Dizi",
                     *(o + "Tutamacı" for o in ("Kilit", "Semafor", "Bariyer", "Soket", "Dosya")),   # [D-1205]
                     *(k for k, v in anahtar.items() if v in TIP_KURAN)])
    # Tek, çift ve üçlü operatörleri lexer'ın kendi en uzun eşleşmesiyle ölç.
    imler = string.punctuation.translate(str.maketrans("", "", "_'\""))
    aday = [*imler, *(a+b for a in imler for b in imler if a+b not in ("//", "/*")), "..."]
    simgeler = {k: v for k, v in olc(aday) if v != "HATALI"}
    ornek = ["0xA_B", "0b10", "0o17", "1_000", "1.2e-3", "2.", "'ş'", r"'\'", r"'\n'", "0x",
             r'"a\"b"', 'r"a"', 'r##"a"#"##', '// yorum', '/* a /* b */ c */', '@', '#']
    return {"anahtar": anahtar, "tipler": tipler,
            "simgeler": simgeler, "ornekler": dict(olc(ornek)),
            "yorum": [s for s in ornek if not list(olc([s]))]}


def json_yaz(yol, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    json_yaz(SOZLUK, uret())
