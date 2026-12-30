"""KEMGU kodunu çağırmadan aynı problemleri çöz."""
import csv
import io
import json
import re


def ara(s):
    desen, veri = s.split("\n", 1)
    if not desen:
        raise ValueError
    return "\n".join(f"{i}:{t}" for i, t in enumerate(veri.split("\n"), 1) if desen in t)


def bicim(s):
    return json.dumps(json.loads(s), ensure_ascii=False, indent=2)


def tablo(s):
    baslik, *veri = csv.reader(io.StringIO(s, newline=""), strict=True)
    if any(len(t) != len(baslik) or not re.fullmatch("-?[0-9]+", t[-1]) for t in veri):
        raise ValueError
    d = [int(t[-1]) for t in veri]
    if max(map(abs, d)) > 10**9:
        raise ValueError
    return f"{len(d)},{sum(d)},{min(d)},{max(d)}"


ARACLAR = {"ara": ara, "json": bicim, "csv": tablo}
