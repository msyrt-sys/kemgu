"""Yayın kümesini ve içeriğini gerçek JSON-RPC oturumunda denetle."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import statistics
import sys
from time import monotonic
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lsp153"))
import oturum

IYI = "genel işlev ölç() -> tam32 { ver 7; }"
KOTU = IYI.replace("ölç", "başka")
ANA = "kullan yan::{ölç};\nişlev main() -> tam32 { ver ölç(); }"


class Komsu(oturum.Sunucu):
    istemci = dict(textDocument=dict(synchronization=dict(didSave=True)))

    def setUp(self):
        super().setUp()
        self.yan = self.dizin / "yan.kem"
        self.yan.write_bytes(IYI.encode())
        self.surum = 0

    def bildirim(self, ad, yol, metin=None):
        self.surum += 1
        belge = dict(uri=yol.as_uri())
        alan = dict(textDocument=belge)
        if ad == "didOpen":
            belge.update(version=self.surum, languageId="kemgu", text=metin)
        if ad == "didChange":
            belge.update(version=self.surum)
            alan["contentChanges"] = [dict(text=metin)]
        if ad == "didSave" and metin is not None:
            alan["text"] = metin
        self.gonder("textDocument/" + ad, alan)

    def yayin(self, *yollar):
        # Sıradaki isteğin yanıtı bildirim dizisini kapatır. Eksik, çift ve
        # ilgisiz yayınlar bekleme süresi kullanmadan ortaya çıkar.
        self.no += 1
        self.gonder("sinir", {}, self.no)
        sonuc = {}
        while True:
            v = self.oku()
            if "id" in v:
                self.assertEqual((v["id"], v["error"]["code"]), (self.no, -32601))
                break
            self.assertEqual(v["method"], "textDocument/publishDiagnostics")
            u = v["params"]["uri"]
            self.assertNotIn(u, sonuc)
            sonuc[u] = v["params"]["diagnostics"]
        self.assertCountEqual(sonuc.keys(), [y.as_uri() for y in yollar])
        return [sonuc[y.as_uri()] for y in yollar]

    def belge_ac(self, yol, s, *etkilenen):
        self.bildirim("didOpen", yol, s)
        self.assertEqual(self.yayin(yol, *etkilenen), [[] for _ in range(1 + len(etkilenen))])

    def test_iz_kayit(self):
        self.assertEqual(self.yetenek["textDocumentSync"],
                         dict(openClose=True, change=2, save=dict(includeText=True)))
        self.ac(ANA)
        self.yan.write_bytes(KOTU.encode())
        self.bildirim("didSave", self.yan)
        hata = oturum.denetle(self.yol)
        self.assertEqual(len(hata), 2)
        self.assertEqual(self.yayin(self.yol), [hata])
        self.belge_ac(self.yan, IYI, self.yol)
        self.bildirim("didSave", self.yan, KOTU)
        self.assertEqual(self.yayin(self.yan, self.yol), [[], hata])
        self.bildirim("didChange", self.yan, IYI)
        self.assertEqual(self.yayin(self.yan, self.yol), [[], []])
        self.assertEqual(self.yan.read_bytes(), KOTU.encode())
        self.bildirim("didClose", self.yan)
        self.assertEqual(self.yayin(self.yan, self.yol), [[], hata])
        self.yan.unlink()
        self.gonder("workspace/didChangeWatchedFiles", dict(changes=[dict(uri=self.yan.as_uri(), type=3)]))
        self.assertEqual(self.yayin(self.yol)[0][0]["code"], "T040")
        self.belge_ac(self.yan, IYI, self.yol)
        self.assertFalse(self.yan.exists())
        self.bitir()

    def test_iz_gecis(self):
        ara = self.dizin / "ara.kem"
        s = "genel kullan yan::{ölç};"
        ara.write_bytes(s.encode())
        self.ac(ANA.replace("yan", "ara"))
        self.belge_ac(self.yan, IYI, self.yol)
        self.bildirim("didChange", self.yan, KOTU)
        self.assertEqual([d["code"] for d in self.yayin(self.yan, self.yol)[1]], ["T002"])
        self.bildirim("didChange", self.yan, IYI)
        self.assertEqual(self.yayin(self.yan, self.yol), [[], []])
        self.belge_ac(ara, s, self.yol)
        self.bildirim("didChange", self.yan, KOTU)
        self.assertEqual([[d["code"] for d in l] for l in self.yayin(self.yan, ara, self.yol)],
                         [[], ["T002"], ["T002"]])
        # Ara belge artık yan'ı almıyor. Önceki yol iki tüketiciden de düşmeli.
        self.bildirim("didChange", ara, IYI)
        self.assertEqual(self.yayin(ara, self.yol), [[], []])
        self.bildirim("didChange", self.yan, IYI)
        self.assertEqual(self.yayin(self.yan), [[]])
        self.bitir()

    def test_iz_ayni_ad(self):
        # Aynı son bileşen, farklı modül. Yüzde kodlu URI ve yıldızlı
        # içe aktarma da açık kaynağı bulmalı.
        alt = self.dizin / "ölçü"
        alt.mkdir()
        baska = alt / "yan.kem"
        baska.write_bytes(IYI.encode())
        self.ac(ANA.replace("yan::{ölç}", "ölçü::yan::*"))
        self.belge_ac(self.yan, IYI)
        self.belge_ac(baska, IYI, self.yol)
        self.bildirim("didChange", self.yan, KOTU)
        self.assertEqual(self.yayin(self.yan), [[]])
        self.bildirim("didChange", baska, KOTU)
        self.assertEqual([t["code"] for t in self.yayin(self.yol, baska)[0]], ["T002"])
        self.bildirim("didChange", baska, IYI)
        self.assertEqual(self.yayin(self.yol, baska), [[], []])
        self.bitir()

    def test_iz_cevrim(self):
        a = "kullan yan; genel işlev ilk() {}"
        b = "kullan a; genel işlev son() {}"
        for yol, s in [(self.yol, a), (self.yan, b)]:
            yol.write_bytes(s.encode())
        self.bildirim("didOpen", self.yol, a)
        self.yayin(self.yol)
        self.bildirim("didOpen", self.yan, b)
        self.yayin(self.yan, self.yol)
        self.bildirim("didChange", self.yan, b + " ")
        iki = self.yayin(self.yan, self.yol)
        self.assertEqual(self.yayin(), [])
        self.assertEqual(iki, [[], []])  # T051 öteki dosyadadır.
        self.bitir()

    def test_iz_ardisik(self):
        self.ac(ANA)
        self.belge_ac(self.yan, IYI, self.yol)
        self.yan.write_bytes(KOTU.encode())
        hata = oturum.denetle(self.yol)
        self.yan.write_bytes(IYI.encode())
        self.assertEqual(len(hata), 2)

        def gonder():
            for n in range(50):
                self.bildirim("didChange", self.yan, IYI if n % 2 else KOTU)

        # Boru kapasitesine bağlı kalmadan yaz ve oku. Her sürüm için
        # tüketicinin yayını değiştirilen belgenin yanıtından önce bitmeli.
        with ThreadPoolExecutor(max_workers=1) as havuz:
            istek = havuz.submit(gonder)
            for n in range(50):
                self.assertEqual(self.tani(self.belge), [] if n % 2 else hata)
                self.assertEqual(self.tani(dict(uri=self.yan.as_uri())), [])
            istek.result()
        self.bitir()

    def test_iz_yuk(self):
        self.ac(ANA)
        for n in range(28):
            y = self.dizin / str(n) / "yan.kem"
            self.belge_ac(y, '// kullan yan;\nsabit S: metin = "kullan yan;";')
        self.bildirim("didOpen", self.yan, IYI)
        taban = "--taban" in sys.argv
        uzun = "--uzun" in sys.argv
        adet = 10000 if uzun else 500
        yollar = [self.yan] if taban else [self.yan, self.yol]
        self.yayin(*yollar)
        self.yan.write_bytes(KOTU.encode())
        hata = oturum.denetle(self.yol)
        self.yan.write_bytes(IYI.encode())
        self.assertEqual(len(hata), 2)
        sure, rss = [], []
        durum = Path(f"/proc/{self.p.pid}/status")
        for n in range(adet):
            t = monotonic()
            self.bildirim("didChange", self.yan, IYI if n % 2 else KOTU)
            if uzun:
                # Ek ölçümde iki değişiklik arasına başka istek girmesin.
                sonuc = [self.tani(dict(uri=y.as_uri())) for y in reversed(yollar)][::-1]
            else:
                sonuc = self.yayin(*yollar)
            sure.append((monotonic() - t)*1000)
            self.assertEqual(sonuc, [[]] if taban else [[], [] if n % 2 else hata])
            if durum.exists():
                rss.append(int(re.search(r"VmRSS:\s+(\d+)", durum.read_text(encoding="utf-8"))[1]))
        self.bitir()
        print(f"30 belge, {adet} değişiklik, ms ortanca {statistics.median(sure):.3f}, "
              f"p95 {sorted(sure)[adet * 95 // 100 - 1]:.3f}, en çok {max(sure):.3f}")
        if rss:
            self.assertEqual(len(rss), adet)
            if uzun:
                print("500 adım sonları", rss[499::500])
            r = rss[500 if uzun else 50:]
            print(f"RSS KiB ilk/son {rss[0]}/{rss[-1]}, ısınma sonrası {min(r)}–{max(r)}, "
                  f"eğim {statistics.linear_regression(range(len(r)), r).slope:.4f}")
            self.assertLessEqual(max(r)-min(r), 2048)
        else:
            print("RSS ölçülemedi (/proc yok)")


if __name__ == "__main__":
    oturum.KEMGU = Path(sys.argv[1]).resolve()
    # Eksiği olan taban yalnız karşılaştırmalı süre ölçümünde kullanılır.
    adlar = ["Komsu.test_iz_yuk"] if {"--taban", "--uzun"}.intersection(sys.argv) else [
        "Komsu." + ad for ad in vars(Komsu) if ad.startswith("test_iz_")]
    unittest.main(argv=[sys.argv[0], *adlar], verbosity=2)
