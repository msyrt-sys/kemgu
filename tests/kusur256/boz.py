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
    "alan": ("    tani_ek_alan(p, t, dizi_al(p.a_deg, idx));\n", '    tani_ek(p, "BOZUK");\n'),
    "ters": ("'değer' seçimlik değer kurar", "BOZUK"),
    "yontem": ("tani_ek_alan(p, mt, mad);", 'tani_ek(p, "BOZUK");'),
    "bildirim": ('metin_esit(ilk, "DEGISKEN")', 'yanlış'),
    "dongu": ('metin_esit(ilk, "IKEN")', 'yanlış'),
    "hata": ("'hata' sonuç kurar", "BOZUK"),
    "desen": ('tani_ek_alan(p, yad, fad);\n                dizi_ekle(p.th_kod, "T009");',
              'tani_ek(p, "BOZUK");\n                dizi_ekle(p.th_kod, "T009");'),
    "imha": ("Bu 'imha' çağrısını kaldırın", "BOZUK"),
    "oku": ("'kullan' sonucunu saklayın", "BOZUK"),
    "dal": ('parse_hata_kaydet(p, "P131");\n            deyim_senkron_ic(p, i, 1);',
            'parse_hata_kaydet(p, "P131");\n            deyim_senkron_ic(p, i, 0);'),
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
            subprocess.run([cg, "--llvm", "--tahliye", d / kaynak], stdout=cikti, check=True, timeout=180)
        subprocess.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=180)
        for ad in BOZMALAR:
            try:
                cift(exe, ad)
            except ValueError as hata:
                mesaj = str(hata)
                if ad in ("dal", "bildirim", "dongu"):
                    if not mesaj.startswith("Tanı farkı") or "hata[P001]" not in mesaj:
                        raise
                elif not mesaj.startswith("Eksik ipucu") or "BOZUK" not in mesaj:
                    raise
            else:
                raise ValueError(f"Sessiz bozma {ad}")
        print(f"KUSUR256 · {len(BOZMALAR)} bozma kırmızı", *BOZMALAR)


if __name__ == "__main__":
    boz(sys.argv[1])
