"""Linux'ta her boy için yeni sunucu. RSS örnekleri yanıt geldikten sonra."""
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns

sys.path.insert(0, "tests/lsp255")
from olc import URI, aralik, denetle, kaynak, konum, oturum


def bellek(pid):
    kok = Path("/proc") / str(pid)
    alt = (kok / f"task/{pid}/children").read_text(encoding="utf-8").split()
    veri = (kok / "status").read_text(encoding="utf-8")
    kb = int(veri.split("VmRSS:")[1].split()[0])
    return kb + sum(bellek(p) for p in alt)


def olc(komut, n, tekrar):
    sure = {ad: [] for ad in ("aç", "boz", "geri", "tanım")}
    rss = []
    s = kaynak(n)

    def zaman(ad, islem, *args):
        bas = perf_counter_ns()
        sonuc = islem(*args)
        sure[ad].append((perf_counter_ns() - bas) / 1e6)
        rss.append(bellek(o.p.pid))
        return sonuc

    with oturum(komut) as o:
        for i in range(tekrar):
            if i:
                denetle(o.bildir("didClose") == [], "kapatma")
            denetle(zaman("aç", o.ac, s) == [], "açış")
            for v, ad, harf in [(2, "boz", "y"), (3, "geri", "x")]:
                r = aralik(n - 3, 8, 1)
                t = zaman(ad, o.degistir, v, dict(range=r, text=harf))
                denetle([(x["code"], x["range"]) for x in t] == ([("T002", r)] if v == 2 else []),
                        ("tuş tanısı", t))
                yer = zaman("tanım", o.belge, "definition", konum(n-2, 11))
                denetle(yer == dict(uri=URI, range=aralik(0, len("işlev "), len("hesap0"))), yer)
    denetle(len(rss) == 5*tekrar and min(rss) > 0, rss)
    print(n, "ms en az/ortanca", *(f"{k} {min(l):.3f}/{median(l):.3f}" for k, l in sure.items()),
          f"RSS en çok {max(rss)/1024:.1f} MiB", flush=True)


def olcum(komut, tekrar):
    for n in (1000, 10000, 50000):
        olc(komut, n, tekrar)


if __name__ == "__main__":
    for komut in (["build/kemgu", "--lsp"], [sys.executable, "-B", "tools/lsp/sunucu.py"]):
        print(komut)
        olcum(komut, 5)
