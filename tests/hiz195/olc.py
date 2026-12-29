"""ARM64. Her sütunda yedi ayrı süreç, dönüşümlü sıra ve ortanca ns/çağrı."""
import os
from pathlib import Path
import statistics
import subprocess as sp
import sys
import tempfile

from ortak import KOK, bagla, derle, kod, sinirla

IS = ["json", "bayt", "regex", "utf8", "suz", "us", "say", "kisa", "kopya", "hazir"]


def olc(exe, i, kem, n):
    p = sp.run([exe, str(i), str(kem), str(n)], check=True, capture_output=True, timeout=15)
    return int(p.stderr)


def main(d):
    cpu = max(os.sched_getaffinity(0), key=lambda i: int(
        Path(f"/sys/devices/system/cpu/cpu{i}/cpu_capacity").read_text(encoding="ascii")))
    os.sched_setaffinity(0, {cpu})
    print(os.uname().machine, "CPU", cpu, os.getloadavg(), flush=True)
    eski, yeni = [bagla(derle(d, ad, kod(ad == "eski")), KOK / "olc.c",
                        KOK.parent / "hiz185/saat.c") for ad in ("eski", "yeni")]
    for i, ad in enumerate(IS):
        if sys.argv[1:] and ad not in sys.argv[1:]:
            continue
        # Özel en kısa biçimde C'nin %g kuralı geçerli değil.
        aday = ([(eski, 0)] if ad not in ("kisa", "kopya") else []) + [(eski, 1), (yeni, 1)]
        sure = [[] for _ in aday]
        tur = []
        for exe, kem in aday:
            n = 1 if ad == "suz" else 256
            t = olc(exe, i, kem, n)
            tur.append(n * max(1, min(4096, int(60000000 / max(t, 1)))))
        for j in range(7):
            for k in range(len(aday)):
                h = (j+k) % len(aday)
                exe, kem = aday[h]
                sure[h].append(round(olc(exe, i, kem, tur[h])/tur[h], 1))
        print(ad, [statistics.median(s) for s in sure], tur, sure, flush=True)


if __name__ == "__main__":
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="olc195-") as td:
        main(Path(td))
