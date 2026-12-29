"""Elle koşulur. Her bozmada gerçek kısa kapıyı ayrı kaynak kopyalarıyla çağır."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

from karsilastir150 import KISA

BELGE = "belgeler/dil/gramer.md"
TANI = "tools/belge/tani150.py"
MK = "tests/drivers/mk/150-gramer.mk"
BOZMALAR = [
    (BELGE, '"==" | "!="', '"!="'),
    (BELGE, '"değil"', '"olumsuz"'),
    (BELGE, '"olarak" tip', '"olarak" ad'),
    (BELGE, '"<<" | ">>"', '"<<"'),
    (BELGE, '"+" | "-" ) çarpım', '"+" ) çarpım'),
    (BELGE, '[ "," ] ">"', '">"'),
    (BELGE, '"eğer" koşul blok', '"eğer" koşul blok ";"'),
    (BELGE, 'parametre { "," parametre }', 'parametre { "," parametre } [ "," ]'),
    (TANI, 'if t[1] == ">>":', 'if t[1] == "<<":'),
    (TANI, 'd.ad == "opak"', 'd.ad == "opak_değil"'),
    (TANI, 'self.kural["ifade"](i, False)', 'self.kural["ifade"](i, True)'),
    (TANI, 'bitis + int(self.dizi[bitis][1] == ",")', 'bitis'),
    (TANI, 'if ad == "asm":', 'if ad == "yok":'),
    (TANI, 'return bitti == son', 'return bitti <= son'),
]


def main():
    with tempfile.TemporaryDirectory(dir="build") as td:
        kok = Path(td)
        for ad in (*KISA, BELGE, TANI, MK, "tests/belge/gramer150.tsv", "tools/belge/gramer150.py", "tools/derleme/gramer150_derleyici.py",
                   "tools/derleme/sinirli.py", "tools/editor/kemgu_sozcukler.json", "belgeler/dil/tani.md",
                   "tests/belge/gramer150.py", "tests/belge/oncelik150.py", "tests/belge/karsilastir150.py"):
            (kok / ad).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ad, kok / ad)
        (kok / "build").mkdir()
        ikili = Path(shutil.which("build/codegen"))
        shutil.copy2(ikili, kok / "build" / ikili.name)
        def dene():
            return subprocess.run(["make", "-j1", "-f", MK, "calistir_gramer150"], cwd=kok,
                                  env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                                  capture_output=True, timeout=120)

        kontrol = dene()
        if kontrol.returncode or "GRAMER150 geçti" not in kontrol.stderr.decode("utf-8"):
            raise ValueError(("Sağlam kopya geçmedi", kontrol.stderr[-500:]))
        print("Sağlam kopya geçti", flush=True)
        for i, (yol, eski, yeni) in enumerate(BOZMALAR, 1):
            p = kok / yol
            saglam = p.read_text(encoding="utf-8")
            if saglam.count(eski) != 1 or eski == yeni:
                raise ValueError(("Bozma tekil değil", i, eski))
            bozuk = saglam.replace(eski, yeni)
            if yol == TANI:
                compile(bozuk, yol, "exec")
            p.write_bytes(bozuk.encode())
            try:
                sonuc = dene()
                hata = sonuc.stderr.decode("utf-8")
                if not sonuc.returncode or "ValueError:" not in hata or not any(
                        yer in hata for yer in ("in uret", "in oncelik", "in sinirlar", "Kendi tanığını tanımadı")):
                    raise ValueError(("Kapı ölçümü geçersiz", i, sonuc.returncode, hata[-500:]))
                print(i, eski, "→", hata.split("ValueError:")[-1].splitlines()[0][:160], flush=True)
            finally:
                p.write_bytes(saglam.encode())


if __name__ == "__main__":
    main()
