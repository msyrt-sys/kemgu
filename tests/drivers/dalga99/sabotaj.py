"""Biçim sınaması, bayt sayısına dönüşü tam beklenen çıkışla yakalamalı."""
from pathlib import Path
import shutil
import subprocess
import tempfile

KOK = Path(__file__).resolve().parents[3]
SINAMA = Path("tests/drivers/dalga99/bicim_test.kem")
KAYNAK = Path("drivers/uygulama/bicim.kem")


def dogrula(dizin):
    return subprocess.run(
        ["bash", "otomasyon/chatgpt/dogrula.sh", SINAMA.as_posix()],
        cwd=dizin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )


def main():
    # Çalışma ağacını değiştirme. İki koşum da aynı kaynak kopyasında, ayrı ikililerle.
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="bicim99-") as gecici:
        kok = Path(gecici)
        for yol in (KAYNAK, SINAMA, "drivers/uygulama/kayan.kem", "drivers/ortak/utf8.kem",
                    "drivers/ortak/bayt.kem", "otomasyon/chatgpt/dogrula.sh",
                    "build/kdl_runtime.o", "build/kdl_runtime_mmio.o",
                    "build/kemgu.exe" if (KOK / "build/kemgu.exe").is_file() else "build/kemgu"):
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


if __name__ == "__main__":
    main()
