"""Gerçek --lsp oturumunda yöntem başına RSS ve yanıt süresi (Linux)."""
import argparse
import statistics
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from time import perf_counter_ns

sys.path.insert(0, str(Path("tests/girdi98").resolve()))
from oturum import dogrula, konum, oku, paket  # noqa: E402

KAYNAK = "genel işlev al() -> tam32 { ver 42; }\nişlev main() -> tam32 { ver al(); }"
SORGU = ("hover", "definition", "references", "rename", "completion",
         "semanticTokens/full", "documentSymbol", "workspace/symbol")
YONTEM = ("didOpen", "didChange", "didSave", "didClose", "bos-kapat", "ac-kapat", *SORGU)
YAYIN = "textDocument/publishDiagnostics"


def rss(pid):
    with open(f"/proc/{pid}/smaps_rollup", encoding="utf-8") as f:
        return next(int(s.split()[1]) * 1024 for s in f if s.startswith("Rss:"))


def egim(ornek):
    # Uzak örnek çiftlerinin ortancası. Tek sayfa sıçraması ya da tek
    # uç değer, ilk ve son RSS'in farkındaki kadar ağırlık taşımaz.
    return statistics.median((b - a) / (j - i)
                             for i, a in ornek for j, b in ornek
                             if j - i >= (ornek[-1][0] - ornek[0][0]) // 2)


def ac(uri, metin):
    return paket("textDocument/didOpen",
                 dict(textDocument=dict(uri=uri, text=metin, languageId="kemgu", version=1)))


def ileti(ad, uri, metin):
    belge = dict(uri=uri)
    if ad == "didOpen":
        return ac(uri, metin)
    if ad == "bos-kapat":
        return ileti("didClose", uri, metin)
    if ad == "ac-kapat":
        return ac(uri, metin) + ileti("didClose", uri, metin)
    if ad == "workspace/symbol":
        return paket(ad, dict(query="al"), 1)
    p = dict(textDocument=belge)
    if ad == "didChange":
        belge["version"] = 2
        p["contentChanges"] = [dict(text=metin)]
    if ad in SORGU:
        p.update(position=konum(metin, metin.rindex("al()")), newName="oku",
                 context=dict(includeDeclaration=True))
    return paket("textDocument/" + ad, p, 1 if ad in SORGU else None)


def yayin(akis, uri, sayi):
    c = oku(akis)
    dogrula(c["method"], YAYIN)
    dogrula(c["params"]["uri"], uri)
    dogrula(len(c["params"]["diagnostics"]), sayi)


def dene(p, dizin, ad, adet, boy, tani, bagli):
    dosya = dizin / "yan.kem"
    uri = dosya.as_uri()
    metin = KAYNAK.replace("42", "yok() + " * tani + "42")
    metin += " " * (boy - len(metin.encode()))
    dosya.write_text(metin, encoding="utf-8")
    g = ileti(ad, uri, metin)
    p.stdin.write(paket("initialize", dict(capabilities={}), 0))
    p.stdin.flush()
    dogrula(oku(p.stdout)["result"]["capabilities"]["textDocumentSync"], 2)
    p.stdin.write(paket("initialized"))
    isinma = 2000
    # Yalnız kapatma maliyeti için her yuvayı önceden doldur. Belge
    # sayısının azaldığı bu deneyde RSS, bırakılan alanla dengelenebilir.
    if ad == "didClose":
        for i in range(1, isinma + adet + 1):
            u = f"untitled:belge{i:05d}"
            p.stdin.write(ac(u, metin))
            p.stdin.flush()
            yayin(p.stdout, u, 0)
    elif ad not in ("didOpen", "bos-kapat", "ac-kapat"):
        p.stdin.write(ac(uri, metin))
        p.stdin.flush()
        yayin(p.stdout, uri, tani)
    diger = [(dizin / f"ana{i}.kem").as_uri() for i in range(bagli)]
    for u in diger:
        p.stdin.write(ac(u, "kullan yan; işlev main() -> tam32 { ver yan::al(); }"))
        p.stdin.flush()
        yayin(p.stdout, u, 0)
    # Kapalı URI'ye didClose yanıtsızdır. Her örnek sınırında ayrı bir
    # sıra işareti kullan. Geçerli kapatmayı ac-kapat çiftiyle de ölç.
    isaret = paket("workspace/symbol", dict(query=""), 2)
    zaman, bellek = [], []
    aralik = adet // 100
    for i in range(1, isinma + adet + 1):
        if ad == "didClose":
            uri = f"untitled:belge{i:05d}"
            g = ileti(ad, uri, metin)
        bas = perf_counter_ns()
        p.stdin.write(g)
        if ad != "bos-kapat":
            p.stdin.flush()
            if ad in SORGU:
                c = oku(p.stdout)
                dogrula(c["id"], 1)
                if not c["result"]:
                    raise ValueError((ad, c))
            else:
                for u in diger:
                    yayin(p.stdout, u, 0)
                yayin(p.stdout, uri, tani)
                if ad == "ac-kapat":
                    yayin(p.stdout, uri, 0)
            if i > isinma:
                zaman.append((perf_counter_ns() - bas) / 1000)
        if i >= isinma and (i - isinma) % aralik == 0:
            if ad == "bos-kapat":
                p.stdin.write(isaret)
                p.stdin.flush()
                dogrula(oku(p.stdout), dict(jsonrpc="2.0", id=2, result=[]))
            bellek.append((i - isinma, rss(p.pid)))
    p.stdin.write(paket("shutdown", no=3) + paket("exit"))
    p.stdin.flush()
    dogrula(oku(p.stdout), dict(jsonrpc="2.0", id=3, result=None))
    dogrula(p.communicate(timeout=5)[0], b"")
    dogrula(p.returncode, 0)
    sure = "-" if not zaman else f"{statistics.median(zaman):.1f}/{sorted(zaman)[int(.95*adet)]:.1f}"
    print(ad, len(metin.encode()), tani, bagli, adet, f"{egim(bellek):.2f}", sure,
          bellek[0][1], bellek[-1][1], flush=True)
    return bellek


def olc(kem, ad, adet, boy=0, tani=0, bagli=0, sure=180, sayac=False):
    with tempfile.TemporaryDirectory(dir="build", prefix="lsp168-") as d, \
            tempfile.TemporaryFile() as hata, subprocess.Popen(
                [kem, "--lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=hata) as p:
        saat = threading.Timer(sure, p.kill)
        saat.start()
        try:
            bellek = dene(p, Path(d).resolve(), ad, adet, boy, tani, bagli)
        finally:
            saat.cancel()
            if p.poll() is None:
                p.kill()
            p.wait()
            hata.seek(0)
            iz = hata.read().decode("utf-8").splitlines()
            if sayac:
                if not iz or not all(x.startswith("S168 ") for x in iz):
                    raise ValueError(f"Geçersiz sayaç çıktısı: {iz[:3]}")
                print(*iz, sep="\n")
            else:
                dogrula(iz, [])
    return bellek


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("kem")
    a.add_argument("--sayac", action="store_true")
    a.add_argument("--adet", type=int, default=20000)
    a.add_argument("--yontem", choices=YONTEM)
    sec = a.parse_args()
    print("yöntem bayt tanı bağımlı adım B/adım p50/p95(µs) ilk(B) son(B)")
    if sec.adet < 100 or sec.adet % 100:
        a.error("Adım sayısı 100’ün pozitif katı olmalı")
    for ad in ([sec.yontem] if sec.yontem else YONTEM):
        olc(sec.kem, ad, sec.adet, sayac=sec.sayac)
    if not sec.yontem:
        for boy, tani, bagli in [(4096, 0, 0), (256, 0, 0), (256, 5, 0), (0, 0, 3)]:
            olc(sec.kem, "didChange", sec.adet, boy, tani, bagli, sayac=sec.sayac)
