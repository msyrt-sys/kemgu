"""Her bağımsız tanı yolunu aynı geçici derleyicide boz ve kendi tanığıyla ayır."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi import cift

BOZMALAR = {
    "sec": ("'tamam' sonuç kurar", "BOZUK"),
    "alan": ('tani_ipucu(kod, metin_birlestir(ayrinti, " tanımlı değil."))',
             'tani_ipucu(kod, "BOZUK")'),
    "imha": ("Bu 'imha' çağrısını kaldırın", "BOZUK"),
    "oku": ("'kullan' sonucunu saklayın", "BOZUK"),
    "dal": ("deyim_senkron_ic(p, i, 1);", "deyim_senkron_ic(p, i, 0);"),
}


def boz(cg):
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        kaynak = Path("selfhost/codegen.kem")
        s = kaynak.read_bytes().decode("utf-8")
        for eski, yeni in BOZMALAR.values():
            if s.count(eski) != 1:
                raise ValueError(f"Bozma yeri tek değil {eski}")
            s = s.replace(eski, yeni)
        (d / "selfhost").mkdir()
        shutil.copyfile("selfhost/konak.kem", d / "selfhost/konak.kem")
        (d / kaynak).write_text(s, encoding="utf-8", newline="")
        ll = d / "bozuk.ll"
        exe = d / ("bozuk.exe" if sys.platform == "win32" else "bozuk")
        with ll.open("wb") as cikti:
            subprocess.run([cg, "--llvm", "--tahliye", d / kaynak], stdout=cikti, check=True, timeout=30)
        subprocess.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=25)
        for ad in BOZMALAR:
            try:
                cift(exe, ad)
            except ValueError as hata:
                mesaj = str(hata)
                if ad == "dal":
                    if not mesaj.startswith("Tanı farkı") or "hata[P001]" not in mesaj:
                        raise
                elif not mesaj.startswith("Eksik ipucu") or "BOZUK" not in mesaj:
                    raise
            else:
                raise ValueError(f"Sessiz bozma {ad}")
        print(f"KUSUR256 · {len(BOZMALAR)} bozma kırmızı", *BOZMALAR)


if __name__ == "__main__":
    boz(sys.argv[1])
