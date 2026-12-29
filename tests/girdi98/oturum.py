"""C — İki gerçek dosya, artımlı UTF-16 değişiklikler ve bağımsız CLI karşılığı."""
import statistics
import subprocess
import sys
import threading
from pathlib import Path
from time import perf_counter_ns

from ortak import KEM, dizin, kaydet, tanilar

sys.path.insert(0, str(Path("tools/lsp").resolve()))
from istemci import cerceve, oku  # noqa: E402


def dogrula(gelen, istenen):
    if gelen != istenen:
        raise ValueError(f"gelen {gelen!r}, beklenen {istenen!r}")


def konum(metin, i):
    on = metin[:i]
    satir = on.rsplit("\n", 1)[-1]
    return dict(line=on.count("\n"), character=len(satir.encode("utf-16-le")) // 2)


def aralik(metin, i, n):
    return dict(start=konum(metin, i), end=konum(metin, i+n))


def tani(metin, kod, sat, sut, ileti):
    satirlar = metin.split("\n")
    on = satirlar[sat-1].encode()[:sut-1].decode()
    nokta = konum("\n".join(satirlar[:sat-1] + [on]), len(metin))
    son = {**nokta, "character": nokta["character"] + 1}
    return dict(code=kod, message=ileti, range=dict(start=nokta, end=son), severity=1, source="kemgu")


def paket(yontem, params=None, no=None):
    m = dict(jsonrpc="2.0", method=yontem, params=params or {})
    if no is not None:
        m["id"] = no
    return cerceve(m)


class Oturum:
    def __init__(self, d, p):
        self.d, self.p = d, p
        self.tanilar = {}
        self.adim = 0
        self.zaman = []
        self.bellek = []
        self.surum = 0

    def ilet(self, veri, uri=None):
        self.p.stdin.write(veri)
        self.p.stdin.flush()
        return self.bekle(uri)

    def bekle(self, uri):
        # Sunucu etkilenen öteki açık belgeleri kendiliğinden, asıl belgeyi en son yayımlar.
        # Onları kaydedip beklenen yanıta (uri verildiyse o belgenin tanısına) kadar oku.
        while True:
            c = oku(self.p.stdout)
            if c.get("method") != "textDocument/publishDiagnostics" or c["params"]["uri"] == uri:
                return c
            self.tanilar[c["params"]["uri"]] = c["params"]["diagnostics"]

    def adim_at(self, dosya, metin, yontem, **params):
        self.adim += 1
        uri = dosya.as_uri()
        belge = dict(uri=uri)
        if yontem in ("didOpen", "didChange"):
            self.surum += 1
            belge.update(version=self.surum)
        if yontem == "didOpen":
            belge.update(text=metin, languageId="kemgu")
        if yontem == "didSave":
            dosya.write_text(metin, encoding="utf-8")
        bildirim = yontem.startswith("did")
        g = paket("textDocument/" + yontem, dict(textDocument=belge, **params),
                  None if bildirim else self.adim)
        if yontem == "didSave":
            # Kaydetme bildiriminin kendisi yanıtsız. Sıra için ardından sorgu.
            g += paket("workspace/symbol", dict(query="olmayan98"), self.adim)
        bas = perf_counter_ns()
        cevap = self.ilet(g, uri if bildirim and yontem != "didSave" else None)
        us = (perf_counter_ns()-bas)//1000
        durum = Path(f"/proc/{self.p.pid}/status").read_text(encoding="utf-8")
        rss = int(durum.split("VmRSS:")[1].split()[0])
        self.zaman.append(us)
        self.bellek.append(rss)
        dogrula(cevap["jsonrpc"], "2.0")
        if bildirim and yontem != "didSave":
            dogrula(cevap["method"], "textDocument/publishDiagnostics")
            dogrula(cevap["params"]["uri"], uri)
            self.tanilar[uri] = cevap["params"]["diagnostics"]
        else:
            dogrula(cevap["id"], self.adim)
        # Belgeyi kaydetmeden aynı dizindeki bir ikizle gerçek modül çözümü.
        ikiz = self.d / "ikiz.kem"
        ikiz.write_text(metin, encoding="utf-8")
        p = subprocess.run([KEM, "--check", ikiz], capture_output=True, timeout=10)
        beklenen = [tani(metin, *t) for t in tanilar(p)]
        dogrula(p.returncode, int(bool(beklenen)))
        dogrula(self.tanilar[uri], beklenen)
        kaydet(self.d / "oturum.jsonl", dict(adim=self.adim, yontem=yontem, us=us,
                                             kib=rss, tani=beklenen, belge=dosya.name))
        return cevap.get("result")

    def tur(self, i, emoji):
        yan, ana = self.d / "yan.kem", self.d / "ana.kem"
        y = f"genel işlev al() -> tam32 {{ ver {i}; }}"
        ad = f"ölç{i}"
        m = (f'kullan yan;\nsabit S: metin = "İğde{emoji}"; işlev {ad}() -> tam32 {{ ver yan::al(); }}\n'
             f'işlev main() -> tam32 {{ değişken ç = "ı{emoji}"; ver {ad}(); }}')
        yan.write_text(y, encoding="utf-8")
        ana.write_text(m, encoding="utf-8")
        self.adim_at(yan, y, "didOpen")
        self.adim_at(ana, m, "didOpen")
        im = m.rindex(ad)
        def duzelt(eski, b, n, ek):
            yeni = eski[:b] + ek + eski[b+n:]
            self.adim_at(ana, yeni, "didChange",
                         contentChanges=[dict(range=aralik(eski, b, n), text=ek)])
            return yeni

        hatali = duzelt(m, im, 0, "x")
        duzelt(hatali, im, 1, "")
        yapistir = "yok() + yanlisAd() + "
        hatali = duzelt(m, im, 0, yapistir)
        duzelt(hatali, im, len(yapistir), "")
        self.adim_at(ana, m, "didSave")
        yer = konum(m, im)
        tanim = aralik(m, m.index(ad), len(ad))
        sonuc = self.adim_at(ana, m, "definition", position=yer)
        dogrula(sonuc, dict(uri=ana.as_uri(), range=tanim))
        sonuc = self.adim_at(ana, m, "completion", position=yer)
        dogrula(any(x["label"] == ad and x["kind"] == 3 for x in sonuc["items"]), True)
        yeni_ad = f"say{i}"
        sonuc = self.adim_at(ana, m, "rename", position=yer, newName=yeni_ad)
        degisen = [dict(range=r, newText=yeni_ad) for r in [tanim, aralik(m, im, len(ad))]]
        dogrula(sonuc, dict(changes={ana.as_uri(): degisen}))
        yeni = m.replace(ad, yeni_ad)
        self.adim_at(ana, yeni, "didChange", contentChanges=[dict(text=yeni)])
        self.adim_at(ana, m, "didChange", contentChanges=[dict(text=m)])
        y = y.replace(f"ver {i};", f"ver {i+1};")
        self.adim_at(yan, y, "didChange", contentChanges=[dict(text=y)])
        self.adim_at(yan, y, "didSave")
        self.adim_at(ana, m, "didChange", contentChanges=[dict(text=m)])
        virgul = m.rindex(";")
        eksik = duzelt(m, virgul, 1, "")
        duzelt(eksik, virgul, 0, ";")
        self.adim_at(ana, m, "didSave")
        self.adim_at(ana, m, "didClose")
        self.adim_at(yan, y, "didClose")


def oturum(adet, emoji="😀"):
    d = dizin("c")
    with subprocess.Popen([KEM, "--lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as p:
        zaman = threading.Timer(60 + adet/10, p.kill)
        zaman.start()
        try:
            o = Oturum(d, p)
            bas = o.ilet(paket("initialize", dict(capabilities={}), 0))
            dogrula(bas["result"]["capabilities"]["textDocumentSync"], 2)
            p.stdin.write(paket("initialized"))
            for i in range(adet//20):
                o.tur(i, emoji)
            dogrula(o.adim, adet)
            dogrula(o.ilet(paket("shutdown", no=adet+1) + paket("exit")),
                    dict(jsonrpc="2.0", id=adet+1, result=None))
            dogrula(p.communicate(timeout=10), (b"", b""))
            dogrula(p.returncode, 0)
        finally:
            zaman.cancel()
            if p.poll() is None:
                p.kill()
    bellek = o.bellek[20:]
    artis = max(bellek) - min(bellek)
    print("C", adet, "µs p50/p95/en çok", statistics.median(o.zaman),
          sorted(o.zaman)[int(.95*adet)], max(o.zaman),
          "RSS KiB ilk/son/tepe/fark", bellek[0], bellek[-1], max(bellek), artis, flush=True)
    if artis > 2048:
        raise ValueError("RSS açıklığı 2 MiB üzerinde")


if __name__ == "__main__":
    oturum(2000)
    oturum(2000, "🚀🌍")
    oturum(14400, "🌍")
