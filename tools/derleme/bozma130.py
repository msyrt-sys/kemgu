"""Her bozma ayrı bir derleyici kopyasında derlenir ve aynı kapı çalışır."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from olcum130 import bellek
from kapi import KAYNAK, YAMA, denetle, derle, hazirla

# İlk eşleşmesi beklenen grafik ve değişecek satır sayısı da denetlenir.
BOZMA = (
    ("okuma", "zincir16", "ai >= 0 { ic = dizi_al(p.arsiv.ic", "yanlış { ic = dizi_al(p.arsiv.ic", 1),
    ("gövde", "zincir16", "ai >= 0 { mk = arsiv_ac", "yanlış { mk = arsiv_ac", 2),
    ("kapsam", "zincir16", "p.dogrudan = alici_kapsami(p)", "p.dogrudan = 0", 1),
    ("geçiş", "çağrı16", "(p.dogrudan == 1) veya (p.dogrudan == 3)", "(p.dogrudan == 3)", 1),
    ("imza", "yıldız16", "eğer mp.hazir == yanlış {\n        mp.itd_tn",
     "eğer doğru {\n        mp.itd_tn", 1),
    ("yıldız", "yıldız16", "(no >= 0) ve (ith_degisen(&değişken mp.ith) == yanlış)",
     "yanlış", 1),
    ("llvm", "llvm-zincir", "no = arsiv_bul(&değişken p.arsiv, ir_ad, dosya);", "no = 0 - 1;", 1),
    ("adaş", "adaş", "kok = arsiv_ac(&değişken y, ai)", "lex_et(&değişken y); kok = parse_program(&değişken y)", 1),
    ("tanı", "bozuk", "ai >= 0 { mk = arsiv_ac", "yanlış { mk = arsiv_ac", 1),
)


def calistir(yama):
    for ad, beklenen, eski, yeni, n in BOZMA:
        bellek()
        with TemporaryDirectory(dir="build/oneri", prefix="boz130-") as td:
            d = Path(os.path.relpath(td))
            hazirla(d, yama)
            s = (d / KAYNAK).read_text(encoding="utf-8")
            if ad == "tanı":
                i = s.index("işlev modul_govde_tanilari_tasi(")
            else:
                i = 0
            if s[i:].count(eski) != n:
                raise ValueError(ad)
            (d / KAYNAK).write_text(s[:i] + s[i:].replace(eski, yeni), encoding="utf-8", newline="")
            x = derle(d)
            try:
                denetle(x, d)
            except ValueError as e:
                if e.args[0][0] not in (beklenen, beklenen.removesuffix("16")):
                    raise
                print("KIRMIZI", ad, e, flush=True)
            else:
                raise ValueError(f"Sessiz bozma {ad}")


if __name__ == "__main__":
    calistir(Path(sys.argv[1]) if len(sys.argv) > 1 else YAMA)
