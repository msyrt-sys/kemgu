"""Tek tuşu, gerçek tanı yayınını ve iki konumlu sorguyu aynı süreçte ölç."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import statistics
import subprocess
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path("tools/lsp").resolve()))
from istemci import cerceve, oku

URI = "untitled:olcum.kem"


def denetle(kosul, hata):
    if not kosul:
        raise ValueError(str(hata)[:500])


def konum(s, k):
    return dict(line=s, character=k)


def aralik(s, k, boy):
    return dict(start=konum(s, k), end=konum(s, k + boy))


class Oturum:
    def __init__(self, p):
        self.p = p
        self.no = 0

    def gonder(self, ad, params, istek=False):
        m = dict(jsonrpc="2.0", method=ad, params=params)
        if istek:
            self.no += 1
            m["id"] = self.no
        self.p.stdin.write(cerceve(m))
        self.p.stdin.flush()

    def sor(self, ad, **params):
        self.gonder(ad, params, True)
        y = oku(self.p.stdout)
        denetle(y.get("id") == self.no, y)
        return y["result"]

    def yayin(self, uri):
        y = oku(self.p.stdout)
        denetle(y.get("method") == "textDocument/publishDiagnostics"
                and y["params"]["uri"] == uri, y)
        return y["params"]["diagnostics"]

    def bildir(self, ad, uri=URI, **params):
        self.gonder("textDocument/" + ad, dict(textDocument=dict(uri=uri)) | params)
        return self.yayin(uri)

    def ac(self, metin, uri=URI):
        self.gonder("textDocument/didOpen", dict(textDocument=dict(
            uri=uri, version=1, languageId="kemgu", text=metin)))
        return self.yayin(uri)

    def degistir(self, surum, *fark, uri=URI):
        return self.bildir("didChange", uri, textDocument=dict(uri=uri, version=surum),
                           contentChanges=fark)

    def belge(self, ad, yer, uri=URI, **ek):
        return self.sor("textDocument/" + ad, textDocument=dict(uri=uri), position=yer, **ek)


@contextmanager
def oturum(komut):
    with subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        o = Oturum(p)
        try:
            o.yetenek = o.sor("initialize", capabilities={})["capabilities"]
            denetle(o.yetenek["textDocumentSync"] == 2, o.yetenek)
            o.gonder("initialized", {})
            yield o
            denetle(o.sor("shutdown") is None, "kapanış")
            o.gonder("exit", {})
            denetle(p.communicate(timeout=5)[0] == b"" and p.returncode == 0, p.returncode)
        finally:
            if p.poll() is None:
                p.kill()


def kaynak(n):
    # Her blokta 50 satır, ayrı adlar ve yürütülebilir gövdeler.
    satir = []
    for i in range(n // 50):
        ad = "main" if i == n // 50 - 1 else f"hesap{i}"
        satir += [f"işlev {ad}() -> tam32 {{", "    değişken x: tam32 = 0;"]
        satir += [f"    x = x + {j};" for j in range(46)]
        satir += ["    ver " + ("hesap0() + " if i else "") + "x;", "}"]
    denetle(len(satir) == n, n)
    return "\n".join(satir)


def olc(komut, n, tekrar):
    metin = kaynak(n)
    sure = {ad: [] for ad in ("aç", "tuş", "tamamla", "tanım")}

    def zaman(ad, islem, *args):
        bas = perf_counter_ns()
        y = islem(*args)
        sure[ad].append((perf_counter_ns() - bas) / 1e6)
        return y

    with oturum(komut) as o:
        for i in range(tekrar):
            if i:
                denetle(not o.bildir("didClose"), "kapatma")
            tani = zaman("aç", o.ac, metin)
            denetle(not tani, tani)
            # x → y tanı doğurur, y → x kaldırır. İki yayını da bekle.
            for surum, harf in enumerate("yx", 2):
                fark = dict(range=aralik(n - 3, 8, 1), text=harf)
                tani = zaman("tuş", o.degistir, surum, fark)
                denetle([t["code"] for t in tani] == (["T002"] if harf == "y" else []), tani)
                yer = konum(n - 2, 11)
                liste = zaman("tamamla", o.belge, "completion", yer)
                denetle(any(t["label"] == "hesap0" for t in liste["items"]), "eksik aday")
                hedef = zaman("tanım", o.belge, "definition", yer)
                denetle(hedef == dict(uri=URI, range=aralik(0, len("işlev "), len("hesap0"))), hedef)
    print(n, "ms min/ortanca", *(f"{ad} {min(v):.3f}/{statistics.median(v):.3f}"
                                 for ad, v in sure.items()), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tekrar", type=int, default=3)
    p.add_argument("komut", nargs=argparse.REMAINDER)
    a = p.parse_args()
    for n in (100, 1000, 40000):
        olc(a.komut or ["build/kemgu", "--lsp"], n, a.tekrar)
