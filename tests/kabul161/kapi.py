"""Çevrimdışı kabul kaydının olumlu ve olumsuz örnekleri."""
from datetime import date
from pathlib import Path
import sys
import unittest
import hashlib
import json
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kabul"))
import durum
import dis_kayit as dis
import kayit
import ekle


class Defter(unittest.TestCase):
    def setUp(self):
        self.tam = dis.git("rev-parse", "HEAD")
        self.s = dict(id="H1.6", tarih=str(date.today()), commit=self.tam, sonuc="geçti",
                      kanal="G6-tam", kaynak="takim.log:2", kosu="g6-123", sha256="a"*64)

    def test_commit(self):
        self.assertEqual(kayit.commit(self.tam[:12]), self.tam)
        for deger in ("", "HEAD", "0"*40, self.tam[:6]):
            with self.subTest(deger=deger), self.assertRaisesRegex(ValueError, "commit"):
                kayit.denetle([dict(self.s, commit=deger)], [])

    def test_alanlar(self):
        kayit.denetle([self.s], [])
        for alan in (dict(kosu=""), dict(sha256="a"*63), dict(tarih="2999-01-01"), dict(sonuc="")):
            with self.subTest(alan=alan), self.assertRaises(ValueError):
                kayit.denetle([dict(self.s, **alan)], [])
        with self.assertRaisesRegex(ValueError, "yinelenen"):
            kayit.denetle([self.s, self.s], [])

    def test_kilavuz(self):
        s = dict(self.s, id="H8.3", kaynak="kitap@"+self.s["sha256"]+":5", olcum=kayit.KILAVUZ)
        kayit.denetle([self.s], [s])
        for alan in (dict(kaynak="kitap:5"), dict(olcum="PXE=KABUK_HAZIR"),
                     dict(kaynak=s["kaynak"].replace("kitap", self.s["kosu"]))):
            with self.assertRaises(ValueError):
                kayit.denetle([self.s], [dict(s, **alan)])


def ci_ornek(tam):
    iyi = dict(status="completed", conclusion="success")
    kosu = dict(iyi, id=101, repository={"full_name": "msyrt-sys/kemgu"},
                head_sha=tam, path=".github/workflows/ci.yml", updated_at="2026-01-01T00:00:00Z")
    isler = [dict(iyi, name=ad, id=n, run_id=101, head_sha=tam,
                  steps=[dict(iyi, name="Tum testler (make test_tumu)")])
             for n, ad in enumerate(("Windows (MSYS2 UCRT64 + Clang64)", "Linux (Ubuntu / clang + libasan)"), 1)]
    return dict(runs=dict(workflow_runs=[kosu]), jobs=dict(total_count=2, jobs=isler))


def acilis_ornek(tam, pxe=True):
    yol = "KEMGU EFI AG IMZA OK\n" if pxe else ""
    return f"KEMGU EFI GIRIS\n{yol}KEMGU EFI SONRASI\nG157 IMAJ {tam}\nKABUK_HAZIR\n".encode()


def ozet(tam):
    return f"14:17 kc161 {tam[:12]} rc=0 süre=44dk (G6)\n".encode()


class Aktar(unittest.TestCase):
    def setUp(self):
        self.tam = dis.git("rev-parse", "HEAD")

    def test_ci(self):
        ham = json.dumps(ci_ornek(self.tam)).encode()
        a, b = ekle.ci(ham)
        self.assertEqual((a["kanal"], b["kanal"]), ("windows-tohum", "linux-tohum"))
        self.assertEqual((a["kaynak"], b["kaynak"]), ("101/1", "101/2"))
        self.assertEqual(a["sha256"], hashlib.sha256(ham).hexdigest())
        kayit.denetle([a, b], [])

    def test_etiket(self):
        # Açıklamalı etiketin kimliği, işaret ettiği commit'ten farklı.
        nesne = "a"*40
        ham = f"{nesne} refs/tags/c-kahin-son\n".encode()
        with patch.object(dis, "git", side_effect=[nesne, dis.TABAN["derleyici"]]):
            self.assertEqual(ekle.etiket(ham), dis.TABAN["derleyici"])
        with patch.object(dis, "git", return_value=nesne):
            with self.assertRaisesRegex(ValueError, "arşiv"):
                ekle.etiket(ham)
        for bozuk in (ham*2, ham.replace(b"son", b"sonra"), b""):
            with self.assertRaises(ValueError):
                ekle.etiket(bozuk)

    def test_g6(self):
        self.assertEqual(ekle.acilis(acilis_ornek(self.tam)), (self.tam, 5))
        self.assertEqual(ekle.acilis(b"UART\n"+acilis_ornek(self.tam)), (self.tam, 6))
        usb = acilis_ornek(self.tam, False).replace(b"\n", b"\r\n")
        self.assertEqual(ekle.acilis(usb, False), (self.tam, 4))
        self.assertEqual(ekle.takim(ozet(self.tam)), (self.tam, 1))


    def test_ci_ret(self):
        for hedef, alan, deger in (
            ("kosu", "conclusion", "failure"), ("kosu", "conclusion", "cancelled"),
            ("kosu", "repository", dict(full_name="baska/kemgu")),
            ("kosu", "head_repository", dict(full_name="baska/kemgu")),
            ("kosu", "updated_at", "2999-01-01T00:00:00Z"), ("kosu", "head_sha", ""),
            ("kosu", "head_sha", "0"*40), ("kosu", "path", "baska.yml"),
            ("is", "name", "Linux"), ("is", "run_id", 999), ("is", "head_sha", "a"*40),
            ("is", "status", "in_progress"), ("is", "conclusion", "skipped"), ("is", "id", 2),
            ("is", "steps", []), ("adim", "conclusion", "skipped"),
        ):
            veri = ci_ornek(self.tam)
            ilk = veri["jobs"]["jobs"][0]
            nesne = {"kosu": veri["runs"]["workflow_runs"][0], "is": ilk, "adim": ilk["steps"][0]}[hedef]
            nesne[alan] = deger
            with self.subTest(hedef=hedef, alan=alan, deger=deger), self.assertRaises(ValueError):
                ekle.ci(json.dumps(veri).encode())

    def test_sonuc(self):
        veri = ci_ornek(self.tam)
        veri["runs"]["workflow_runs"][0]["conclusion"] = "cancelled"
        with self.assertRaisesRegex(ValueError, "CI sonucu"):
            ekle.ci(json.dumps(veri).encode())

    def test_g6_ret(self):
        iz = acilis_ornek(self.tam)
        for bozuk in (b"KABUK_HAZIR\n", iz[:-2], iz*2, iz+b"G157 SANAL\n", iz+b"PANIK: dur\n",
                      iz.replace(b"KABUK_HAZIR", b"echo KABUK_HAZIR"), iz.replace(self.tam.encode(), b"0"*40)):
            with self.subTest(bozuk=bozuk), self.assertRaises(ValueError):
                ekle.acilis(bozuk)
        with self.assertRaisesRegex(ValueError, "PXE"):
            ekle.acilis(iz, False)
        s = ozet(self.tam)
        for bozuk in (s[:-1], s*2, s.replace(b"rc=0", b"rc=2"), s.replace(b"14:17", b"24:00"),
                      s.replace(b"(G6)", b"(QEMU)"), b"make: *** [hedef] Error 2\n"+s,
                      s+b"*** [x] Error 1\n", b"calistir_x ATLANDI\n"+s, b"SKIPPED\n"+s,
                      b"calistir_y rc=1\n"+s, s.replace(self.tam[:12].encode(), b"")):
            with self.subTest(bozuk=bozuk), self.assertRaises(ValueError):
                ekle.takim(bozuk)


class Main(unittest.TestCase):
    def setUp(self):
        self.gecmis = ["c"*40, "b"*40, "a"*40]
        self.grup = [dict(id="H5.11", commit=sha, tarih=str(date.today()), sonuc="geçti",
                          kanal="main-otomatik-G6", kaynak=f"g6.log:{n}")
                     for n, sha in enumerate(reversed(self.gecmis), 1)]

    def test_ilke(self):
        with patch.object(dis, "git", return_value="\n".join(self.gecmis+[dis.ONAY, "d"*40])) as git:
            self.assertEqual(dis.main_gecmisi(), self.gecmis)
            git.assert_called_once_with("rev-list", "--first-parent", "--merges", "refs/remotes/origin/main")
        with patch.object(dis, "git", return_value="\n".join(self.gecmis)):
            self.assertEqual(dis.main_gecmisi(), [])

    def test_eksik(self):
        self.assertEqual(dis.eksikler([], self.gecmis), self.gecmis[::-1], "eksik birleşme gizlendi")
        self.assertFalse(dis.birlesmeler(self.grup, self.gecmis))
        for i, s in enumerate(self.grup):
            eksik = self.grup[:i]+self.grup[i+1:]
            self.assertIn(s["commit"], dis.birlesmeler(eksik, self.gecmis))
        self.assertTrue(dis.birlesmeler(self.grup[::-1], self.gecmis))

    def test_esik(self):
        self.assertIsNone(dis.esik("Her main birleşmesinde G6 kapısı"))
        self.assertEqual(dis.esik("G6 · son 2 birleşme"), 2)
        def karar(n):
            return dis.kayitlar(self.grup[1:], self.gecmis, n)["H5.11"].kod
        self.assertEqual([karar(n) for n in (None, 1, 2, 3, 4)], [1, 0, 0, 1, 1])


class Rapor(unittest.TestCase):
    def setUp(self):
        self.liste = durum.olcutler(durum.DIZIN / "olcut.tsv")
        self.tam = dis.git("rev-parse", "HEAD")
        self.yuzey = durum.Yuzey(KOK)
        self.iz = durum.Kanit(str(date.today()), self.tam, "g6.log:1", "geçti", 0)

    def deger(self, ad, iz, **ek):
        return durum.degerlendir(dict(self.liste[ad], **ek), {}, {}, {ad: iz}, self.yuzey,
                                  gerekli={"calistir_kabul155"})

    def test_bekleyen(self):
        for ad in ("H1.6", "H1.11", "H1.14", "H5.11", "H8.3"):
            satir = self.deger(ad, None)
            self.assertEqual(satir["durum"], "açık")
            for alan in ("kayıt bekleniyor", "commit", "tarih", "koşu kimliği", "sonuç", "SHA-256"):
                self.assertIn(alan, satir["neden"])
        self.assertIn("kullanıcı kararı", self.deger("H5.11", None)["neden"])

    def test_bayat(self):
        self.yuzey.yerel = [".github/workflows/ci.yml"]
        self.assertEqual(self.deger("H1.14", self.iz)["durum"], "bayat", "bayat CI kabul edildi")
        self.assertEqual(self.deger("H1.11", self.iz)["durum"], "karşılandı")

    def test_karar(self):
        self.yuzey.yerel = []
        self.assertEqual(self.deger("H5.11", self.iz)["durum"], "kullanıcı kararı")
        self.assertEqual(self.deger("H5.11", self.iz, esik="G6 · son 1 birleşme")["durum"], "karşılandı")
        self.assertIn("kapı eksik", self.deger("H1.6", self.iz)["neden"])
        self.assertEqual(self.deger("H1.14", self.iz)["durum"], "karşılandı")


if __name__ == "__main__":
    if not unittest.main(verbosity=2, exit=False).result.wasSuccessful():
        raise SystemExit(1)
    print("KANIT161 OK")
