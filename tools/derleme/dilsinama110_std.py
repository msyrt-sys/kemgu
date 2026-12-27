"""Bağımsız eşler. Kök dizinden python3 -B tools/derleme/dilsinama110_std.py."""

import calendar
import json
import math
import random
import re
import statistics
import sys
import tempfile
from bisect import bisect_left
from datetime import date
from pathlib import Path

from dilsinama110_ortak import derle, karsilastir, kos, oku

KOK = Path("test/stdlib/dalga110")
MODULLER = [
    "metin",
    "json",
    "regex",
    "sirali",
    "eslem",
    "matris",
    "istatistik",
    "zaman",
]
UC = [-(2**31), 2**31 - 1]


def seri(d):
    return [len(d), *d]


def es(mod, x):
    if mod == "metin":
        ek = []
        for alt in ["aa", "aba", "aaba", "🙂", "ış", ""]:
            d, p = x.encode(), alt.encode()
            ilk, son = d.find(p), d.rfind(p)
            yerler = [m.start() for m in re.finditer(p, d)] if alt else []
            parcalar = (x.split(alt) if alt else [x]) if x else []
            ek.extend(
                [
                    ilk if ilk >= 0 else "-",
                    son if son >= 0 else "-",
                    x.count(alt) if alt else 0,
                    *seri(yerler),
                    *seri(parcalar),
                ]
            )
        i = x.encode().find(b"a")
        return [
            len(x.encode()),
            len(x),
            x[::-1],
            x.replace("a", "-"),
            x.translate(str.maketrans("Iİ", "ıi")).lower(),
            x.translate(str.maketrans("ıi", "Iİ")).upper(),
            i if i >= 0 else "-",
            *seri(list(map(ord, x))),
            "<" + x + ">",
            x.strip(),
            x.count("a"),
            *seri([m.start() for m in re.finditer(b"a", x.encode())]),
            *ek,
        ]
    if mod == "json":
        try:
            d = json.loads(x)
        except ValueError:
            return ["ret", 10]
        return [int(d * 2) if isinstance(d, float) else paketle(d), 10]
    if mod == "regex":
        p, s = x.split(":", 1)
        r = re.compile(p)
        m = r.search(s)
        if not m:
            return [r.groups, -1]
        return [r.groups, len(s[: m.start()].encode()), len(m[0].encode())]
    if mod == "sirali":
        d = sorted(x)
        return [
            *seri(d),
            bisect_left(d, 0),
            *seri(sorted(x + [0])),
            *seri(sorted(x + [-3, 4])),
            1,
        ]
    if mod == "eslem":
        soz, yeni = {}, []
        for i, k in enumerate(x):
            yeni.append(int(k not in soz))
            soz[k] = i
        once = [*seri(soz), *seri(soz.values()), soz.pop(0, "-")]
        return [*yeni, *once, *seri(soz), *seri(soz.values())]
    if mod == "matris":
        n = math.isqrt(len(x))
        a = [x[i * n : (i + 1) * n] for i in range(n)]
        t = [v for satir in zip(*a) for v in satir]
        carp = [sum(u * v for u, v in zip(i, j)) for i in a for j in a]
        return [*seri(t), *seri(carp), sum(a[i][i] for i in range(n))]
    if mod == "istatistik":
        if not x:
            return ["-"] * 6 + [0]
        ort = int(statistics.mean(x))
        v = sum((a - ort) ** 2 for a in x) // len(x)
        sonuc = [
            int(statistics.median(x)),
            statistics.mode(x),
            ort,
            max(x) - min(x),
            v,
            math.isqrt(v),
        ]
        return [a if a < 2**31 else "-" for a in sonuc] + seri(x)
    y, a, g = x
    t = date(y, a, g)
    return [
        1,
        calendar.monthrange(y, a)[1],
        365 + calendar.isleap(y),
        int(calendar.isleap(y)),
        (t - date(1970, 1, 1)).days,
        (t - date(2000, 1, 1)).days,
        t.weekday(),
        t.timetuple().tm_yday,
    ]


def paketle(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def girdiler(mod, n):
    r = random.Random(110)
    if mod in ("metin", "json", "regex"):
        yield from {
            "metin": ["", "a", "İı🙂", "aaaaa", "ababa", "aaaaba", "ışış🙂"],
            "json": ["", "[]", "{}", "null", "1.5", "[1,]", *map(str, UC)],
            "regex": ["(a):", "(a):a", "a:çça"],
        }[mod]
    elif mod == "zaman":
        yield from [[1, 1, 1], [2000, 2, 29], [1900, 3, 1], [9999, 12, 31]]
    elif mod == "matris":
        yield from [[], [0], [-1]]
    else:
        yield from [[], [0], UC, UC[::-1], [2, 1, 1, 2], [2, 1, 2, 1]]
    for _ in range(n):
        s = "".join(r.choices("ab c10ışğÜÇİI🙂", k=r.randrange(40)))
        if mod == "metin":
            yield s
        elif mod == "json":
            yield paketle(
                {
                    "ad": s + r.choice(['"', "\\", "\n", ""]),
                    "d": [r.randint(*UC), None, bool(r.getrandbits(1)), {"x": s[:3]}],
                }
            )
        elif mod == "regex":
            yield (
                r.choice(["(a+)", "b+c?", "[0-9]+", "^a", "a.*b", "(ç|ğ)", "🙂", "a$"])
                + ":"
                + s
            )
        elif mod == "zaman":
            t = date.fromordinal(r.randint(1, date.max.toordinal()))
            yield [t.year, t.month, t.day]
        else:
            boy = r.randrange(1, 7) ** 2 if mod == "matris" else r.randrange(36)
            yield r.choices(range(-9, 10), k=boy)


def dene(klasor, mod, n):
    kaynak = (
        oku(f"stdlib/{mod}.kem") + oku(KOK / (mod + ".kem")) + oku(KOK / "ortak.kem")
    )
    exe = derle(klasor, kaynak, mod)
    d = list(girdiler(mod, n))
    for i in range(0, len(d), 100):
        grup = d[i : i + 100]
        girdi = [x if isinstance(x, str) else ",".join(map(str, x)) for x in grup]
        sonuc = kos([exe, *girdi], program=True)
        beklenen = "".join(f"{v}\n" for x in grup for v in es(mod, x)).encode()
        karsilastir(f"{mod} {i}", sonuc, beklenen)
    print(f"{mod}: {n} rastgele + {len(d) - n} sınır OK", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        for mod in MODULLER:
            dene(Path(d), mod, 12 if "--kisa" in sys.argv else 2000)
