"""Geçici kopyalarda bayt sayımına dönünce iki hizalama sınaması da hatayı görmeli."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

EK = ".exe" if os.name == "nt" else ""
KOK = Path(__file__).resolve().parents[3]
# Windows CreateProcess çıplak "bash"te önce System32'deki WSL'i bulur; PATH sırası (MSYS2) geçerli olsun.
BASH = shutil.which("bash") or "bash"
SINAMA = Path("tests/drivers/dalga99/bicim_test.kem")
KAYNAK = Path("drivers/uygulama/bicim.kem")


def dogrula(dizin):
    return subprocess.run(
        [BASH, "otomasyon/chatgpt/dogrula.sh", SINAMA.as_posix()],
        cwd=dizin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )


def bicim_sabotaji():
    # Çalışma ağacını değiştirme. İki koşum da aynı kaynak kopyasında, ayrı ikililerle.
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="bicim99-") as gecici:
        kok = Path(gecici)
        for yol in (KAYNAK, SINAMA, "drivers/uygulama/kayan.kem", "drivers/ortak/utf8.kem",
                    "drivers/ortak/bayt.kem", "otomasyon/chatgpt/dogrula.sh",
                    "build/kdl_runtime.o", "build/kdl_runtime_mmio.o",
                    "build/kemgu" + EK):
            (kok / yol).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(KOK / yol, kok / yol)
        ilk = dogrula(kok)
        if ilk.returncode or f"CHATGPT_DOGRULA OK {SINAMA.as_posix()}" not in ilk.stdout.splitlines():
            raise SystemExit(f"Sağlam kopya geçmedi\n{ilk.stdout}")
        p = kok / KAYNAK
        metin = p.read_text(encoding="utf-8")
        kural = "n-dizi_boyut(utf8_coz(s))"
        if metin.count(kural) != 1:
            raise SystemExit("Tek bir dolgu hesabı bekleniyordu")
        p.write_text(metin.replace(kural, "n-metin_uzunluk(s)"), encoding="utf-8")
        son = dogrula(kok)
        beklenen = [f"HATA[çalıştır] {SINAMA.as_posix()} exit=2", "> İş"]
        if son.returncode != 1 or son.stdout.splitlines() != beklenen:
            raise SystemExit(f"Beklenen hizalama farkı görülmedi\n{son.stdout}")
        print("B99-01 OK · sağlam 0, bayt sayımı 2 · üç boşluk yerine bir")


def panel_ciktisi(metin):
    # dogrula.sh başarıda stdout'u saklar. Burada hücre metinlerini de karşılaştır.
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="panel99-") as tmp:
        p = Path(tmp) / "panel.kem"
        p.write_text(metin, encoding="utf-8")
        derleyici = KOK / ("build/kemgu" + EK)
        subprocess.run([derleyici, "--check", p], cwd=KOK, check=True)
        ll = p.with_suffix(".ll")
        with ll.open("wb") as cikti:
            subprocess.run([derleyici, "--llvm", p], cwd=KOK, stdout=cikti, check=True)
        ikili = p.with_suffix(".ikili" + EK)
        subprocess.run(["clang", "-x", "ir", ll, "-x", "none", "build/kdl_runtime.o",
                        "build/kdl_runtime_mmio.o", "-o", ikili], cwd=KOK, check=True)
        return subprocess.check_output([ikili], encoding="utf-8", timeout=10).splitlines()


def panel_sabotaji():
    # Kullanıcı ELF'inin sistem çağrıları konakta yok. Paneli kaynaktan aynen al.
    s = (KOK / "test/kullanici/dosyalar.kem").read_text(encoding="utf-8")
    tanim = s[s.index("yapı GeGirdi"):s.index("işlev ge_kes(")]
    govde = s[s.index("işlev ge_panel("):s.index("işlev ge_iki_ciz(")]
    sablon = Path(__file__).with_name("panel.kem.in").read_text(encoding="utf-8")
    metin = sablon.replace("// PANEL_KAYNAGI", tanim + govde)
    kural = "metin_uzunluk(s)>gen ve dizi_boyut(utf8_coz(s))>gen"
    if metin.count(kural) != 1:
        raise SystemExit("Tek bir panel genişliği hesabı bekleniyordu")
    ilk = panel_ciktisi(metin)
    if ilk != ["/ev/İşlerim", "ağaç.txt  3", "…/İşlerim", "[uzun ad]", "[uzun yol]", "abc"]:
        raise SystemExit(f"Panel metinleri yanlış {ilk!r}")
    son = panel_ciktisi(metin.replace(kural, "metin_uzunluk(s)>gen"))
    if son != ["[uzun yol]", "[uzun ad]", "[uzun yol]", "[uzun ad]", "[uzun yol]", "abc"]:
        raise SystemExit(f"Beklenen panel farkı görülmedi {son!r}")
    print("B99-02 OK · altı hücre metni, bayt sayımında üç yanlış kısaltma")


if __name__ == "__main__":
    bicim_sabotaji()
    panel_sabotaji()
