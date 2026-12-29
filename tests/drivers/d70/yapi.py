"""Kritik döngülerin kaynak biçimi. Zaman veya makine kodu kanıtı değildir."""
from pathlib import Path
import re


def govde(dosya, ad):
    s = Path(dosya).read_text(encoding="utf-8")
    s = re.sub(r"//[^\n]*", "", s)
    k = s.index("{", s.index("işlev "+ad+"("))
    derinlik = 1
    for i in range(k+1, len(s)):
        derinlik += (s[i] == "{") - (s[i] == "}")
        if not derinlik:
            return s[k+1:i]
    raise ValueError(ad)


def tarama(s, ad):
    assert not re.search(r"\b(eğer|eşleş|kır|devam)\b", s), ad
    assert not re.search(r"\[[^\]]*\[", s), ad


def denetle():
    es = govde("drivers/kripto/gizli_kdf.kem", "kripto_esit_sabit")
    tarama(es, "eşitlik")
    assert es.count("ifşa") == 1 and len(re.findall(r"\bver\b", es)) == 1
    assert "fark=fark|(a[i]^b[i])" in es
    degis = govde("stdlib/kripto/egri25519.kem", "e25_degistir")
    tarama(degis, "cswap")
    # Beş basamağın beşi de maskeyle, iki tarafa birden yazılır; döngü ve indis yoktur.
    assert degis.count("& maske") == 5 and len(re.findall(r"([ab]\.[a-e]) = \1 \^ x\.[a-e];", degis)) == 10
    assert "iken" not in degis and "[" not in degis
    ac = govde("drivers/kripto/ml_kem.kem", "ml_kem_ac")
    sec = ac[ac.index("değişken fark:"):]
    tarama(sec, "örtük ret")
    assert "ml_fark(c,yeni)" in sec and "iken i<32" in sec and "a^((a^b)&maske)" in sec
    pol = "drivers/kripto/ml_polinom.kem"
    for ad in ("ml_azalt", "ml_mont", "ml_sikistir", "ml_cbd"):
        tarama(govde(pol, ad), ad)
    dsa = "drivers/kripto/ml_dsa.kem"
    kucuk = govde(dsa, "md_kucuk")
    secim = kucuk[kucuk.index("iken h<256"):kucuk.index("n=n+(al&1)")]
    tarama(secim, "ExpandS")
    assert "a[h]=a[h]|(x&maske)" in secim and "a[n]" not in kucuk
    imza = govde(dsa, "md_dene")
    assert imza.count("eğer ret!=0") == 1
    assert imza.index("eğer ret!=0") < imza.index("ipucu[sira]")
    assert "iken i<512" in govde(dsa, "ml_dsa_imzala")
    print("KGH1 kaynak denetimi geçti. Eşitlik, cswap, örtük ret, CBD, ExpandS ve imza sınırı.")


if __name__ == "__main__":
    denetle()
