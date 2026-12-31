"""Karşılaştırma öğreten dört çözümü aynı dört koşul hatasıyla ölç."""
from pathlib import Path

# Beklenen satırlar aşağıdaki Python ifadelerinden hesaplanır.
# İlk girdi çözümde, diğerleri derste okurun deneyebileceği sırada.
DURUMLAR = {
    "12": ("yaş < 13", [12, 14, 13], lambda x: (["İndirim"] if x < 13 else []) + [str(x)]),
    "13": ("stok < 5", [4, 6, 5], lambda x: (["Sipariş"] if x < 5 else []) + [str(x)]),
    "14": ("tutar < 40", [40], lambda x: ["Ücretsiz" if x >= 40 else "Ücretli"]),
    "15": ("8 < saat ve saat < 18", [7, 9, 17, 8, 18], lambda x: ["Açık" if x in range(9, 18) else "Kapalı"]),
}


def dene(kok, yurut):
    for n, (kosul, girdiler, hesap) in DURUMLAR.items():
        kod = Path(f"ornekler/tur/{n}/cozum.kem").read_text(encoding="utf-8")
        ders = Path(f"belgeler/tur/{n}.md").read_text(encoding="utf-8")
        atama = f"= {girdiler[0]};"
        if kod.count(atama) != 1 or kod.count(kosul) != 1:
            raise ValueError(("koşul", n))
        fark = set()
        sayi = []
        for x in girdiler:
            kaynak = kod.replace(atama, f"= {x};")
            hedef = hesap(x)
            if x != girdiler[0] and f"`{x}` → `{' / '.join(hedef)}`" not in ders:
                raise ValueError(("ek girdi", n, x))
            beklenen = ("\n".join(hedef) + "\n").encode()
            # Derleme hatası, sinyal, süre aşımı veya hata çıktısı yakalama sayılmaz.
            for j, k in enumerate([kosul, "doğru", "yanlış", kosul.replace("<", "<="), kosul.replace("<", ">=")]):
                yer = kok / f"sinir-{n}-{x}-{j}"
                yer.mkdir()
                p = yer / "ana.kem"
                p.write_text(kaynak.replace(kosul, k), encoding="utf-8", newline="")
                if yurut(p) != beklenen:
                    if j == 0:
                        raise ValueError(("ek çıktı", n, x))
                    fark.add(j)
            sayi.append(len(fark))
        print("SINIR", n, *sayi)
        if len(fark) != (3 if n == "14" else 4):
            raise ValueError(("ayırt edilemeyen koşul", n, fark))
