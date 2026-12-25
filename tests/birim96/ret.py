"""Aynı olumlu ikizden yalnız bir düzenleme ile bozuk ana program üret."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from ortak import BUILD, CC, KOK, hazirla, kos, okuma
from uret import Program, SAYI, uret

BEK = dict(tip="T001", arite="T010", gizli="T045", cift="L002", desen="M001", sinir="T030")


def tani(d, *ek):
    r = kos(d, CC, "--check", *ek, "ana.kem", denetle=False)
    kodlar = re.findall(r"^hata\[([A-Z]+[0-9]+[a-z]?)\]:", r.stderr.decode("utf-8"), re.M)
    if r.returncode == 0 and not kodlar and r.stdout.startswith(b"OK:"):
        return "KABUL"
    if r.returncode != 1 or not kodlar:
        raise ValueError(f"Tanısız hata: {r.returncode}, {r.stdout!r} {r.stderr!r}")
    return ",".join(kodlar)


def kucuk():
    dizin = KOK / "test/birim_korpus/c96_001"
    kaynak = {f.stem: f.read_text(encoding="utf-8") for f in dizin.glob("*.kem")}
    with TemporaryDirectory(dir=BUILD) as td:
        d = Path(td)
        ay = hazirla(d, Program((), kaynak, 0, "", "", ""))
        iz = kos(d, CC, "--bagimliliklar", "--arayuz-dizini", ay, "ana.kem")
        if iz.stdout.strip().split(b"\t")[::2] != [b"m", b"arayuz"]:
            raise ValueError("C96-001 arayüzden okunmadı")
        return tani(d), tani(d, "--arayuz-dizini", ay)


def dene(no):
    p = uret(no)
    with TemporaryDirectory(dir=BUILD, prefix="ret96.") as td:
        d = Path(td)
        ay = hazirla(d, p)
        okuma(d, ay, p)
        ek = ["--arayuz-dizini", ay]
        if tani(d) != "KABUL" or tani(d, *ek) != "KABUL":
            raise ValueError(f"{no}: olumlu ikiz reddedildi")
        p.yaz(d, bozuk=True)
        okuma(d, ay, p)
        return p.ihlal, tani(d), tani(d, *ek)


def olc(adet, isci):
    tablo, ilk = Counter(), {}
    hatalar = sessiz = kod_farki = 0
    with ThreadPoolExecutor(isci) as havuz:
        for no, kayit in enumerate(havuz.map(dene, range(adet))):
            ihlal, kaynak, arayuz = kayit
            ilk.setdefault(kayit, no)
            tablo[kayit] += 1
            if kaynak != "KABUL" and arayuz == "KABUL":
                sessiz += 1
            elif "KABUL" not in (kaynak, arayuz) and kaynak != arayuz:
                kod_farki += 1
            if kaynak != BEK[ihlal] or arayuz != kaynak:
                hatalar += 1
    if {k[0] for k in tablo} != set(BEK) or sum(tablo.values()) != adet:
        raise ValueError("Eksik ret tablosu")
    print("ihlal\tkaynak\tarayüz\tadet\tilk no")
    for kayit, sayi in sorted(tablo.items()):
        print(*kayit, sayi, ilk[kayit], sep="\t")
    kaynak, arayuz = kucuk()
    print(f"C96-001 küçük örnek: {kaynak} → {arayuz}")
    print(f"{adet} ikiz, {hatalar} sapma, {sessiz} sessiz kabul, {kod_farki} ret kodu farkı")
    if hatalar or (kaynak, arayuz) != ("T030", "T030"):
        raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--genis", action="store_true")
    ap.add_argument("--is", type=int, dest="isci", choices=range(1, 5), default=2)
    a = ap.parse_args()
    olc(SAYI if a.genis else 25, a.isci)
