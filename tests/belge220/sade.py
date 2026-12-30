"""İlk okuma yolunda metni, sayımları ve kaynak bağlantılarını karşılaştır."""
from pathlib import Path
import re
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path("tools/belge").resolve())]
from kitap import kirmizi
from kitaplik import envanter
from dil_uret import anahtarlar
from tani_dizini import tani_metinleri

BELGE = Path("belgeler")
KITAP = BELGE / "kitap"
ILK = BELGE / "Ilk_Gun.md"
MASA = BELGE / "kullanici/masa_turu.md"


def oku(p):
    return p.read_text(encoding="utf-8")


def duz(s):
    s = re.sub(r"```.*?```|<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"`[^`\n]+`", "kod", s)
    return re.sub(r"^(?:[|#<!].*|.*\|.*)$", "", s, flags=re.M)


def cumle(s):
    for c in re.split(r"(?<=[.!?])\s+|\n\s*\n", duz(s)):
        n = len(re.findall(r"\b\w+\b", c))
        if n > 18:
            raise ValueError(f"Uzun cümle ({n}) {c}")


def terimler(s, sozluk):
    # Ürün adlarını, dil tanımı çapalarını ve tanı kodlarını kısaltma sayma.
    adlar = set(re.findall(r"(?<![\w-])(?:[A-Z]{2,}(?:-?\d+)?)(?![\w-])", duz(s)))
    adlar -= {"KEMGU", "TR", "US", "VS", "DT"}
    eksik = adlar - tani_metinleri().keys() - set(re.findall(r"\*\*([A-Z0-9_-]+)\*\*(?= [^\n]{8,})", sozluk))
    if eksik:
        raise ValueError(f"Terim açıklaması eksik {sorted(eksik)}")
    return len(adlar - tani_metinleri().keys())


def sayilar(s, dersler):
    islev = list(envanter())
    ek = sum(p.endswith(".in") for p, _ in islev)
    for ad, n in [
        ("bölüm", len(dersler)), ("alıştırma", oku(KITAP / "cozumler.md").count('<a id="ders-')),
        ("anahtar sözcük", len(anahtarlar())), ("tanı kodu", len(tani_metinleri())),
        ("genel işlev", len(islev) - ek), ("şablon işlevi", ek),
    ]:
        if re.findall(rf"\b(\d+) {ad}\b", s) != [str(n)]:
            raise ValueError(f"Bayat sayı {ad} {n}")


def kararlar(s):
    kayit = oku(Path("docs/drivers/codex171_kararlar.tsv")).splitlines()[1:]
    capalar = [satir.split("\t")[2] for satir in kayit]
    if re.findall(r"\(dil/KEMGU_Dil_Tanimi_1.0.md#([\w-]+)\)", s) != capalar:
        raise ValueError("Dil kararı bağlantıları eksik veya sırasız")


def masa(s):
    basliklar = re.findall(r"^## \d+\. (.+)$", s, re.M)
    ilk = oku(MASA.with_name("ilk_gun.md"))
    tuslar = oku(MASA.with_name("kisayollar.md"))
    for i, (ad, tus) in enumerate([("Terminal", "PgUp"), ("Dosyalar", "F4"),
                                   ("Düzenle", "Ctrl+S"), ("Görüntüleyici", "0"),
                                   ("Ayarlar", "F2"), ("Görev yöneticisi", "Esc")]):
        bolum = s.split("\n## ")[i+1]
        if (not basliklar[i].startswith(ad) or f"## {ad}\n" not in ilk
                or f"**{tus}**" not in bolum
                or not any(ad in satir and tus in satir for satir in tuslar.splitlines())):
            raise ValueError(f"Uygulama veya tuş farklı {ad}")
    oturum, = re.findall(r"```oturum\n(.*?)```", s, re.S)
    if not oturum.strip() or f"```oturum\n{oturum}```" not in oku(BELGE / "KEMGU_OS_Kullanici_Kilavuzu.md"):
        raise ValueError("Kabuk oturumu farklı")


if __name__ == "__main__":
    dersler = sorted(KITAP.glob("[0-9]*.md"))
    yollar = [Path("README.md"), BELGE / "BASLAMAK.md", BELGE / "kurulum/README.md",
              MASA.with_name("ilk_gun.md"), ILK, MASA, *dersler]
    sozluk = oku(ILK)
    tur = oku(MASA)
    for yol in yollar:
        try:
            cumle(oku(yol))
        except ValueError as hata:
            raise ValueError(f"{yol} {hata}") from hata
    adet = terimler("\n\n".join(map(oku, yollar)), sozluk)
    sayilar(sozluk, dersler)
    kararlar(sozluk)
    masa(tur)
    print(len(yollar), "metin,", adet, "kısaltma, altı sayı, karar bağlantıları ve masaüstü")
    kirmizi(lambda: cumle("söz " * 19), "Uzun cümle")
    kirmizi(lambda: terimler("LLVM", sozluk.replace("**LLVM**", "LLVM")), "Terim açıklaması")
    kirmizi(lambda: sayilar(sozluk.replace("22 bölüm", "18 bölüm"), dersler), "Bayat sayı")
    kirmizi(lambda: kararlar(sozluk.replace("#atama-etkisi", "#eski")), "Dil kararı")
    kirmizi(lambda: masa(tur.replace("**Ctrl+S**", "**Ctrl+Z**")), "Uygulama veya tuş")
    kirmizi(lambda: masa(tur.replace("echo merhaba", "echo başka")), "Kabuk oturumu")
