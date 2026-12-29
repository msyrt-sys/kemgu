"""Gerçek stdio sunucusunu dosya başına bağımsız --check ile karşılaştır."""
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import tempfile
from threading import Timer
from time import monotonic
import unittest

KOK = Path(__file__).resolve().parents[2]
KEMGU = KOK / "build" / ("kemgu.exe" if os.name == "nt" else "kemgu")


def cerceve(yontem, alan, no=None):
    mesaj = dict(jsonrpc="2.0", method=yontem, params=alan)
    if no is not None:
        mesaj["id"] = no
    b = json.dumps(mesaj, ensure_ascii=False).encode()
    return f"Content-Length: {len(b)}\r\n\r\n".encode() + b


def sutun(metin):
    return len(metin.encode("utf-16le")) // 2


def konum(metin, i):
    once = metin[:i]
    return dict(line=once.count("\n"), character=sutun(once.rsplit("\n", 1)[-1]))


def aralik(metin, i, boy):
    return dict(start=konum(metin, i), end=konum(metin, i + boy))


def denetle(yol):
    sonuc = subprocess.run([KEMGU, "--check", yol], timeout=5, capture_output=True, encoding="utf-8")
    satirlar = yol.read_bytes().split(b"\n")
    tanilar = []
    for kod, ileti, satir, bayt in re.findall(
            r"^hata\[(\w+)\]: (.*)\n +--> .*:(\d+):(\d+)$", sonuc.stderr, re.M):
        i = int(satir) - 1
        j = sutun(satirlar[i][:int(bayt)-1].decode())
        tanilar.append(dict(code=kod, message=ileti, source="kemgu", severity=1,
                            range=dict(start=dict(line=i, character=j), end=dict(line=i, character=j+1))))
    if (sonuc.returncode != int(bool(tanilar)) or len(tanilar) != sonuc.stderr.count("hata[")
            or not sonuc.stdout.startswith("HATA:" if tanilar else "OK:")):
        raise ValueError(sonuc)
    return tanilar


class Sunucu(unittest.TestCase):
    def setUp(self):
        self.dizin = Path(self.enterContext(tempfile.TemporaryDirectory(dir=KOK / "build")))
        self.yol = self.dizin / "a.kem"
        self.belge = dict(uri=self.yol.as_uri())
        self.p = self.enterContext(subprocess.Popen([KEMGU, "--lsp"], cwd=self.dizin,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE))
        self.addCleanup(self.p.kill)
        # Başlık veya gövde yarım kalırsa yalnız bu denemenin sunucusunu durdur.
        sinir = Timer(45, self.p.kill)
        sinir.start()
        self.addCleanup(sinir.cancel)
        self.no = 0
        self.yetenek = self.iste("initialize", dict(processId=None, rootUri=None,
                                                   capabilities={}))["capabilities"]
        self.gonder("initialized", {})

    def gonder(self, ad, alan, no=None):
        self.p.stdin.write(cerceve(ad, alan, no))
        self.p.stdin.flush()

    def oku(self):
        baslik = self.p.stdout.readline()
        self.assertRegex(baslik, rb"^Content-Length: [0-9]+\r\n$")
        self.assertEqual(self.p.stdout.readline(), b"\r\n")
        veri = json.loads(self.p.stdout.read(int(baslik.split()[1])))
        self.assertEqual(veri["jsonrpc"], "2.0")
        return veri

    def iste(self, ad, alan, hata=None):
        self.no += 1
        self.gonder(ad, alan, self.no)
        veri = self.oku()
        self.assertEqual(veri["id"], self.no)
        if hata is not None:
            self.assertEqual(veri["error"]["code"], hata)
        else:
            return veri["result"]

    def bitir(self, bozuk=False):
        self.assertIsNone(self.iste("shutdown", {}))
        self.iste("initialize", {}, -32600)
        self.gonder("exit", {})
        self.assertEqual(self.p.wait(timeout=3), 0)
        self.assertEqual(self.p.stdout.read(), b"")
        hata = self.p.stderr.read()
        if bozuk:
            self.assertIn(b"json", hata)
        else:
            self.assertEqual(hata, b"")

    def tani(self, belge):
        veri = self.oku()
        self.assertEqual(veri["method"], "textDocument/publishDiagnostics")
        self.assertEqual(veri["params"]["uri"], belge["uri"])
        return veri["params"]["diagnostics"]

    def ac(self, metin):
        self.yol.write_bytes(metin.encode())
        self.gonder("textDocument/didOpen", dict(textDocument=dict(
            self.belge, languageId="kemgu", version=1, text=metin)))
        self.assertEqual(self.tani(self.belge), denetle(self.yol))

    def kapat(self):
        self.gonder("textDocument/didClose", dict(textDocument=self.belge))
        self.assertEqual(self.tani(self.belge), [])

    def test_yetenek(self):
        s = 'işlev ölç() -> tam32 { ver 7; }\nsabit S: metin = "😀"; işlev main() -> tam32 { ver ölç(); }'
        self.ac(s)
        self.assertEqual(self.yetenek["textDocumentSync"], 2)
        a, b = [aralik(s, i, len("ölç")) for i in (s.index("ölç"), s.rindex("ölç"))]
        alan = dict(textDocument=self.belge, position=b["start"])

        def sor(ad, **ek):
            self.assertTrue(self.yetenek[ad + "Provider"])
            return self.iste("textDocument/" + ad, dict(alan, **ek))

        self.assertIn("ölç", sor("hover")["contents"]["value"])
        self.assertEqual(sor("definition"), dict(self.belge, range=a))
        self.assertEqual(sor("references", context=dict(includeDeclaration=True)),
                         [dict(self.belge, range=r) for r in (a, b)])
        self.assertEqual(sor("rename", newName="bul")["changes"],
                         {self.belge["uri"]: [dict(range=r, newText="bul") for r in (a, b)]})
        self.assertEqual([x["name"] for x in sor("documentSymbol")], ["ölç", "S", "main"])
        self.assertTrue({"ölç", "işlev"} <= {x["label"] for x in sor("completion")["items"]})
        self.assertTrue(self.yetenek["workspaceSymbolProvider"])
        self.assertEqual(self.iste("workspace/symbol", dict(query="main"))[0]["name"], "main")
        self.assertTrue(self.yetenek["semanticTokensProvider"]["full"])
        self.assertTrue(self.iste("textDocument/semanticTokens/full", alan)["data"])
        for ad, anahtar in [("diagnostic", "diagnosticProvider"), ("formatting", "documentFormattingProvider")]:
            self.assertNotIn(anahtar, self.yetenek)
            self.iste("textDocument/" + ad, dict(alan, options=dict(tabSize=4, insertSpaces=True)), -32601)
        self.bitir()

    def test_tuslar(self):
        ilk = 'sabit S: metin = "İ😀"; işlev main() -> tam32 { ver 1; }'
        self.ac(ilk)
        s = ilk
        sure, rss, kodlar = [], [], []
        for n in range(500):
            # Tek karakter ekle/sil ve geri al. Emoji silme iki UTF-16 birimi tüketir.
            ara, boy, yeni = [("1", 0, "ş"), ("1", 0, "ğ"), ("ğ", 1, ""), ("ş", 1, ""),
                              ("; }", 1, ""), (" }", 0, ";"), ("😀", 1, ""), ('";', 0, "😀"),
                              ("1", 0, "ö"), ("ö", 1, "")][n % 10]
            i = s.rindex(ara)
            degisim = dict(range=aralik(s, i, boy), text=yeni)
            s = s[:i] + yeni + s[i+boy:]
            bas = monotonic()
            self.gonder("textDocument/didChange", dict(textDocument=dict(self.belge, version=n+2),
                                                         contentChanges=[degisim]))
            gelen = self.tani(self.belge)
            sure.append((monotonic() - bas)*1000)
            # Sunucu yanıtından sonra yaz: diskteki önceki sürüm kâhin olamaz.
            self.yol.write_bytes(s.encode())
            self.assertEqual(gelen, denetle(self.yol), (n, s))
            kodlar.extend(t["code"] for t in gelen)
            durum = Path(f"/proc/{self.p.pid}/status")
            if durum.exists() and n >= 20:
                rss.append(int(re.search(r"VmRSS:\s+(\d+)", durum.read_text(encoding="utf-8"))[1]))
        self.assertEqual(s, ilk)
        self.assertEqual(set(kodlar), {"T002", "P090"})
        self.kapat()
        self.ac(ilk.replace("1", "şey"))
        self.kapat()
        self.ac(ilk)
        self.bitir()
        print(f"500/500 · {len(kodlar)} tanı · ms ortanca {statistics.median(sure):.3f}, "
              f"p95 {sorted(sure)[474]:.3f}, en çok {max(sure):.3f}")
        if rss:
            egim = statistics.linear_regression(range(len(rss)), rss).slope
            print(f"RSS {len(rss)} örnek {min(rss)}–{max(rss)} KiB, eğim {egim:.4f} KiB/tuş")
            self.assertLessEqual(max(rss) - min(rss), 2048)
        else:
            print("RSS ölçülemedi (/proc yok)")

    def test_komsu(self):
        yan = self.dizin / "yan.kem"
        iyi = "genel işlev ölç() -> tam32 { ver 7; }"
        yan.write_bytes(iyi.encode())
        self.ac("kullan yan::{ölç};\nişlev main() -> tam32 { ver ölç(); }")
        komsu = dict(uri=yan.as_uri())
        self.gonder("textDocument/didOpen", dict(textDocument=dict(
            komsu, languageId="kemgu", version=1, text=iyi)))
        self.assertEqual(self.tani(komsu), denetle(yan))
        for no, s in enumerate([iyi.replace("ölç", "başka"), iyi], 2):
            yan.write_bytes(s.encode())
            self.gonder("textDocument/didChange", dict(textDocument=dict(komsu, version=no),
                                                         contentChanges=[dict(text=s)]))
            self.assertEqual(self.tani(komsu), denetle(yan))
            # Sıradaki yanıt, açık ana dosyaya otomatik bildirim gelmediğini gösterir.
            self.iste("workspace/symbol", dict(query="main"))
            self.gonder("textDocument/didChange", dict(textDocument=dict(self.belge, version=no),
                contentChanges=[dict(range=aralik("", 0, 0), text="")]))
            tanilar = self.tani(self.belge)
            self.assertEqual(tanilar, denetle(self.yol))
            self.assertEqual(len(tanilar), 2 if no == 2 else 0)
        self.bitir()

    def test_bozuk(self):
        self.p.stdin.write(b"Content-Length: 1\r\n\r\n{")
        self.iste("yok", {}, -32601)
        self.bitir(bozuk=True)
        for veri, kod in [(b"Content-Len", 0), (b"Content-Length: 40\r\n\r\n{", 0),
                          (cerceve("exit", {}), 1)]:
            r = subprocess.run([KEMGU, "--lsp"], input=veri, capture_output=True, timeout=3)
            self.assertEqual((r.returncode, r.stdout), (kod, b""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
