"""Clang'ın ELF hedeflerindeki gerçek işlev gövdelerini say."""
import re


def say(metin, ad):
    es = re.search(rf"^{ad}:.*?\n(.*?)^\.Lfunc_end\d+:", metin, re.S | re.M)
    if not es:
        raise ValueError(f"{ad} gövdesi bulunamadı")
    komut = re.findall(r"^\s*([a-z][a-z0-9.]*)\b", es[1], re.M)
    if not komut or komut[-1] not in ("ret", "retq"):
        raise ValueError(f"{ad} dönüşü eksik")
    for op in komut:
        if re.fullmatch(r"b|br|bl|blr|b\.\w+|[ct]bn?z|j\w+|loop\w*|callq?", op):
            raise ValueError(f"{ad} dal veya çağrı içeriyor ({op})")
    return len(komut) - 1


def denetle(metin, hedef):
    adlar = ("genis191", "vektor_tablo", "vektor_maske", "vektor_bit_say",
             "vektor_alt", "vektor_ust", "vektor_birlestir", "vektor_karistir",
             "dar191", "kesir191")
    sonuc = {ad: say(metin, ad) for ad in adlar}
    if not all(sonuc[ad] for ad in adlar[:3]):
        raise ValueError("Ölçülen ana gövde boş")
    print(hedef, "(-O2, dönüş hariç)", sonuc, flush=True)
    return sonuc
