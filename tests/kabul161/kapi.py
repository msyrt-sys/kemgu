"""Çevrimdışı kabul kaydının olumlu ve olumsuz örnekleri."""
from datetime import date
from pathlib import Path
import sys
import unittest
import inspect
import os
import shlex
import shutil
import subprocess
from tempfile import TemporaryDirectory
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

    def test_olmayan(self):
        with self.assertRaisesRegex(ValueError, "commit depoda yok", msg="depoda olmayan commit kabul edildi"):
            kayit.denetle([dict(self.s, commit="0"*40)], [])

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
            ("is", "run_url", "https://api.github.com/repos/baska/kemgu/actions/runs/101"),
            ("is", "labels", ["ubuntu-latest"]),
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
        with self.assertRaisesRegex(ValueError, "CI sonucu", msg="iptal edilen koşu kabul edildi"):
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
                      s+b"*** [x] Error 1\n", b"ATLANDI (QEMU yok): calistir_x\n"+s, b"OK (skipped=1)\n"+s,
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

    def test_ayri_yuzeyler(self):
        self.yuzey.yerel = ["belgeler/G6_Mini_Ilk_Acilis.md"]
        iz = durum.Kanit(self.iz.tarih, self.tam, "kilavuz@"+"a"*64+":8", kayit.KILAVUZ, 0)
        self.assertEqual(self.deger("H8.3", iz)["durum"], "bayat")
        self.assertEqual(self.deger("H1.14", self.iz)["durum"], "karşılandı")
        self.yuzey = durum.Yuzey(KOK)
        self.yuzey.yerel = ["tools/g6/acilis.py"]
        for ad in ("H1.6", "H5.11", "H8.3"):
            self.assertEqual(self.deger(ad, iz)["durum"], "bayat")


class Kilavuz(unittest.TestCase):
    def test_uc_komut(self):
        # Yalnız geçici kopyada iki sabit tarihsel kimliği küçük Git grafına bağla.
        (KOK / "build").mkdir(exist_ok=True)
        with TemporaryDirectory(dir=KOK / "build") as td:
            kok = Path(td)
            dizin = kok / "tools/kabul"
            girdi = kok / "build/kabul"
            girdi.mkdir(parents=True)
            for yol in ("tools/kabul/ekle.py", "tools/kabul/kayit.py", "tools/kabul/kanit.py",
                        "tools/kapi/atlama.py", "tools/g6/kanit157.py", "tools/yuk/kabul_egilim.py", "tools/kosucu/masa120.py",
                        "tests/qemu/psf_kahin.py"):
                (kok / yol).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(KOK / yol, kok / yol)
            for ad in ("dis.tsv", "fiziksel.tsv"):
                baslik = (durum.DIZIN / ad).read_bytes().splitlines()[0]
                (dizin / ad).write_bytes(baslik+b"\n")

            ortam = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            ortam.update(GIT_ALLOW_PROTOCOL="", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                         GIT_AUTHOR_NAME="Kabul", GIT_COMMITTER_NAME="Kabul",
                         GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid")

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=kok, env=ortam, input=b"").decode().strip()

            git("init", "-q", "--object-format=sha1")
            agac = git("mktree")
            a, b = [git("commit-tree", agac, "-m", baslik) for baslik in ("a", "b")]
            onay = git("commit-tree", agac, "-p", a, "-p", b, "-m", "onay")
            tam = git("commit-tree", agac, "-p", onay, "-p", b, "-m", "birleşme")
            git("update-ref", "refs/remotes/origin/main", tam)
            git("tag", "-a", "c-kahin-son", a, "-m", "arşiv")
            (kok / "test/olcum").mkdir(parents=True)
            (kok / "test/olcum/c_son.json").write_bytes(json.dumps({"derleyici": a}).encode())
            kaynak = (durum.DIZIN / "dis_kayit.py").read_bytes()
            self.assertEqual(kaynak.count(dis.ONAY.encode()), 1)
            (dizin / "dis_kayit.py").write_bytes(kaynak.replace(dis.ONAY.encode(), onay.encode()))

            (girdi / "ci.json").write_bytes(json.dumps(ci_ornek(tam)).encode())
            (girdi / "etiket.txt").write_bytes(git("show-ref", "--tags").encode()+b"\n")
            (girdi / "main.log").write_bytes(acilis_ornek(tam))
            (girdi / "takim.log").write_bytes(ozet(tam))
            (girdi / "pxe.log").write_bytes(acilis_ornek(tam))
            (girdi / "usb.log").write_bytes(acilis_ornek(tam, False))

            def calistir(komut, rc=0):
                p = subprocess.run([sys.executable, *komut[1:]], cwd=kok, env=ortam, capture_output=True,
                                   encoding="utf-8", timeout=5)
                self.assertEqual(p.returncode, rc, p.stderr)
                return p.stdout if rc == 0 else p.stderr

            def defterler():
                return [(dizin / ad).read_bytes() for ad in ("dis.tsv", "fiziksel.tsv")]

            metin = (KOK / "belgeler/Kabul_Kaydi.md").read_text(encoding="utf-8")
            komutlar = metin.split("```sh\n")[1].split("```")[0].splitlines()
            self.assertEqual(len(komutlar), 3)
            for satir in komutlar:
                komut = shlex.split(satir)
                self.assertEqual(komut[:5], ["python3", "-B", "-X", "utf8", "tools/kabul/ekle.py"])
                self.assertEqual(komut[-1], "--yaz")
                once = defterler()
                oneri = calistir(komut[:-1])
                self.assertEqual(defterler(), once)
                self.assertEqual(calistir(komut), oneri)
                sonra = defterler()
                self.assertNotEqual(once, sonra)
                self.assertIn("Kanıt reddedildi", calistir(komut, 2))
                self.assertEqual(defterler(), sonra)
            diger = list(kayit.tablo(dizin / "dis.tsv", kayit.DIS))
            fizik = list(kayit.tablo(dizin / "fiziksel.tsv", kayit.FIZIKSEL))
            self.assertEqual([s["id"] for s in diger], ["H1.14", "H1.14", "H1.11", "H5.11", "H1.6"])
            self.assertEqual([s["id"] for s in fizik], ["H8.3"])
            with patch.object(dis, "KOK", kok), patch.object(dis, "TABAN", {"derleyici": a}):
                kayit.denetle(diger, fizik)
                izler = dis.kayitlar(diger, [tam])
                self.assertTrue(all(k.kod == 0 for k in izler.values()))
                self.assertEqual(durum.fiziksel_izler(fizik, durum.olcutler(durum.DIZIN/"olcut.tsv"))["H8.3"].kod, 0)


def bozmalar():
    # Kaynağa ve bayt kodu önbelleğine yazmadan her seferinde tek bir kuralı kaldır.
    deneyler = (
        (kayit.commit, 'git("rev-parse", "--verify", kisa + "^{commit}")', "kisa",
         Defter, "test_olmayan", "depoda olmayan commit kabul edildi"),
        (ekle.basari, 'adim.get("conclusion") != "success"', "False",
         Aktar, "test_sonuc", "iptal edilen koşu kabul edildi"),
        (durum.degerlendir, 'ad != "H1.11" and', "False and",
         Rapor, "test_bayat", "bayat CI kabul edildi"),
        (dis.eksikler, 'sha not in bulunan', "False",
         Main, "test_eksik", "eksik birleşme gizlendi"),
    )
    for islev, eski, yeni, sinif, test, ileti in deneyler:
        metin = inspect.getsource(islev)
        if metin.count(eski) != 1:
            raise AssertionError(f"Bozma tekil değil {eski}")
        ortam = {}
        exec(compile(metin.replace(eski, yeni), "<bozma161>", "exec"), islev.__globals__, ortam)
        ad = islev.__name__
        sonuc = unittest.TestResult()
        with patch.object(inspect.getmodule(islev), ad, ortam[ad]):
            sinif(test).run(sonuc)
        if (sonuc.testsRun != 1 or sonuc.errors or len(sonuc.failures) != 1
                or ileti not in sonuc.failures[0][1].splitlines()[-1]):
            raise AssertionError(f"{ad} beklenen ileti yok {sonuc.errors} {sonuc.failures}")
        print(f"Bozma {ad} → {ileti}")


if __name__ == "__main__":
    if not unittest.main(verbosity=2, exit=False).result.wasSuccessful():
        raise SystemExit(1)
    bozmalar()
    print("KANIT161 OK")
