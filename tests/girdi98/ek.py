"""Ek havuz. Aynı düzenlemeleri yeniden üretmeden A raporundan oku."""
import argparse
import json
import random
import subprocess
from collections import Counter
from pathlib import Path

from ortak import KEM, kaydet

# İlk tanı, silinmiş öğeyi veya onun dilbilgisel görevini adlandırmalı.
# Örneğin tek başına "ifade bekleniyor" eksik kapanışın nedenini söylemez.
NEDEN = {
    "SAG_PAREN": {"P016", "P110", "P122", "P210", "P131"},
    "SAG_KOSELI": {"P121", "P150"},
    "SAG_SUSLU": {"P044", "P062", "P071", "P132"},
    "SOL_PAREN": {"P015"},
    "SOL_SUSLU": {"P070"},
    "NOKTALI_VIRGUL": {"P020", "P082", "P090", "P101"},
    "KALIN_OK": {"P220"},
    "METIN": {"P010", "T010"},
    "TAMSAYI": {"P010", "T010"},
    "TANIMLAYICI": {"P010", "P011", "P014", "P080", "P120", "P261"},
}


def puanla(d, r):
    kod, sat, sut, _ = r["ilk"]
    tur = r["tur"]
    b = (d / f"{r['no']}.kem").read_bytes()
    yine = r["islem"] == "yinele"
    i = r["son"]+1 if yine else r["konum"]
    # Silinen belirtecin yerini veya hemen sonraki ilk boşluk dışı baytı kabul et.
    j = r["konum"] if yine else i + len(b[i:]) - len(b[i:].lstrip())
    yer = any((b.count(b"\n", 0, x)+1, x-b.rfind(b"\n", 0, x)) == (sat, sut) for x in (i, j))
    neden = not yine and kod in NEDEN.get(tur, set())
    satir = b.count(b"\n", 0, i)+1
    sutun = i-b.rfind(b"\n", 0, i)
    return dict(no=r["no"], ad=r["ad"], satir=satir, sutun=sutun, ilk=r["ilk"],
                yer=yer, neden=neden, fark=abs(sat-satir), adet=r["adet"], islem=r["islem"], oge=r["oge"])


def nitelik(d, tum):
    tek = [r for r in tum if r["islem"] not in ("takas", "kes") and r["rc"] and not r.get("ek")]
    veri = [puanla(d, r) for r in random.Random(98).sample(tek, 200)]
    veri.sort(key=lambda r: (r["yer"] + r["neden"], -r["adet"], -r["fark"], r["no"]))
    print("Nitelik", Counter((x["yer"], x["neden"]) for x in veri))
    for x in veri:
        kaydet(d / "nitelik.jsonl", x)


def farklar(d, tum):
    say = Counter()
    for r in tum:
        p = subprocess.run([KEM, "--llvm", d / f"{r['no']}.kem"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        if p.returncode not in (0, 1) or (not p.returncode and b"target triple" not in p.stdout):
            raise ValueError((r["no"], p.returncode, p.stderr[:300]))
        say[r["rc"], p.returncode] += 1
        if r["rc"] != p.returncode:
            kaydet(d / "fark.jsonl", dict(no=r["no"], ad=r["ad"], check=r["rc"],
                                        llvm=p.returncode, ileti=p.stderr[:300].decode(errors="replace")))
    print("check/llvm", say)
    if any(a != b for a, b in say):
        raise ValueError("Ret farkı")


def ek(d):
    if d.resolve().parent != Path("build").resolve() or not d.name.startswith("girdi98-a-"):
        raise ValueError("A ölçüm dizini build altında olmalı")
    tum = [json.loads(s) for s in (d / "duzenleme.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(tum) != 2100:
        raise ValueError("A raporu eksik")
    for ad in ("nitelik.jsonl", "fark.jsonl"):
        (d / ad).unlink(missing_ok=True)
    nitelik(d, tum)
    farklar(d, tum)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    ek(p.parse_args().dizin)
