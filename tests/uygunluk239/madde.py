"""DT metnini örneklerden ayır. Numara metindeki dizinden gelir, sıradan üretilmez."""
from hashlib import sha256
from pathlib import Path
import re
import sys

DIZIN = Path(__file__).resolve().parent
sys.path.insert(0, str(DIZIN.parents[1] / "tools/belge"))
from dil_denetle import BASLIK, ORNEK, TANIM, oku

AYRAC = "## Madde numaraları"


def cumleler(metin):
    oku(metin)  # Örneği andıran bozuk bir blok düz metne karışmasın.
    for baslik in BASLIK.finditer(metin):
        govde = re.split(r'^## |^<a id="dt-', metin[baslik.end():], 1, flags=re.M)[0]
        govde = ORNEK.sub(" ", govde)
        # Çapadan sonraki alt hükümleri de tara. G550 gibi kalın ara başlıklar
        # birer cümle değildir. Madde imini ve satır katlamasını göz ardı et.
        govde = re.sub(r'^(?:<a id="[^"]+"></a>|#### .*|\*\*[^*]+\*\*|- )', '', govde, flags=re.M)
        duz = " ".join(govde.split())
        # "i. şeridi" sıra sayısıdır. Kod içindeki noktalar sınır sayılmaz.
        son = 0
        for m in re.finditer(r'`[^`]*`|(?<!`i`)(?<!\.\.)\.(?= |$)', duz):
            if m[0] == ".":
                yield baslik[2], duz[son:m.end()].strip()
                son = m.end()
        if duz[son:].strip():
            raise ValueError(f"{baslik[2]} bitmemiş cümle {duz[son:]}")


def maddeler(metin):
    ana, ayrac, dizin = metin.partition(AYRAC)
    if not ayrac or AYRAC in dizin:
        raise ValueError("Madde dizini eksik veya çift")
    numaralar = []
    for satir in dizin.splitlines():
        if not satir.startswith("| ["):
            continue
        m = re.fullmatch(r"\| \[(DT-\w+-\d{3})\]\(#([\w-]+)\) \| (\.\d{2}(?: \.\d{2})*) \|", satir)
        if not m or m[1].lower() != m[2]:
            raise ValueError(f"Bozuk madde dizini {satir}")
        numaralar.extend((m[1], no) for no in m[3].split())
    sonuc = {}
    for (kural, cumle), (ad, no) in zip(cumleler(ana), numaralar, strict=True):
        if ad != kural or ad + no in sonuc:
            raise ValueError(f"{kural} sıra veya kimlik yanlış {ad + no}")
        sonuc[ad + no] = cumle
    if not sonuc:
        raise ValueError("Tanım boş")
    return sonuc


def iz(cumle):
    return sha256(cumle.encode()).hexdigest()


def dogrula(metin):
    maddeler_metin = maddeler(metin)
    veri = maddeler_metin.copy()
    baslik, *satirlar = (DIZIN / "kimlik.tsv").read_text(encoding="utf-8").splitlines()
    if baslik != "madde\tcümle başı\tsha256" or len(satirlar) != len(veri):
        raise ValueError("Madde sayısı veya başlık değişti")
    for satir in satirlar:
        ad, bas, ozet = satir.split("\t")
        metin = veri.pop(ad, "")
        if not metin or iz(metin) != ozet or bas != " ".join(metin.split()[:5]):
            raise ValueError(f"{ad} cümle değişti veya kimlik kaydı geçersiz")
    return maddeler_metin


if __name__ == "__main__":
    veri = dogrula(TANIM.read_text(encoding="utf-8"))
    print(f"{len(veri)} madde, {len({k.split('.')[0] for k in veri})} kural")
