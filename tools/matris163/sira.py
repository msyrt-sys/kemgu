"""DT-SOZDIZIM-001. Sonuçla birlikte çağrıların sayısını ve sırasını ölç."""

from itertools import product

from model import Durum

SIRA = {
    "argüman": ("123", 123),
    "işleç": ("123", -4),
    "yapı": ("312", 123),
    "dizi": ("231", 231),
    "alıcı": ("312", 312),
    "indis": ("12", 2),
}


def durumlar(tipler):
    for dosya in ("yalın", "etiketli"):
        dt = "DT-SOZDIZIM-001,DT-BEL-004"
        if dosya == "etiketli":
            dt += ",DT-ES-002"
        for i, (iz, sonuc) in SIRA.items():
            yield Durum("sıra", dosya, i, "tam32", iz, sonuc, dt, "", "", aile="sıra")
        for sag, op, sol in product(("sabit", "işlev", "yöntem"), ("ve", "veya"), (False, True)):
            ad = op + ("_doğru" if sol else "_yanlış")
            kural = {"sabit": "DT-SOZDIZIM-003", "işlev": "DT-TIP-005", "yöntem": "DT-TIP-006"}[sag]
            if sag == "sabit":
                kural += ",DT-CAL-001"
            yield Durum("kısa_devre", dosya, ad + "_" + sag, "mantıksal", sol, not sol,
                        f"{dt},{kural}", "", "", aile="sıra")


def kisa(d):
    return d.islem.startswith("ve_") != d.ilk


def beklenen(d):
    if d.yer == "sıra":
        return f"{d.ilk} {d.yeni}"
    iz = 1 if kisa(d) or d.islem.endswith("_sabit") else 12
    sonuc = d.ilk and d.yeni if d.islem.startswith("ve_") else d.ilk or d.yeni
    return f"{iz} {int(sonuc)}"


def onsoz(grup):
    satirlar = [
        "küresel değişken iz: tam32 = 0;",
        "işlev adım(n: tam32) -> tam32 { güvensiz { iz = iz * 10 + n; } ver n; }",
        "işlev koş(n: tam32, b: mantıksal) -> mantıksal { adım(n); ver b; }",
        "işlev sayı(a: tam32, b: tam32, c: tam32) -> tam32 { ver a * 100 + b * 10 + c; }",
        "yapı Üç { a: tam32; b: tam32; c: tam32; }",
        "uygula tam32 { işlev kat(kendin, a: tam32, b: tam32) -> tam32 { ver sayı(kendin, a, b); } }",
        "uygula mantıksal { işlev bak(kendin) -> mantıksal { ver koş(2, kendin); } }",
    ]
    if grup[0].tip == "etiketli":
        satirlar.append("işlev ayrı() -> tam32 { değişken v: sabitsüre<tam32> = sabitsüre_olustur(4); ver ifşa(v); }")
    return satirlar


def ornek(d, ad):
    destek = ""
    ikiz = d.yer == "yerel"
    govde = "güvensiz { iz = 0; } "
    if d.tip == "etiketli":
        govde += "eğer ayrı() != 4 { ver -801; } "
    if d.tur == "tam32":
        ifadeler = {
            "argüman": "sayı(adım(1), adım(2), adım(3))",
            "işleç": "adım(1) - adım(2) - adım(3)",
            "yapı": "Üç { c: adım(3), a: adım(1), b: adım(2) }",
            "dizi": "[adım(2), adım(3), adım(1)]",
            "alıcı": "adım(3).kat(adım(1), adım(2))",
            "indis": "d[adım(1)] = adım(2)",
        }
        ifade = ifadeler[d.islem]
        if ikiz:
            for n in d.ilk:
                govde += f"değişken v{n} = adım({n}); "
                ifade = ifade.replace(f"adım({n})", f"v{n}")
        if d.islem == "indis":
            govde += f"değişken d: Dizi<tam32> = [0, 0]; {ifade}; değişken x = d[1]; "
        else:
            govde += f"değişken x = {ifade}; "
        sonuc = {"yapı": "sayı(x.a, x.b, x.c)", "dizi": "sayı(x[0], x[1], x[2])"}.get(d.islem, "x")
    else:
        op, sol, bicim = d.islem.split("_")
        sag = "doğru" if d.yeni else "yanlış"
        if ikiz:
            # Sabit okuması iz bırakamaz. İkizde de aynı sayıda adım at.
            govde += f"değişken x = koş(1, {sol}); "
            if not kisa(d):
                govde += f"x = {sag}; " if bicim == "sabit" else f"x = koş(2, {sag}); "
        else:
            if bicim == "sabit":
                deger = "(1 / 0) == 0" if kisa(d) else sag
                destek = f"sabit b{ad}: mantıksal = {deger};"
                sag = f"b{ad}"
            elif bicim == "yöntem":
                govde += f"değişken b = {sag}; "
                sag = "b.bak()"
            else:
                sag = f"koş(2, {sag})"
            govde += f"değişken x = koş(1, {sol}) {op} {sag}; "
        sonuc = "n"
        govde += "değişken n = 0; eğer x { n = 1; } "
    govde += f"güvensiz {{ yaz_tam(iz); }} yaz_karakter(' '); ver {sonuc} olarak tam64;"
    return f"{destek}\nişlev {ad}() -> tam64 {{ {govde} }}"
