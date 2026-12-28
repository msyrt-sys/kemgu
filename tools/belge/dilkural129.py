"""H2 ve H8 için cümle ile tanım örneği arasındaki bağ."""
from pathlib import Path
import hashlib
import re

from dil_denetle import BASLIK, ORNEK, TANIM, oku

DIZIN = Path("test/dilkural129")


def cumleler(metin):
    for baslik in BASLIK.finditer(metin):
        kural = baslik[2]
        govde = re.split(r'^## |^<a id=', metin[baslik.end():], 1, flags=re.M)[0]
        duz = " ".join(ORNEK.sub(" ", govde).split())
        # Bağlantı içindeki nokta ve sıra sayısı (“i. şeridi”) sınır değil.
        for no, s in enumerate(re.split(r'(?<!`i`\.)(?<!\.\.)(?<=\.) ', duz), 1):
            yield f"{kural}.{no:02}", s


def envanter(metin, tablo):
    kurallar = oku(metin)
    eski = {"bag", "gramer", "imza", "tani", "token", "check", "dump"}
    for k, ornekler in kurallar.items():
        eski.update(f"{k}#{n}" for n in range(1, 1 + len(ornekler)))
    for yol in Path("test/kural_korpus").glob("*.kem"):
        bas = yol.read_text(encoding="utf-8").splitlines()[0]
        if bas.startswith("// RET "):
            eski.add("k" + bas.split()[-1])
    baslik, *satirlar = tablo.splitlines()
    if baslik != "kimlik\tözet\ttür\tönceki\tsha256" or not satirlar:
        raise ValueError("Boş veya hatalı envanter")
    bos = set()
    for (ad, s), satir in zip(cumleler(metin), satirlar, strict=True):
        kimlik, ozet, tur, kanit, iz = satir.split("\t")
        if ad != kimlik or hashlib.sha256(s.encode()).hexdigest() != iz:
            raise ValueError(f"{ad} cümle değişti, envanteri gözden geçirin")
        if not 1 <= len(ozet.split()) <= 12 or tur not in {
                "kabul", "ret", "çalışma sonucu", "panik", "üretim"}:
            raise ValueError(f"{ad} özet veya tür yanlış")
        if kanit == "-":
            bos.add(ad)
        elif set(kanit.split(",")) - eski:
            raise ValueError(f"{ad} önceki doğrulama bulunamadı")
    print(f"{len(kurallar)} DT, {len(satirlar)} cümle, {len(bos)} taban boşluğu")
    return bos


if __name__ == "__main__":
    envanter(TANIM.read_text(encoding="utf-8"), (DIZIN / "cumle.tsv").read_text(encoding="utf-8"))
