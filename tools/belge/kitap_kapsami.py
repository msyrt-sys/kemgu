"""DT kurallarını ilk sekiz bölümle ve güncel derslerle eşleştir."""

from pathlib import Path
import re

KITAP = Path("belgeler/kitap")
TANIM = Path("belgeler/dil/KEMGU_Dil_Tanimi_1.0.md")

# Eski bölüm (0 boşluk), yeni başvuru, derste aranacak somut işaret.
KONU = {
    "SOZ": [(0, 13, "ölçü2"), (0, 13, "0x10"), (3, 9, "tek bayt")],
    "SOZDIZIM": [(0, 2, "Öncelik ve atama"), (2, 2, "ver"), (0, 13, "sabit KATSAYI")],
    "TIP": [
        (1, 15, "T001"),
        (1, 1, "tam32"),
        (1, 1, "olarak"),
        (3, 3, "yapı Olcum"),
        (2, 2, "Kapanış"),
        (6, 11, "Fiyatli"),
        (3, 3, "eşleş"),
        (0, 12, "vektör"),
        (0, 11, "dtam32"),
        (0, 11, "T030"),
        (3, 3, "Bildirim::Oku"),
        (0, 3, "kendini"),
        (0, 11, "T053"),
    ],
    "MOD": [(0, 14, "gölgeler"), (6, 6, "kullan stdlib"), (0, 14, "T041")],
    "BEL": [
        (4, 4, "Ödünç alma"),
        (5, 5, "L001"),
        (4, 4, "bölge_al"),
        (0, 4, "Küresel"),
        (0, 12, "yığın dizisi"),
        (5, 5, "L005"),
        (4, 4, "güvensiz"),
    ],
    "ES": [
        (7, 7, "görev_başlat"),
        (8, 8, "sabitsüre"),
        (0, 8, "gerçekzamanlı"),
        (0, 7, "gönderen(k)"),
        (8, 8, "CT001"),
        (0, 8, "RT004"),
    ],
    "CAL": [(1, 10, "Sıfıra"), (4, 4, "sınır paniği")],
    "YER": [(0, 13, "Ayrılmış"), (3, 13, "metin_uzunluk"), (0, 7, "KilitTutamacı")],
}


def uret():
    kural = {
        f"DT-{grup}-{i:03}": kayit
        for grup, satirlar in KONU.items()
        for i, kayit in enumerate(satirlar, 1)
    }
    adlar = re.findall(r"^### (DT-[A-Z]+-\d+) (.+)$", TANIM.read_text(encoding="utf-8"), re.M)
    if len(adlar) != len(kural) or set(kural) != {k for k, _ in adlar}:
        raise ValueError("Dil kuralları ile bölüm eşlemesi farklı")
    bos = sum(not eski for eski, _, _ in kural.values())
    satir = [
        "# Dil tanımından derse",
        "",
        f"İlk sekiz bölümde {len(adlar)} kuralın {bos} tanesi için ayrı bir açıklama eksikti. "
        "Çizgi o boşluğu gösterir. Son sütun güncel dersin bağlantısıdır. "
        "Eşleme editör değerlendirmesidir. Kapı kural listesini ve dersteki işareti doğrular.",
        "",
        "Kural | Konu | Önce | Şimdi",
        "---|---|---|---",
    ]
    for k, baslik in adlar:
        eski, no, iz = kural[k]
        (yol,) = KITAP.glob(f"{no:02}-*.md")
        if iz not in yol.read_text(encoding="utf-8"):
            raise ValueError(f"{k} için {yol} içinde {iz} eksik")
        satir.append(
            f"[{k}](../../dil/{TANIM.name}#{k.lower()}) | {baslik} | "
            f"{eski or '—'} | [{yol.stem}](../{yol.name})"
        )
    return "\n".join(satir) + "\n"


if __name__ == "__main__":
    hedef = KITAP / "dizin/kurallar.md"
    hedef.parent.mkdir(exist_ok=True)
    hedef.write_text(uret(), encoding="utf-8")
