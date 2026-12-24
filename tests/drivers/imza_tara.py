"""Salt okunur parametre üzerinden yapılan dizi yazmalarını konumuyla bildir."""
import re
from pathlib import Path

DIZINLER = ("drivers", "runtime", "test/ornekler", "test/kullanici", "tests", "test/stdlib")
YAZAN = {"dizi_ekle", "dizi_yaz", "dizi_kapasite_ayarla"}
# KEMGU dizgilerinde ters eğik çizgi kaçış başlatmaz.
SOZCUK = re.compile(r'//[^\n]*|/\*.*?\*/|"[^"]*"|\w+|==|=>|\S', re.S)


def kaynak(sozcuk, i, adlar):
    """Bir isim veya alan zincirini izle. İşlev sonucunu girdiyle bir tutma."""
    while sozcuk[i] in ("(", "&", "değişken"):
        i += 1
    ad = adlar.get(sozcuk[i])
    while sozcuk[i + 1] == ".":
        i += 2
    while sozcuk[i + 1] == ")":
        i += 1
    if sozcuk[i + 1] in (",", ";"):
        return ad


def tara(metin):
    if "&" not in metin or not any(ad in metin for ad in YAZAN):
        return
    esler = [m for m in SOZCUK.finditer(metin) if not m[0].startswith(("//", "/*"))]
    s = [m[0] for m in esler] + [""] * 5
    for bas, kelime in enumerate(s):
        if kelime != "işlev":
            continue
        adlar = {}
        i = bas + 2
        while s[i] not in ("{", ";", ""):
            if s[i+1:i+3] == [":", "&"] and s[i+3] != "değişken":
                adlar[s[i]] = s[i]
            i += 1
        if not adlar or s[i] != "{":
            continue
        bloklar = []
        while s[i]:
            if s[i] == "{":
                bloklar.append(adlar.copy())
            elif s[i] == "}":
                adlar = bloklar.pop()
                if not bloklar:
                    break
            elif s[i] in ("değişken", "sabit") and s[i-1] != "&":
                j = i + 2
                if s[j] == ":":
                    while s[j] not in ("=", ";", "{", "}", ""):
                        j += 1
                adlar[s[i+1]] = kaynak(s, j+1, adlar) if s[j] == "=" else None
                i = j - 1
            elif s[i] in adlar and s[i+1] == "=" and s[i-1] != ".":
                adlar[s[i]] = kaynak(s, i+2, adlar)
            elif s[i] in YAZAN and s[i+1] == "(":
                ad = kaynak(s, i+2, adlar)
                if ad:
                    yield metin.count("\n", 0, esler[i].start()) + 1, s[bas+1], ad, s[i]
            i += 1


def main():
    sayi = 0
    hata = 0
    for dizin in DIZINLER:
        dosyalar = sorted(Path(dizin).rglob("*.kem"))
        if not dosyalar:
            raise SystemExit(f"Boş tarama alanı: {dizin}")
        sayi += len(dosyalar)
        for yol in dosyalar:
            for no, islev, ad, yazan in tara(yol.read_text(encoding="utf-8")):
                print(f"{yol.as_posix()}:{no} {islev} {ad} {yazan}")
                hata += 1
    print(f"İmza taraması: {sayi} dosya, {hata} yazma")
    return int(hata != 0)


if __name__ == "__main__":
    raise SystemExit(main())
