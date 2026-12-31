"""Küçük bir yerel paketle kurucunun gerçek dosya işlemlerini sına."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

KOK = Path(__file__).resolve().parents[2]
ARACLAR = KOK / "tools/surum"


def paket(dizin, surum):
    for ad in ("bin", "runtime"):
        (dizin / ad).mkdir(parents=True)
    for ad in ("kur.sh", "kemgu"):
        shutil.copy(ARACLAR / ad, dizin / ad)
    (dizin / "bin/kemgu").write_bytes(b"#!/bin/sh\nexit 1\n")
    (dizin / "bin/kemgu").chmod(0o755)
    (dizin / "runtime/kdl_runtime.o").write_bytes(b"nesne")
    (dizin / "SURUM").write_bytes((surum + "\n").encode())
    (dizin / "SHA256SUMS").write_bytes("".join(
        f"{hashlib.sha256(y.read_bytes()).hexdigest()}  {y.relative_to(dizin)}\n"
        for y in sorted(dizin.rglob("*")) if y.is_file()).encode())
    return dizin


def olcum(kaynak, kod):
    # Yalnız geçici kopya değişir. Paketin doğrulanan kur.sh üyesi aynı kalır.
    betik = (kaynak / "kur.sh").read_bytes()
    yer = b"import sys\n"
    if betik.count(yer) != 1:
        raise ValueError("Kurucuya ölçüm eklenemedi")
    yol = kaynak / "olcum.sh"
    yol.write_bytes(betik.replace(yer, yer + kod.encode() + b"\n"))
    return yol


class Kurucu(unittest.TestCase):
    kabuk = "/bin/dash"

    def setUp(self):
        gecici = tempfile.TemporaryDirectory(dir=KOK / "build", prefix="onar149-")
        self.addCleanup(gecici.cleanup)
        self.ev = Path(gecici.name)
        self.a = paket(self.ev / "ilk", "1.0.0-aday2")
        self.b = paket(self.ev / "son", "1.0.0-aday10")
        self.hedef = self.ev / "Şu hedef"
        self.giris = self.hedef / "kemgu"
        self.ortam = dict(HOME=str(self.ev), TMPDIR=str(self.ev), PATH=os.defpath,
                          LC_ALL="C.UTF-8")

    def kos(self, *komut, hata=None, kod=0, ortam=None, dizin=None):
        p = subprocess.run(komut, cwd=dizin or self.ev, env=self.ortam | (ortam or {}),
                           capture_output=True, timeout=15, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, kod if hata is None else 1, p)
        if hata is not None:
            self.assertEqual(len(p.stderr.splitlines()), 1, p)
            self.assertIn(hata, p.stderr, p)
            self.assertNotIn("Errno", p.stderr)
        return p

    def kur(self, kaynak=None, *, kaldir=False, hedef=None, betik="kur.sh", **ek):
        return self.kos(self.kabuk, (kaynak or self.a) / betik, "--hedef", hedef or self.hedef,
                        *(["--kaldir"] if kaldir else []), **ek)

    def test_a1_salt_okunur(self):
        self.kur()
        alt = self.giris.resolve().parent / "runtime"
        alt.chmod(0o555)
        try:
            p = self.kos(self.kabuk, self.a / "kur.sh", "--hedef", self.hedef,
                         "--kaldir", kod=1)
            self.assertEqual(len(p.stderr.splitlines()), 1)
            self.assertFalse(alt.exists(), "Sürüm silinmeden önce taşınmadı")
        finally:
            kalan, = self.hedef.rglob("runtime")
            kalan.chmod(0o755)
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())
        self.kur()
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_a2_bozuk(self):
        (self.a / "SURUM").write_bytes(b"bozuk")
        self.kur(hata="Sağlama hatası")
        self.assertFalse(self.hedef.exists())

    def hazir(self):
        olcum(self.a, """
asil = os.rename
def kes(*a, **kw):
    asil(*a, **kw)
    os._exit(73)
os.rename = kes
""")
        self.kur(betik="olcum.sh", kod=73)
        self.assertFalse(self.giris.is_symlink())
        (surum,) = self.hedef.glob(".kemgu-*/SURUM")
        return surum

    def test_a3_yeniden_kopyalama(self):
        surum = self.hazir()
        olcum(self.a, """
import shutil
shutil.copyfile = lambda *a, **kw: os._exit(74)
""")
        self.kur(betik="olcum.sh")
        self.assertTrue(surum.samefile(self.giris.resolve().parent / "SURUM"))
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_a3_yeniden_dogrula(self):
        surum = self.hazir()
        surum.write_bytes(b"bozuk")
        self.kur(hata="Sağlama hatası")
        self.assertFalse(self.giris.is_symlink())
        self.assertEqual(surum.read_bytes(), b"bozuk")

    def test_a1_kopya(self):
        self.kur()
        olcum(self.b, """
asil = shutil.copyfile
def yarida(*a):
    asil(*a)
    if a[0].name == "SURUM":
        os._exit(73)
shutil.copyfile = yarida
""")
        self.kur(self.b, betik="olcum.sh", kod=73)
        self.assertEqual(self.kos(self.giris, "surum").stdout, "1.0.0-aday2\n")
        self.kur(self.b)
        self.assertEqual(self.kos(self.giris, "surum").stdout, "1.0.0-aday10\n")
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_a3_etkin_degisti(self):
        self.kur()
        eski = self.giris.resolve()
        olcum(self.b, """
def kes(*a, **kw):
    os._exit(73)
os.replace = kes
""")
        self.kur(self.b, betik="olcum.sh", kod=73)
        uye = eski.parent / "bin/kemgu"
        asil = uye.read_bytes()
        uye.write_bytes(b"yerel")
        self.kur(self.b, hata="Sağlama hatası")
        self.assertEqual(self.giris.resolve(), eski)
        self.assertEqual(uye.read_bytes(), b"yerel")
        uye.write_bytes(asil)
        self.kur(self.b)
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_a3_kayitsiz_hazir(self):
        surum = self.hazir()
        # Önceki biçimde hazır -y dizini var, işlem kaydı yok.
        islem, = self.hedef.glob(".kemgu-islem-*")
        islem.rmdir()
        self.kur()
        self.assertEqual(self.giris.resolve().parent, surum.parent)
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_a4_notu_geri_tasi(self):
        self.kur()
        notum = self.giris.resolve().parent / "notum"
        notum.write_bytes(b"koru")
        olcum(self.b, """
asil = os.rename
def kes(kaynak, hedef):
    asil(kaynak, hedef)
    if kaynak.name == "sil":
        os._exit(73)
os.rename = kes
""")
        self.kur(self.b, betik="olcum.sh", kod=73)
        self.kur(self.b)
        self.kur(kaldir=True)
        self.assertEqual(notum.read_bytes(), b"koru")
        self.assertEqual(list(self.hedef.iterdir()), [notum.parent])

    def test_a4_kullanici(self):
        self.kur()
        eski = self.giris.resolve().parent
        notum = eski / "bin/notum"
        notum.write_bytes(b"koru")
        self.kur(self.b)
        self.assertEqual(notum.read_bytes(), b"koru")
        self.kur(hata="taşıyın")
        self.assertEqual(notum.read_bytes(), b"koru")
        self.assertEqual(self.giris.resolve().parent.joinpath("SURUM").read_bytes(), b"1.0.0-aday10\n")
        eski.rename(self.ev / "yedek")
        self.kur()
        self.assertEqual((self.ev / "yedek/bin/notum").read_bytes(), b"koru")
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_b5_kilit(self):
        self.kilit(False)

    def test_b5_yeni_dizin(self):
        self.kilit(True)

    def kilit(self, degistir):
        # Bekleyen süreç aynı dizini açtı. Kilidi kaldırma bitince alabilsin.
        import select
        self.kur()
        oku, yaz = os.pipe()
        self.addCleanup(os.close, oku)
        self.addCleanup(os.close, yaz)
        betik = olcum(self.b, f"""
import fcntl
asil = fcntl.flock
def bekle(*a):
    if a[1] == fcntl.LOCK_EX:
        print("açıldı", flush=True)
        os.read({oku}, 1)
    return asil(*a)
fcntl.flock = bekle
""")
        with subprocess.Popen([self.kabuk, betik, "--hedef", self.hedef], env=self.ortam,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(oku,)) as p:
            try:
                self.assertTrue(select.select([p.stdout], [], [], 10)[0])
                self.assertEqual(p.stdout.readline(), "açıldı\n".encode())
                self.kur(kaldir=True)
                self.assertFalse(self.hedef.exists())
                if degistir:
                    self.kur()
                os.write(yaz, b"12")
                cikti, hata = p.communicate(timeout=10)
                self.assertEqual(cikti.count("açıldı".encode()), 1, (cikti, hata))
                self.assertEqual(p.returncode, 0, hata)
            finally:
                if p.poll() is None:
                    p.kill()
        self.assertEqual(self.kos(self.giris, "surum").stdout, "1.0.0-aday10\n")
        self.kur(kaldir=True)
        self.assertFalse(self.hedef.exists())

    def test_c6_ust(self):
        (self.ev / "gerçek/alt").mkdir(parents=True)
        (self.ev / "bağ").symlink_to("gerçek")
        self.kur(hedef="bağ/alt/..", hata="..")
        self.assertFalse((self.ev / "gerçek/kemgu").exists())
        self.assertIn(str(self.ev / "gerçek/hedef"), self.kur(hedef="bağ/hedef").stdout)
        self.kur(hedef="bağ", hata="simgesel bağ")

    def test_c7_ortam(self):
        (self.ev / "sitecustomize.py").write_bytes(b"import os\nos._exit(75)\n")
        self.ortam["PYTHONPATH"] = str(self.ev)
        self.kur()
        self.assertEqual(self.kos(self.giris, "surum").stdout, "1.0.0-aday2\n")
        self.kur(kaldir=True)

    def test_c7_tani(self):
        with self.subTest("tire"):
            self.kur(hedef="-hedef", hata="Hedef")
        with self.subTest("yok"):
            self.kur(kaldir=True, hata="Kurulum bulunamadı")
        with self.subTest("çıktı"):
            self.kos(self.a / "kemgu", "derle", self.a / "SURUM", "-o", self.ev, hata="dizin")
        with self.subTest("kodlama"):
            (self.a / "SHA256SUMS").write_bytes(b"\xff")
            self.kur(hata="UTF-8")
            self.assertFalse(self.hedef.exists())

    def test_c8_qemu(self):
        arac = self.ev / "araç"
        arac.mkdir()
        betik = self.a / "qemu.sh"
        shutil.copy(ARACLAR / "qemu.sh", betik)
        bag = self.ev / "başlat"
        bag.symlink_to("ilk/qemu.sh")
        self.ortam.update(PATH=str(arac), CDPATH=str(self.ev))
        for mim, paket_adi in (("aarch64", "arm"), ("x86_64", "x86")):
            with self.subTest(eksik=mim):
                self.kos(self.kabuk, betik, mim, hata="qemu-system-" + paket_adi + " paketi")
            sahte = arac / ("qemu-system-" + mim)
            sahte.write_bytes(b'#!/bin/sh\npwd -P\n')
            sahte.chmod(0o755)
        (arac / "realpath").symlink_to(shutil.which("realpath"))
        for yol, dizin in [("qemu.sh", self.a), (bag, Path("/")), ("ilk/qemu.sh", self.ev)]:
            with self.subTest(yol=yol):
                p = self.kos(self.kabuk, yol, "arm64", dizin=dizin)
                self.assertEqual(p.stdout, str(self.a) + "\n")
        with self.subTest("fazla"):
            self.assertIn("Kullanım", self.kos(self.kabuk, betik, "aarch64", "fazla", kod=2).stderr)
        with self.subTest("ovmf"):
            betik.write_bytes(betik.read_bytes().replace(b"/usr/share/OVMF", b"./eksik"))
            self.kos(self.kabuk, betik, "x86_64", hata="ovmf paketi")

    def test_c9_donus(self):
        self.kur()
        self.assertEqual(self.kur(self.b).stderr, "")
        self.assertEqual(self.kur(self.b).stderr, "")
        uyari = self.kur().stderr
        self.assertEqual(len(uyari.splitlines()), 1)
        for parca in ("Uyarı", "1.0.0-aday10", "1.0.0-aday2"):
            self.assertIn(parca, uyari)
        self.assertEqual(self.kos(self.giris, "surum").stdout, "1.0.0-aday2\n")

    def test_d10_kesintiler(self):
        # Önce gerçek işlem sırasını çıkar. Her başarılı adımın hemen ardından
        # ayrı süreçte çık. finally ve TemporaryDirectory temizliği çalışmasın.
        for islem in ("kur", "güncelle", "kaldır"):
            kayit = self.ev / "adımlar"
            kaynak = self.b if islem == "güncelle" else self.a
            olcum(kaynak, """
sira = 0
def izle(ad):
    asil = getattr(os, ad)
    def adim(*a, **kw):
        global sira
        sonuc = asil(*a, **kw)
        sira += 1
        with open(os.environ["KAYIT"], "a", encoding="utf-8") as f:
            adim = os.path.basename(a[0])
            print(ad, ".kur-" if adim.startswith(".kur-") else adim, file=f)
        if sira == int(os.environ["KES"]):
            os._exit(73)
        return sonuc
    setattr(os, ad, adim)
for ad in ("rename", "replace", "unlink", "remove", "rmdir"):
    izle(ad)
""")

            def dene(n):
                if islem != "kur":
                    self.kur()
                kayit.write_bytes(b"")
                self.kur(kaynak, kaldir=islem == "kaldır", betik="olcum.sh", kod=73 if n else 0,
                         ortam={"KAYIT": str(kayit), "KES": str(n)})
                return kayit.read_text(encoding="utf-8").splitlines()

            adimlar = dene(0)
            if islem != "kaldır":
                self.kur(kaldir=True)
            self.assertFalse(self.hedef.exists())
            with self.subTest(islem=islem, denetim="taşıma"):
                self.assertTrue(any(s.startswith(("rename ", "replace ")) for s in adimlar), adimlar)
            if islem != "kur":
                self.assertTrue(any(s.endswith(" SHA256SUMS") for s in adimlar), adimlar)
            for n, adim in enumerate(adimlar, 1):
                for once_kaldir in (False, True):
                    with self.subTest(islem=islem, n=n, adim=adim, once_kaldir=once_kaldir):
                        self.assertEqual(dene(n), adimlar[:n])
                        if once_kaldir:
                            if self.hedef.exists():
                                self.kur(kaldir=True)
                            else:
                                self.kur(kaldir=True, hata="Kurulum bulunamadı")
                            self.assertFalse(self.hedef.exists())
                        self.kur(kaynak)
                        self.assertEqual(self.kos(self.giris, "surum").stdout.encode(),
                                         (kaynak / "SURUM").read_bytes())
                        self.assertEqual(set(self.hedef.iterdir()), {self.giris, self.giris.resolve().parent})
                        self.kur(kaldir=True)
                        self.assertFalse(self.hedef.exists())
                    # Başarısız bir alt ölçüm sonraki örneğin başlangıcını değiştirmesin.
                    if self.hedef.exists():
                        shutil.rmtree(self.hedef)
            print(self.kabuk, islem, len(adimlar), "kesinti noktası × 2 sıra", flush=True)


class Bash(Kurucu):
    kabuk = "/bin/bash"


if __name__ == "__main__":
    unittest.main(verbosity=2)
