"""Aynı ifadenin beklenen tipi hangi konumdan alabileceğini ölç."""

from itertools import product

from model import Durum

YER = {
    "bildirim": "DT-TIP-001", "argüman": "DT-TIP-005", "ver": "DT-SOZDIZIM-002",
    "alan": "DT-TIP-004", "öğe": "DT-TIP-004", "atama": "DT-SOZDIZIM-001",
    "kol": "DT-TIP-007", "başvuru": "DT-BEL-001",
}
BICIM = {
    "literal": "DT-TIP-002", "bir": "DT-YER-001", "hiç": "DT-TIP-007",
    "boş_dizi": "DT-TIP-004", "değer": "DT-TIP-007", "generic": "DT-TIP-006",
}


def durumlar(tipler):
    # İç içe seçimlikte iki etiket de açılır. 37 dar tipe de sığar.
    for t, y, i in product(("tam8", "tam64", "dtam64", "kesirli32", "üçlü", "iç_seçim"), YER, BICIM):
        tur = "seçimlik<seçimlik<tam64>>" if t == "iç_seçim" else tipler[t][0]
        dt = "DT-TIP-007" if t == "iç_seçim" else tipler[t][1]
        neden = "bir() için sonuç tipi ve değeri tanımda yok" if i == "bir" else ""
        kurallar = dict.fromkeys(("DT-TIP-009", dt, YER[y], BICIM[i]))
        yield Durum("bağlam_" + y, t, i, tur, 37, 19, ",".join(kurallar), "", neden, aile="bağlam")


def beklenen(d):
    if d.islem in {"hiç", "generic", "boş_dizi"}:
        return 0
    return d.ilk * 4 + 1 if d.tip == "kesirli32" else d.ilk


def deger(d, n):
    if d.tip == "üçlü":
        return f"Üçlü {{ sol: 11, orta: {n}, sağ: 23 }}"
    if d.tip == "iç_seçim":
        return f"değer(değer({n}))"
    if d.tip == "kesirli32":
        return f"{n}.25"
    return str(n)


def onsoz(grup):
    d = grup[0]
    t = d.tur
    satirlar = []
    govde = "ver x olarak tam64;"
    if d.tip == "üçlü":
        satirlar.append("yapı Üçlü { sol: tam32; orta: tam64; sağ: tam32; }")
        govde = "eğer x.sol != 11 veya x.sağ != 23 { ver -701; } ver x.orta;"
    elif d.tip == "iç_seçim":
        govde = "eşleş x { değer(değer(n)) => { ver n; } _ => { ver -702; } }"
    elif d.tip == "kesirli32":
        govde = "ver (x * 4.0) olarak tam64;"
    satirlar.append(f"işlev ölç(x: {t}) -> tam64 {{ {govde} }}")
    if any(k.islem == "generic" for k in grup):
        satirlar.append("işlev üret<T>() -> seçimlik<T> { ver hiç; }")
    return satirlar


def ornek(d, ad):
    i, y, t = d.islem, d.yer.removeprefix("bağlam_"), d.tur
    ifade, ilk = deger(d, d.ilk), deger(d, d.yeni)
    olc = "ver ölç(x);"
    if i in {"hiç", "değer", "generic"}:
        t = f"seçimlik<{t}>"
        ifade = {"hiç": "hiç", "değer": f"değer({ifade})", "generic": "üret()"}[i]
        ilk = "hiç" if i == "değer" else f"değer({ilk})"
        olc = "eşleş x { değer(v) => { ver ölç(v); } hiç => { ver 0; } }"
    elif i == "boş_dizi":
        t, ifade, ilk = f"Dizi<{t}>", "[]", f"[{ilk}]"
        olc = "ver dizi_boyut(x) olarak tam64;"
    elif i == "bir":
        ifade = "bir()"
    destek = f"işlev bak{ad}(x: {t}) -> tam64 {{ {olc} }}"
    if y in {"yerel", "bildirim"}:
        if y == "yerel" and i == "generic":
            ifade = "hiç"
        govde = f"değişken v: {t} = {ifade}; ver bak{ad}(v);"
    elif y == "argüman":
        govde = f"ver bak{ad}({ifade});"
    elif y in {"ver", "kol"}:
        don = f"ver {ifade};"
        if y == "kol":
            don = f"eşleş doğru {{ doğru => {{ {don} }} _ => {{ ver {ilk}; }} }}"
        destek += f"\nişlev al{ad}() -> {t} {{ {don} }}"
        govde = f"ver bak{ad}(al{ad}());"
    elif y == "alan":
        destek += f"\nyapı Kap{ad} {{ v: {t}; }}"
        govde = f"değişken k = Kap{ad} {{ v: {ifade} }}; ver bak{ad}(k.v);"
    elif y == "öğe":
        govde = f"değişken s: Dizi<{t}> = [{ifade}]; ver bak{ad}(s[0]);"
    elif y == "atama":
        govde = f"değişken v: {t} = {ilk}; v = {ifade}; ver bak{ad}(v);"
    elif y == "başvuru":
        govde = f"değişken r: &{t} = &{ifade}; ver bak{ad}(*r);"
    else:
        raise ValueError(d.ad)
    return f"{destek}\nişlev {ad}() -> tam64 {{ {govde} }}"
