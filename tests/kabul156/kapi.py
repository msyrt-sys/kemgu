"""Kabul raporunun kaynak ve günlük bozma sınamaları."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
import os
import re
from copy import deepcopy
import hashlib
import subprocess
from tempfile import TemporaryDirectory
from dataclasses import replace
from datetime import date
from unittest.mock import Mock, patch
import json
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kabul"))
import durum
import kanit
from atlama import olculmeyenler
from durum import c_son, dis, dil_kaniti as dil


def ornek_c(t=c_son.TABAN):
    return dict(makine=t["makine"], sinif=t["sinif"], taban=c_son.kimlik(t),
                **{kip: [list(c_son.ozet(t[kip], 3*c_son.TEKRAR)) for _ in range(c_son.TEKRAR)] for kip in c_son.KIPLER})


def c_gunluk(veri):
    return c_son.ON_EK + json.dumps(veri) + "\nC-SON-SERT 4/4\nDERLEME OK build/derleme_olcum.json"


class Oran(unittest.TestCase):
    def test_dort_sert_sinir(self):
        # Tam tavan = taban * yüzde // 100. CPU en küçük, RSS en büyük.
        for ad, (_, b, t) in c_son.oranlar(ornek_c()).items():
            with self.subTest(ad=ad):
                i = c_son.MADDELER.index(ad)
                veri = ornek_c()
                for ek in (0, 1):
                    for cift in veri[c_son.KIPLER[i//2]]:
                        cift[i%2] = b*t//100 + ek
                    self.assertEqual(c_son.asimlar(c_son.oranlar(veri)), [ad] if ek else [])
                    for m in (ad, "H0.6"):
                        self.assertEqual(c_son.karar(m, c_gunluk(veri))[0], "açık" if ek else "karşılandı")
        self.assertEqual(c_son.karar("H0.6", c_gunluk(ornek_c()).replace("4/4", "3/4"))[0], "açık")

    def test_olcum_yolu(self):
        # Gerçek ölçüm işlevi her aşımı üst kapının hata listesine taşımalı.
        with (patch.dict(os.environ, {"RUNNER_ENVIRONMENT": ""}),
              patch.object(c_son.sys, "platform", "linux"),
              patch.object(c_son.subprocess, "run", return_value=Mock(returncode=0)),
              patch.object(c_son, "hazirla"), patch.object(c_son, "olc") as olc,
              TemporaryDirectory() as td):
            for ad in (None, *c_son.MADDELER):
                v = ornek_c()
                if ad:
                    i = c_son.MADDELER.index(ad)
                    for ornek in v[c_son.KIPLER[i//2]]:
                        ornek[i%2] *= 2
                olc.side_effect = [v["llvm"], v["check"]]
                log = StringIO()
                with redirect_stdout(log):
                    hatalar = c_son.denetle(td, lambda: (v["makine"], [0]))
                self.assertEqual([h.split()[0] for h in hatalar], [ad] if ad else [])
                self.assertEqual("C-SON-SERT" in log.getvalue(), not ad)

    def test_yerinde(self):
        """Tabanı olmayan makinede C aynı yerde kurulur. Kurulamazsa dört oran ÖLÇÜLMEDİ sayılır."""
        def kos(oran, github=False, kur=None, coken=False):
            def olc(ikili, dizin, cpu, kip, tekrar=c_son.TEKRAR):
                if tekrar == 0:
                    return []
                if coken:
                    raise subprocess.CalledProcessError(139, "codegen")
                i = 2*c_son.KIPLER.index(kip)
                return [[[oran[i], oran[i+1]]]*tekrar, [[100, 100]]*tekrar]
            log = StringIO()
            with (TemporaryDirectory() as td, redirect_stdout(log), patch.object(c_son.sys, "platform", "linux"),
                  patch.dict(os.environ, {"RUNNER_ENVIRONMENT": "github-hosted" if github else ""}),
                  patch.object(c_son.subprocess, "run", return_value=Mock(returncode=0)),
                  patch.object(c_son, "hazirla"), patch.object(c_son, "c_kur", side_effect=kur),
                  patch.object(c_son, "olc", side_effect=olc) as cagri):
                sorun = c_son.denetle(td, lambda: ("x86_64 deneme", [0]))
            return sorun, log.getvalue() + "DERLEME OK build/derleme_olcum.json", cagri.call_count
        sorun, log, adet = kos((100, 125, 100, 125))
        self.assertEqual((sorun, adet), ([], 4))     # iki yetenek çağrısı ve tek tur
        for ad, d in (("H0.1", "karşılandı"), ("H0.2", "karşılandı"), ("H0.3", "ölçülmüyor"), ("H0.4", "karşılandı"),
                      ("H0.6", "karşılandı"), ("H1.12", "karşılandı")):
            self.assertEqual(c_son.karar(ad, log)[0], d, ad)
        # Her aşım hatadır, ama ancak bütün turlar bitince.
        for i, ad in enumerate(c_son.MADDELER):
            sorun, log, adet = kos([x+(i == j) for j, x in enumerate((100, 125, 100, 125))])
            self.assertEqual(([s.split()[0] for s in sorun], adet), ([ad], 2+2*c_son.YERINDE_TUR))
            self.assertEqual(c_son.karar("H0.6", log)[0], "açık")
        self.assertEqual(kos((100, 125, 125, 125), True)[0], [])
        self.assertTrue(kos((100, 125, 126, 125), True)[0])
        # Çöken KEMGU ölçülmedi sayılmaz.
        with self.assertRaises(subprocess.CalledProcessError):
            kos((1, 1, 1, 1), coken=True)
        sorun, log, _ = kos((1, 1, 1, 1), kur=ValueError("gcc (13) yok"))
        self.assertEqual((sorun, len(olculmeyenler(log))), ([], 4))
        self.assertEqual(kanit.hata(kanit.Kanit("2026-12-31", "a"*40, "g", log, 0)), "")
        for ad in (*c_son.MADDELER, "H0.6", "H1.12"):
            self.assertEqual(c_son.karar(ad, log)[0], "ölçülmüyor")

    def test_yerinde_bozuk(self):
        v = dict(makine="x", sinif="yerel", taban=c_son.kimlik(c_son.TABAN), llvm=[[1, 1]]*7, check=[[1, 1]]*7,
                 yerinde=dict(derleyici=c_son.TABAN["derleyici"], llvm=[[1, 1]]*7, check=[[1, 1]]*7))
        self.assertEqual(c_son.karar("H0.6", c_gunluk(v))[0], "karşılandı")
        for bozuk in (dict(v, makine=c_son.TABAN["makine"]), dict(v, sinif="Spark"), dict(v, llvm=[[1, 1]]*8),
                      dict(v, yerinde=dict(v["yerinde"], derleyici="a"*40)), dict(v, taban="eski"),
                      dict(v, yerinde=dict(v["yerinde"], check=[[1, 1]]*14)), dict(v, llvm=[], check=[])):
            self.assertEqual(c_son.karar("H0.6", c_gunluk(bozuk))[0], "ölçülmüyor")

    def test_iki_kat(self):
        v = ornek_c()
        for ek in (0, 1):
            for cift in v["llvm"]:
                cift[0] = 2*c_son.ozet(c_son.TABAN["llvm"], 3*c_son.TEKRAR)[0]+ek
            self.assertEqual(c_son.karar("H1.12", c_gunluk(v))[0], "açık" if ek else "karşılandı")
            self.assertEqual(c_son.karar("H0.1", c_gunluk(v))[0], "açık")

    def test_yabanci_ve_eksik(self):
        v = ornek_c()
        for alan, yeni in (("makine", "x86_64"), ("sinif", "github-hosted"), ("taban", "eski"),
                           ("check", []), ("llvm", [[0, 1]]*7), ("llvm", [[True, 1]]*7)):
            s = c_gunluk(dict(v, **{alan: yeni}))
            self.assertEqual(c_son.karar("H0.1", s)[0], "ölçülmüyor")
        self.assertEqual(c_son.karar("H0.1", (c_gunluk(v)+"\n")*2)[0], "ölçülmüyor")
        t = dict(c_son.TABAN, sinif="github-hosted")
        self.assertEqual(c_son.oranlar(ornek_c(t), t)["H0.3"][2], 125)


class Tazelik(unittest.TestCase):
    def test_birlesme(self):
        """PR ucundaki kanıt, ağacı değiştirmeyen birleşmede geçerli kalır; ağacı değiştirende bayatlar."""
        with TemporaryDirectory() as td:
            def git(*a):
                return subprocess.check_output(["git", "-c", "user.name=t", "-c", "user.email=t@ornek.test",
                                                "-c", "commit.gpgsign=false", *a], cwd=td, text=True,
                                               stderr=subprocess.DEVNULL).strip()
            def yaz(ad, dal):
                git("switch", "-q", dal)
                (Path(td) / ad).write_text(ad)
                git("add", "-A")
                git("commit", "-qm", ad)
                return git("rev-parse", "HEAD")
            git("init", "-qb", "main")
            taban = yaz("a", "main") if git("commit", "-q", "--allow-empty", "-m", "ilk") == "" else ""
            git("branch", "pr")
            uc = yaz("b", "pr")
            git("switch", "-q", "main")
            git("merge", "-q", "--no-ff", "-m", "M1", "pr")
            with patch.object(durum, "degisenler", return_value=[]):
                self.assertEqual(durum.Yuzey(td).fark(uc), [])
                self.assertEqual(durum.Yuzey(td).fark(taban), ["b"])
                git("branch", "pr2")
                uc = yaz("c", "pr2")
                yaz("d", "main")
                git("merge", "-q", "--no-ff", "-m", "M2", "pr2")
                # main'e arada giren d, PR ucunda ölçülmedi.
                self.assertIn("d", durum.Yuzey(td).fark(uc))


class Dil(unittest.TestCase):
    def test_dokuz_bag(self):
        tanim = dil.oku(dil.TANIM)
        g = dil.satirlar("test/garanti/beklenen.tsv")
        i = dil.satirlar("test/inceleme/beklenen.tsv")
        bag, _, _ = dil.envanter(tanim, g, i)
        self.assertEqual(len(bag), 9)
        for ad, satir in bag.items():
            with self.subTest(ad=ad):
                # Beklenen tanıyı, kabul sonucunu veya panik çıkışını tek tek boz.
                kopya = deepcopy(i)
                kayit, = [x for x in kopya if x[0] == satir["inceleme"]]
                kayit[2] = "0"
                self.assertNotEqual(kopya, i)
                with self.assertRaisesRegex(ValueError, ad):
                    dil.envanter(tanim, g, kopya)
        with self.assertRaisesRegex(ValueError, "DRF"):
            dil.envanter(tanim, [s for s in g if s[1] != "D ref"], i)
        with self.assertRaisesRegex(ValueError, "cümlesi"):
            dil.envanter(tanim.replace("bir kez tüketilir.", "iki kez tüketilir."), g, i)
        # Tek olumlu örneği kaldır, cümlelerin karması aynı kalsın.
        ornek = next(m for m in dil.dilkural129.ORNEK.finditer(tanim) if m[1] is not None)
        with self.assertRaisesRegex(ValueError, "örnek"):
            dil.envanter(tanim[:ornek.start()] + tanim[ornek.end():], g, i)

    def test_sessiz_korpus(self):
        asil = dil.satirlar
        def bozuk(yol):
            satirlar = asil(yol)
            for s in satirlar:
                if s[:2] == ["ihlal", "D ref"]:
                    s[2] = "ACIK"
                if s[0] == "10/p40_bel_lineer_neg.kem":
                    s[1:3] = ["acik", "ret " + s[2]]
            return satirlar
        with patch.object(dil, "satirlar", bozuk):
            veri = dil.kaynak()
        for ad, ornek in (("DRF", "D ref"), ("lineer", "10/p40_bel_lineer_neg.kem")):
            self.assertIn(ornek, veri["baglar"][ad]["acik"])
            self.assertIn(ornek, dil.birlesik("H3.3", veri, {}))
        with self.assertRaises(ValueError):
            dil.aciklar(["# LOOP"])

    def test_g_durumu(self):
        s = ["- [ ] G1 (SESSİZ YANLIŞ)", "- [ ] G2 (YANLIŞ RET)",
             "- [~] G3 (VERİ YARIŞI)", "- [ ] G4 (yanlış kabul)",
             "- [x] (✓ D-1, kalan G3) G1 (SESSİZ YANLIŞ)", "- 2026 G5 SESSİZ YANLIŞ"]
        self.assertEqual([x.split()[0] for x in dil.sessiz(dil.aciklar(s))], ["G3", "G4"])
        self.assertEqual(len(dil.sessiz(dil.aciklar(s[:4]))), 3)

    def test_g_bicimleri(self):
        def ad(*s):
            return [x.split()[0] for x in dil.sessiz(dil.aciklar(s))]
        # Kalın yazılan kimlik (G747), SESSİZ varsayılan (G428) ve kayıp (G550), GÜVENLİK etiketi.
        self.assertEqual(ad("- [ ] **G1 [M] (sessiz yanlış, C sınırı):** x", "- [ ] G2 [S] (SESSİZ varsayılan, eski): x",
                            "- [ ] G3 [S] (karar bekliyor; SESSİZ kayıp, eski): x", "- [ ] **G4 [S] (GÜVENLİK):** x",
                            "- [ ] G5 [S] (GÜVENLİK, kitaplık): `dizi::al`", "- [~] (D-1) **G6** (Sessiz Yanlış)"),
                         ["G1", "G2", "G3", "G4", "G5", "G6"])
        # Sınıf etiketi olmayan "sessizce" ve yanlış ret H3.3'e girmez.
        self.assertEqual(ad("- [ ] G1 [karar]: literal sessizce kırpılır", "- [ ] G2 (YANLIŞ RET): x"), [])
        # Etiket girintili devam satırında da okunur; sonraki görevin metni karışmaz.
        self.assertEqual(ad("- [ ] G1 [M]: uzun", "  açıklama (SESSİZ YANLIŞ)", "- [ ] G2 [M]: temiz", "", "  GÜVENLİK"), ["G1"])
        # Kimliği okunamayan görev sessizce düşmez.
        self.assertEqual(ad("- [ ] G1 (YANLIŞ RET)", "- [ ] _G9_ (SESSİZ YANLIŞ)"), ["kimliksiz:2"])

    def test_g_celiskisi(self):
        # Kapanmış kimliğin altında aynı kimliğin açık satırı: biri bayat, hangisi olduğu bilinmiyor.
        acik = dil.aciklar(["- [x] (✓ D-1242) G287 [S] x", "- [ ] G287 [S] x", "- [ ] G1 (YANLIŞ RET)", "- [x] G1"])
        self.assertEqual(dil.sessiz(acik), ["G287 (hem kapalı hem açık yazılı)"])
        # Kapanan satırdan sonra yeniden açılan iş açık nedenini yazar.
        acik = dil.aciklar(["- [x] G2 x", "- [ ] G2 (yeniden açıldı; YANLIŞ KABUL) x"])
        self.assertEqual(dil.sessiz(acik), ["G2 (kural bağı gerekli)"])

    def test_loop_kayitlari(self):
        with (KOK / "LOOP.md").open(encoding="utf-8") as f:
            acik = dil.aciklar(f)
        self.assertNotIn("hem kapalı", " ".join(dil.sessiz(acik)))

    def test_taslak(self):
        tanim = ("## Açık dil kararları\n| D8e | 1.0 dışında |\n## 1.x uyumluluk sözü\n"
                 "1.x derleyicisinde de derlenir. Tanımlı sonuçlar ve yan etkiler korunur.")
        surum = "1.x'te de derlenecek"
        self.assertFalse(dil.uyum(tanim, surum, {}))
        self.assertTrue(dil.uyum(tanim, surum+" taslak", {}))
        self.assertTrue(dil.uyum(tanim.replace("1.0 dışında", "belirsiz"), surum, {}))
        self.assertIn("G62", dil.uyum(tanim, surum, {"G62": ""}))

    def test_sozcukler(self):
        self.assertEqual(len(dil.ESKI), 41)
        self.assertEqual(dil.sozcuk_farki(), "46 sözcük, eski sayımın kaçırdıkları "
                         "genel, küresel, satıriçi_asm, çeşit, çıplak")
        with patch.object(dil, "anahtarlar", return_value=[("uydurma", "BOŞ")]):
            with self.assertRaisesRegex(ValueError, "dizini"):
                dil.sozcuk_farki()

    def test_hiz(self):
        kaynak = dil.oku(KOK/"CLAUDE.md")
        self.assertTrue(dil.hiz(kaynak))
        for once in ("D-780", "varsayılan açık", "arka plan GC'si", "--tahliye-yok"):
            self.assertFalse(dil.hiz(kaynak.replace(once, "XXX")))


# Atlama bildirimi sanılabilecek, ama başka bir şeyi anlatan çıktı satırları ve nedenleri.
ATLAMA_DEGIL = {
    ("otomasyon/bringup/gate_linux.sh", "x86 hedefi yok"): "çağıranın bilerek verdiği '-' seçeneği",
    ("otomasyon/evren/kalibrasyon2.py", "değerlendirilecek kod yok"): "boş model yanıtı, kapı değil",
    ("test/artimli_harness.sh", "ATLANDI $atl"): "önbellekten alınan birim sayısı",
    ("test/lean_sorry_harness.sh", "lake yoksa açıkça"): "başka kapının davranışını anlatan açıklama",
    ("tests/drivers/tarayici/teslim.py", 's.count("ATLANDI")'): "atlama sayacının kendisi",
    ("tests/qemu/masa141.py", "Normal kullanıcıda tarih satırı"): "sınanan arayüz davranışı",
    ("tools/kemgu_artimli.py", "ATLANDI {ad}"): "önbellekten alınan birim",
}


def bicimsiz_atlama(yol, metin):
    """Atlamadan söz eden ama tek biçime uymayan çıktı satırları."""
    for no, s in enumerate(metin.splitlines(), 1):
        if (s.lstrip().startswith(("#", "//")) or not re.search(r"\b(?:echo|print|printf|puts|SystemExit)\b", s)
                or not re.search(r"atland[ıi]|ATLANDI|atlanıyor|ATLANIYOR|skipped", s)
                or any(yol == y and parca in s for y, parca in ATLAMA_DEGIL)):
            continue
        # f-dizgisinin süslü parçası koşunca düz metin olur.
        duz = re.sub(r"\{[^{}]*\}", "x", s)
        if not re.search(r"""["']\s*ATLANDI \([^()\n]+\): \S""", duz):
            yield f"{yol}:{no}"


class Gunluk(unittest.TestCase):
    """Kırmızı; çıkış kodundan, make'in hata satırından ve 🔴 işaretinden okunur. Sözcükten okunmaz."""

    def hukum(self, *satirlar, kod=0):
        return kanit.hata(kanit.Kanit("2026-12-31", "a"*40, "g", "\n".join(satirlar), kod))

    def test_yesil_sozcukler(self):
        # Hepsi yeşil biten takımın (5680990ec) kendi günlüğünden.
        for s in ("MODUL CIFTI OK: 1027 program (atlandi 235, bolundu 531, bolunmez 261), 1 olcum, 0 hata",
                  "  ✅ değişiklik yok: DERLENDI [] · ATLANDI 4 · çıkış 0", "kirmizi yok 0/1 rc=7 atlama=False 0.1s",
                  "[24] UST BELLEK ATLANDI (RAM <= 3 GiB)", "Normal kullanıcıda tarih satırı atlandı",
                  "test_hata (__main__.Deney.test_hata) ... ok", "ABI hata: 24 satır", "hata[T001]: beklenen ret",
                  "Kesinti, kırmızı, bağımsız iş, atlama ve tekrar OK", "*** kapanış ***", "OK"):
            with self.subTest(s=s):
                self.assertEqual(self.hukum(s), "")

    def test_gercek_kirmizi(self):
        for s in ("make: *** [Makefile:2431: calistir_arm_smp] Error 1",
                  "make[1]: *** [tests/drivers/mk/300-adil.mk:10: calistir_adil300] Error 1",
                  "mingw32-make[2]: *** [x.mk:1: y] Hata 127", "make: *** No rule to make target 'x'.  Stop.",
                  "  🔴 calistir_arm_smp rc=2"):
            with self.subTest(s=s):
                self.assertIn("kırmızı", self.hukum("önce", s, "sonra"))
        self.assertIn("çıkış kodu 2", self.hukum("OK", kod=2))
        self.assertTrue(self.hukum(""))

    def test_atlama(self):
        for s in ("ATLANDI (QEMU yok): ARM SMP matrisi", "  ATLANDI (lake yok): lean_tam", "OK (skipped=1)",
                  "OK (expected failures=2, skipped=3)"):
            with self.subTest(s=s):
                self.assertIn("atlama", self.hukum("önce", s, "sonra"))

    def test_kaynaktaki_bicim(self):
        for kotu in ('echo "QEMU yok — SMP testi atlandi.";', "print('ATLANDI (nc yok)')", "print('ATLANDI: opt yok')",
                     'echo "  ⚠ qtest: $QEMU YOK — kapı ATLANDI (CI)"'):
            self.assertEqual(list(bicimsiz_atlama("a.sh", kotu)), ["a.sh:1"], kotu)
        self.assertFalse(list(bicimsiz_atlama("a.py", """print(f"ATLANDI ({', '.join(eksik)} yok): Pi 4")""")))
        sorun, kullanilan = [], set()
        for yol in dis.git("ls-files", "Makefile", "*.mk", "*.sh", "*.py", "*.c").splitlines():
            if yol.startswith(("tests/kabul15", "tests/kabul161/")):
                continue    # ölçerin kendi bozuk örnekleri
            metin = (KOK / yol).read_text(encoding="utf-8")
            kullanilan.update(k for k in ATLAMA_DEGIL if k[0] == yol and k[1] in metin)
            sorun += bicimsiz_atlama(yol, metin)
        self.assertEqual(sorun, [])
        self.assertEqual(kullanilan, set(ATLAMA_DEGIL), "bayat ATLAMA_DEGIL satırı")


class Dis(unittest.TestCase):
    def setUp(self):
        self.w = dict(id="H1.14", tarih=str(date.today()), commit="a"*40,
                      kanal="windows-tohum", kaynak="123/1", sonuc="geçti")
        self.l = dict(self.w, kanal="linux-tohum", kaynak="123/2")

    def test_iki_ci(self):
        def kod(*satirlar):
            return dis.kayitlar(satirlar)["H1.14"].kod
        self.assertEqual(kod(self.w, self.l), 0)
        self.assertEqual(kod(self.l), 1)
        self.assertEqual(kod(self.w, dict(self.l, commit="b"*40)), 1)
        self.assertEqual(kod(self.w, dict(self.l, sonuc="kaldı")), 1)
        for bozuk in (self.w, dict(self.l, kaynak="123/1"), dict(self.l, kaynak="sözlü"),
                      dict(self.l, kanal="linux"), dict(self.l, tarih="2999-01-01")):
            with self.assertRaises(ValueError):
                kod(self.w, bozuk)

    def test_etiket(self):
        etiket = dict(self.w, id="H1.11", kanal="etiket", kaynak="c-kahin-son",
                      commit=c_son.TABAN["derleyici"])
        with patch.object(dis, "git", return_value=etiket["commit"]):
            self.assertEqual(dis.kayitlar([etiket])["H1.11"].kod, 0)
            with self.assertRaises(ValueError):
                dis.kayitlar([dict(etiket, kaynak="main")])
        with patch.object(dis, "git", return_value="a"*40):
            self.assertEqual(dis.kayitlar([etiket])["H1.11"].kod, 1)

    def test_birlesme_araligi(self):
        dizi = [dict(self.w, id="H5.11", kanal="main-otomatik-G6", commit=str(n)*40,
                     kaynak=f"otomatik.log:{n}") for n in range(1, 4)]
        gecmis = [s["commit"] for s in dizi[::-1]]
        self.assertFalse(dis.birlesmeler(dizi, gecmis))
        self.assertTrue(dis.birlesmeler(dizi[::2], gecmis))
        self.assertTrue(dis.birlesmeler(dizi[:-1], gecmis))
        self.assertTrue(dis.birlesmeler(dizi[1:], gecmis))
        dizi[1]["sonuc"] = "kaldı"
        self.assertTrue(dis.birlesmeler(dizi, gecmis))

    def test_fiziksel(self):
        liste = durum.olcutler(durum.DIZIN/"olcut.tsv")
        yuzey = Mock()
        yuzey.bayat.return_value = ""
        def dene(k):
            return durum.degerlendir(liste["H8.3"], {}, {}, {"H8.3": k}, yuzey)["durum"]
        iz = durum.Kanit(self.w["tarih"], self.w["commit"], "donanim.log:5",
                         "PXE=KABUK_HAZIR USB=KABUK_HAZIR", 0)
        self.assertEqual(dene(iz), "karşılandı")
        self.assertEqual(dene(replace(iz, kaynak="donanim.log")), "açık")
        self.assertEqual(dene(replace(iz, gunluk="PXE=KABUK_HAZIR")), "açık")
        for ad in dis.BEKLENEN:
            s = durum.degerlendir(liste[ad], {}, {}, {}, yuzey)
            self.assertEqual((s["durum"], s["neden"]), ("ölçülmüyor", dis.BEKLENEN[ad]))


def tek_derleyici():
    # Bağımsız belge denetimi ikili gerektirmez. H1.6 için iki özet de şart.
    son = ".exe" if sys.platform == "win32" else ""
    yollar = [KOK / "build" / (ad + son) for ad in ("kemgu", "codegen")]
    if all(p.is_file() and p.stat().st_size for p in yollar):
        a, b = [hashlib.sha256(p.read_bytes()).hexdigest() for p in yollar]
        if a == b:
            print(f"DERLEYICI build/kemgu=build/codegen sha256={a}")


class Takim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gerekli = set()
        cls.tarifler = durum.kapilar(tumu=cls.gerekli)
        cls.head = dis.git("rev-parse", "HEAD")
        cls.bugun = str(date.today())
        cls.g6 = durum.Kanit(cls.bugun, cls.head, "deney.log:1", "G6-tam", 0)

    def ornek(self):
        gunluk = {ad: "OK" for ad in self.gerekli}
        gunluk.update(
            calistir_derleme_olcum=c_gunluk(ornek_c()) + (
                "\nölçek --llvm 20000/5000: 4.50 (tavan 4.5; 4.5/1 sn CPU)"
                "\nölçek --check 20000/5000: 4.49 (tavan 4.5; 4.49/1 sn CPU)"
                "\nkabuk --llvm rss_kib 156250 (tohum 111222)"),
            calistir_tohum_prova="Sabit nokta GEÇTİ: src yok, örnek\nDepo tohumları GEÇTİ: örnek",
            calistir_codegen_bootstrap="=== kendini derleme sabit noktası: 9999 IR satırı birebir, örnek ===",
            calistir_kabul155="KABUL156 OK\nSABOTAJ156 OK 22\nKABUL155 OK\nDERLEYICI build/kemgu=build/codegen sha256="+"a"*64,
            calistir_anahtar_kelime_kapisi="=== anahtar kelime kapısı: 46 sözcüğün tamamı gramerde geçiyor ===")
        return gunluk

    def test_sabotaj_kaniti(self):
        s = self.ornek()["calistir_kabul155"]
        m = {"kapi": "calistir_kabul155"}
        self.assertTrue(kanit.dogrula(m, s))
        self.assertFalse(kanit.dogrula(m, s.replace("SABOTAJ156 OK 22", "SABOTAJ156 OK 1")))

    def test_cli(self):
        gunluk = self.ornek()
        self.assertTrue(any(k.startswith("dalga") for k in gunluk))
        with TemporaryDirectory() as td:
            yol = Path(td) / "takim.txt"
            s = f"commit={self.head} tarih={self.bugun}\n"
            s += "".join(f"KAPI {ad} rc=0\n{gunluk[ad]}\n" for ad in sorted(gunluk))
            yol.write_text(s, encoding="utf-8", newline="")
            cikti = subprocess.check_output([sys.executable, "-B", "-X", "utf8",
                                            durum.__file__, "--takim", yol, "--json"], cwd=KOK)
            rapor = json.loads(cikti)
            self.assertEqual(len(rapor), 58)
            kapanan = {m["id"] for m in rapor if m["durum"] == "karşılandı" and m["tur"] == "otomatik"}
            self.assertEqual(kapanan, {"H0.1", "H0.2", "H0.3", "H0.4", "H0.5", "H0.6",
                                       "H1.1", "H1.2", "H1.12", "H1.13", "H2.2", "H8.8"})
            kayit = kanit.takim(yol)
        self.assertEqual(set(kayit), self.gerekli)
        self.assertEqual(kanit.tum_takim(self.gerekli, kayit, self.g6), "")
        self.assertTrue(kanit.tum_takim(self.gerekli, kayit, replace(self.g6, commit="0"*40)))
        ad = next(k for k in kayit if k.startswith("dalga"))
        once = kayit.pop(ad)
        self.assertIn("eksik", kanit.tum_takim(self.gerekli, kayit, self.g6))
        for kotu in (replace(once, kod=1), replace(once, gunluk="ATLANDI (QEMU yok): x"), replace(once, gunluk="")):
            kayit[ad] = kotu
            self.assertIn(ad, kanit.tum_takim(self.gerekli, kayit, self.g6))
        kayit[ad] = once
        kayit["calistir_kabul155"] = replace(once, gunluk="KABUL156 OK\nSABOTAJ156 OK 22\nKABUL155 OK")
        self.assertIn("derleyici", kanit.tum_takim(self.gerekli, kayit, self.g6))

    def test_dil_ortak_kanit(self):
        # Kaynaklardaki açıklar kapanmış varsayımı yalnız bu bellek içi sınamadadır.
        veri = dict(dil.kaynak(), acik=[], uyum="")
        say = Counter(s[0] for s in dil.satirlar("test/garanti/beklenen.tsv"))
        a, b, c = [say[k] for k in ("ihlal", "modul", "gecerli")]
        n = sum(len(xs) for xs in dil.dilkural129.oku(dil.oku(dil.TANIM)).values())
        metinler = {
            "calistir_dil_tanimi": f"Dil tanımı geçti. {veri['kural']} kural, {n} doğrulama.\n"
                                   "Kural korpusu geçti. 137 çift, 278 tam hüküm.",
            "calistir_inceleme": veri["inceleme"],
            "calistir_garanti": f"GARANTI OK: {a+b+c} program ({a} ihlal, {b} modul, {c} gecerli), "
                                "25531 sargili, 0 bilinen acik, 0 hata",
            "calistir_dilkural129": f"{veri['kural']} DT, {veri['cumle']} cümle, 1 taban boşluğu\n1 örnek, 1.00 sn",
            "calistir_kabul155": "KABUL156 OK\nSABOTAJ156 OK 22\nKABUL155 OK",
            "calistir_kural156": f"KURAL156 OK {len(dil.BAGLAR)}",
        }
        kayit = {k: replace(self.g6, gunluk=s) for k, s in metinler.items()}
        for ad in ("H2.3", "H3.2", "H3.3"):
            self.assertEqual(dil.birlesik(ad, veri, kayit), "")
            self.assertIn("G386", dil.birlesik(ad, dict(veri, acik=["G386"]), kayit))
            self.assertEqual("calistir_kural156" in dil.kapilar(ad), ad == "H3.2")
            for k in dil.kapilar(ad):
                self.assertTrue(dil.birlesik(ad, veri, dict(kayit, **{k: replace(kayit[k], kod=1)})))
            self.assertTrue(dil.birlesik(ad, veri, dict(kayit, calistir_inceleme=self.g6)))


if __name__ == "__main__":
    if not unittest.main(verbosity=2, exit=False).result.wasSuccessful():
        raise SystemExit(1)
    tek_derleyici()
    print("KABUL156 OK")
