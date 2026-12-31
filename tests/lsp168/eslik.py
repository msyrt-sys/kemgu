"""İki derleyiciye aynı girdiyi ver, dönüş kodu ve iki akışı bayt bayt karşılaştır."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path("tools/lsp").resolve()))
from istemci import cerceve, genislet  # noqa: E402


def yanit(kem, kip, dosya, veri):
    komut = [kem, kip] if veri is not None else [kem, kip, dosya]
    p = subprocess.run(komut, input=veri, capture_output=True, timeout=120)
    return p.returncode, p.stdout, p.stderr


def girdiler(kip):
    if kip == "--lsp":
        for yol in sorted(Path("test/lsp_korpus").rglob("*.json")):
            oturum = json.loads(yol.read_text(encoding="utf-8"))
            yield yol, b"".join(cerceve(genislet(g, i)) for a in oturum["adimlar"]
                                for i in range(a.get("tekrar", 1)) for g in a["gonder"])
    else:
        yollar = subprocess.check_output(["git", "ls-files", "-z", "--", "*.kem"])
        for yol in yollar.decode("utf-8").split("\0"):
            if yol:
                yield yol, None


def karsilastir(once, sonra, kip):
    fark, cikis = 0, Counter()
    for yol, veri in girdiler(kip):
        x = yanit(once, kip, yol, veri)
        y = yanit(sonra, kip, yol, veri)
        cikis[x[0]] += 1
        if x != y or x[0] not in (0, 1):
            print(kip, yol, "rc", x[0], y[0], "stdout eşit", x[1] == y[1],
                  "stderr eşit", x[2] == y[2], flush=True)
            fark += 1
    print(kip, sum(cikis.values()), "girdi", dict(cikis), "fark veya beklenmeyen çıkış", fark, flush=True)
    return not cikis or fark != 0


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("once", type=Path)
    a.add_argument("sonra", type=Path)
    sec = a.parse_args()
    if sec.once.read_bytes() == sec.sonra.read_bytes():
        raise SystemExit("Aynı ikili iki kez verildi")
    raise SystemExit(int(any([karsilastir(sec.once, sec.sonra, kip)
                              for kip in ("--lsp", "--checkdump", "--llvm", "--check")])))
