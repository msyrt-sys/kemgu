"""Çağrı kılavuzunda maliyetleri eşitle ve eksik modülleri testlerden kur."""
import argparse
from pathlib import Path
import re
import sys

sys.path[:0] = [str(Path(p).resolve()) for p in ("tests/belge220", "tests/stdlib")]
from kitaplik import REHBER, envanter, oku, satirlar


def bolum(yol, bilgi):
    ad = Path(yol).stem
    test = Path(f"test/stdlib/test_{ad}.kem")
    satir = oku(test).splitlines()
    sonuc = [f"## [{yol}](../../{yol})", "", "İşlev | Ne yapar? | Süre | Panik | Örnek",
             "---|---|---|---|---"]
    for isim in re.findall(r"^genel işlev (\w+)\(", oku(yol), re.M):
        anlam, hata, sure = bilgi[f"{ad}.{isim}"]
        panik = hata if "panik" in hata else "—"
        if isim == "mat_carp_paralel":
            panik = "Uyumsuz boyut veya taşan öğe"
        anlam = anlam.split(" · ")[0].rstrip(".")
        # Bu modüllerin ilk düz çağrısında iç içe parantez yok.
        no, ornek = next((i,m[0]) for i,s in enumerate(satir,1)
                         if (m := re.search(rf"\b{isim}\([^()]*\)", s.split("//")[0])))
        sonuc.append(f"`{isim}` | {anlam}. | {sure} | {panik} | [`{ornek}`](../../{test.as_posix()}) · satır {no}")
    return "\n".join(sonuc)+"\n\n"


def uret():
    bilgi = {}
    for satir in oku("tools/belge/sozlesme.tsv").splitlines():
        anahtar, *alan = satir.split("\t")
        bilgi[anahtar] = alan
    yeni = []
    eksik = {f"stdlib/{m}.kem" for m in ("buyuk_sayi","fft","goruntu","gruplu","paralel","ses","seyrek")}
    # Başka modüllerin açıklamalarını ve elle seçilmiş örneklerini koru.
    for blok in re.split(r"(?m)(?=^## \[)", oku(REHBER)):
        m = re.match(r"## \[(stdlib/.*?\.kem)\]", blok)
        if not m:
            yeni.append(blok)
            continue
        yol = m[1]
        if yol in eksik:
            continue
        for p in sorted(eksik):
            if p < yol:
                yeni.append(bolum(p, bilgi))
                eksik.remove(p)
        def maliyet(s):
            return s[1]+bilgi[Path(yol).stem+"."+s[2]][2]
        yeni.append(re.sub(r"^(`(\w+)` \| .*? \| )O\([^|]*?\)(?= \| )", maliyet, blok, flags=re.M))
    metin = "".join(yeni)
    satirlar(metin, set(envanter()))
    return metin


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    args = p.parse_args()
    metin = uret()
    if args.yaz:
        REHBER.write_text(metin,encoding="utf-8",newline="")
    elif metin != oku(REHBER):
        raise SystemExit("Çağrılar bayat. python3 -B tests/hesap228/belge.py --yaz")
