"""KEMGU_Grammar_EBNF §1–6 ve dil/gramer.md. Yalnız kaynak üretir."""

from itertools import combinations
from pathlib import Path

DERIN = (4, 8, 12, 16, 24, 32)
GENIS = (100, 200, 400, 800, 1600)
# Her delik tam32 alıp tam32 verir. Koşulun yapı soneki kapalıdır.
SAR = {
    "ayraç": "(@)", "eksi": "(- @)", "tümle": "(~ @)",
    "çağrı": "f(@)", "uyarlama": "kim::<tam32>(@)", "olarak": "(@ olarak tam32)",
    "dizi": "([@])[0]", "indis": "([1])[@ % 1]",
    "yapı": "(S { a: @ }).a", "yöntem": "(S { a: 1 }).ekle(@)",
    "kapanış": "(|| { ver @; })()", "lambda": "(|y: tam32| @)(1)",
    "eşleş": "(|| { eşleş 1 { _ => { ver @; } } })()",
    "koşul": "(|| { eğer doğru { ver @; } değilse { ver 0; } })()",
    "değil": "değil (@ == 0)",
    "ve": "(@ == 0) ve doğru",
    "veya": "(@ == 0) veya yanlış",
}
for ad, op in zip("artı çıkar çarp böl kalan sol sağ bitve bitveya özelveya".split(), "+ - * / % << >> & | ^".split()):
    SAR[ad] = f"(@ {op} 1)"
for ad, op in zip("eşit farklı az çok küçük büyük".split(), "== != < > <= >=".split()):
    SAR[ad] = f"@ {op} 1"

MANTIK = tuple("değil ve veya eşit farklı az çok küçük büyük".split())
for ad in MANTIK:
    SAR[ad] = "(|| { eğer " + SAR[ad] + " { ver 1; } ver 0; })()"

ON = """yapı S { a: tam32; }
uygula S { işlev ekle(kendin, b: tam32) -> tam32 { ver kendin.a + b; } }
işlev f(z: tam32) -> tam32 { ver z; }
işlev kim<T>(z: T) -> T { ver z; }
"""
DEYIM = {
    "blok": "{ @ }", "eğer": "eğer doğru { @ }",
    "değilse": "eğer yanlış {} değilse { @ }", "iken": "iken yanlış { @ }",
    "için": "için v#: [1] { @ }", "kol": "eşleş 1 { 0 => {} _ => { @ } }",
    "bağ": "değişken x# = 1;", "atama": "x = 1;", "ifade": "f(1);",
    "alan_atama": "s.a = 1;", "indis_atama": "d[0] = 1;",
    "ver": "eğer yanlış { ver 1; }",
    "desen_ad": "eşleş 1 { z# => { @ } }",
    "desen_yapı": "eşleş s { S { a } => { @ } }",
    "desen_yol": "eşleş r { R::A(z#) => { @ } _ => {} }",
    "desen_sabit": "eşleş 1 { 1 => { @ } _ => {} }",
    "desen_değer": "eşleş o { değer(z#) => { @ } hiç => {} }",
    "desen_tamam": "eşleş u { tamam(z#) => { @ } hata(e#) => {} }",
    "kol_ifade": "eşleş 1 { _ => f(1); }",
}
YEREL = """değişken x = 1; değişken s = S { a: 1 }; değişken d = [1];
değişken r = R::A(1); değişken o: seçimlik<tam32> = değer(1);
değişken u: sonuç<tam32, tam32> = tamam(1);
"""
TIP = {
    "dizi_tip": "Dizi<@>", "seçimlik": "seçimlik<@>", "sonuç": "sonuç<@,tam32>",
    "işlev_tip": "işlev(@) -> tam32", "kutu": "Kutu<@>",
    "ödünç": "& @", "yazılır": "&değişken @", "sabit_süre": "sabitsüre<@>",
}
TANIM = {
    "modül": "modül m# { genel işlev f() -> tam32 { ver 1; } }",
    "dışa": "dışa işlev f#() -> tam32 { ver 1; }",
    "işlev": "işlev f#() -> tam32 { ver 1; }",
    "genel": "genel işlev f#() -> tam32 { ver 1; }",
    "gerçekzamanlı": "gerçekzamanlı işlev f#() -> tam32 { ver 1; }",
    "sabit": "sabit A#: tam32 = 1;", "küresel": "küresel değişken a#: tam32 = 1;",
    "yapılar": "yapı S# { a: tam32; }", "opak": "yapı opak S# { genel a: tam32; }",
    "çeşit": "çeşit R# { A(tam32), B }",
    "özellik": "özellik O# { işlev oku(&kendin) -> tam32; }",
    "uygula": "yapı S# { a: tam32; } uygula S# { işlev oku(&kendin) -> tam32 { ver kendin.a; } }",
}
ATOM = dict(zip("tam kesir metin ham karakter doğru yanlış ad".split(),
                ["42", "1.5", '"a"', 'r"a"', "'a'", "doğru", "yanlış", "x"]))
LISTE = ("alanlar", "varyantlar", "parametreler", "argümanlar", "elemanlar", "kollar")
EK = ("iç_dizi", "iç_değer", "iç_tamam", "iç_hata", "desen_iç", "somut", "genel_zincir",
      "sınır", "modüller", "kullan")
YENI = ("alıntı", "değişebilir", "vektör", "imha", "tüket", "boş_tip", "karşılıklı")
ADLAR = (*YENI, *SAR, *DEYIM, *TIP, *TANIM, *ATOM, *LISTE, *EK)


def sar(kaliplar, n, ic):
    for i in reversed(range(n)):
        ic = kaliplar[i % len(kaliplar)].replace("#", str(i)).replace("@", ic)
    return ic


def kaynak(ad, n, derin, hata=False):
    """Ana kaynak ve bağımlılıklar. İkizde yalnız son dönüşün tipi değişir."""
    on = govde = ""
    moduller = {}
    adlar = ad.split("+")
    ilk = adlar[0]
    adet = 1 if derin else n
    kat = n if derin else 1
    if ilk in SAR:
        on = ON
        ifade = sar([SAR[a] for a in adlar], kat, "1")
        govde = f"{ifade};\n" * adet
    elif ilk in DEYIM:
        on = ON + "çeşit R { A(tam32), B }\n"
        kalip = DEYIM[ilk]
        if derin and "@" in kalip:
            govde = sar([DEYIM[a] for a in adlar], n, "x = 2;")
        else:
            govde = "".join(kalip.replace("#", str(i)).replace("@", "x = 2;") + "\n" for i in range(n))
            if derin:
                govde = "eğer doğru { " + kalip + " @ }"
                govde = sar([govde], n, "")
        govde = YEREL + govde
    elif ilk in TIP:
        t = sar([TIP[a] for a in adlar], kat, "tam32")
        if ad == "sabit_süre":
            t = sar(["Dizi<@>"], kat-1, "sabitsüre<tam32>")
        on = "yapı Kutu<T> { a: T; }\n" + "".join(
            f"işlev oku{i}(v: {t}) {{ }}\n" for i in range(adet))
    elif ad in TANIM:
        for i in range(n):
            satir = TANIM[ad].replace("#", str(i))
            if derin and i:
                once = str(i - 1)
                if ad == "modül":
                    satir = "modül m" + str(i) + " { " + on + " }"
                    on = ""
                elif "işlev f" in satir:
                    satir = satir.replace("ver 1;", f"ver f{once}();")
                elif ad in ("yapılar", "opak", "çeşit"):
                    satir = satir.replace("tam32", ("R" if ad == "çeşit" else "S") + once)
                elif ad == "sabit":
                    satir = satir.replace("= 1", "= A" + once)
            on += satir + "\n"
    elif ad in ATOM:
        govde = "değişken x = 1;\n"
        kalip = f"değişken v# = {ATOM[ad]};"
        govde += (sar(["eğer doğru { " + kalip + " @ }"], n, "") if derin else
                  "".join(kalip.replace("#", str(i)) + "\n" for i in range(n)))
    elif ad in LISTE:
        if derin:
            es = dict(zip(LISTE, ("yapılar", "çeşit", "kutu", "çağrı", "iç_dizi", "kol")))
            return kaynak(es[ad], n, True, hata)
        if ad == "alanlar":
            on = "yapı G { " + "".join(f"x{i}: tam32; " for i in range(n)) + "}\n"
            govde = "değişken g = G { " + ", ".join(f"x{i}: 1" for i in range(n)) + " };"
        elif ad == "varyantlar":
            # T052 tek çeşitte en fazla 256 varyanta izin verir.
            for j in range(0, n, 200):
                on += f"çeşit E{j} {{ " + ", ".join(f"A{i}" for i in range(j, min(n, j+200))) + " }\n"
        elif ad in ("parametreler", "argümanlar"):
            on = "işlev oku(" + ", ".join(f"x{i}: tam32" for i in range(n)) + ") {}\n"
            if ad == "argümanlar":
                govde = "oku(" + ", ".join(["1"] * n) + ");"
        elif ad == "elemanlar":
            govde = "değişken d = [" + ", ".join(["1"] * n) + "];"
        else:
            govde = "eşleş 0 { " + "".join(f"{i} => {{}} " for i in range(n)) + "_ => {} }"
    elif ad.startswith("iç_") or ad == "desen_iç":
        tip, ifade = {
            "iç_dizi": ("Dizi<@>", "[@]"), "iç_tamam": ("sonuç<@,tam32>", "tamam(@)"),
            "iç_hata": ("sonuç<tam32,@>", "hata(@)"),
        }.get(ad, ("seçimlik<@>", "değer(@)"))
        t = sar([tip], kat, "tam32")
        e = sar([ifade], kat, "1")
        for i in range(adet):
            govde += f"değişken a{i}: {t} = {e};\n"
            if ad == "desen_iç":
                govde += f"eşleş a{i} {{ {sar([ifade], kat, 'z')} => {{}} _ => {{}} }}\n"
    elif ad in ("alıntı", "değişebilir", "vektör", "imha", "tüket", "boş_tip"):
        # Tek kullanımlık verinin tüketim ve bırakma yollarını ayrı sına.
        satir = {
            "alıntı": "değişken r# = &x; değişken y# = *r#;",
            "değişebilir": "değişken r# = &değişken x; değişken y# = *r#;",
            "vektör": "değişken v#: vektör<tam32, 4> = vektor_doldur(1);",
            # Ayrı doğrusal değer bırakma deneyi.
            "imha": "// Bu değer yalnız bir kez bırakılır.\ndeğişken t#: tekkez<tam32> = tekkez_olustur(1); imha(t#);",
            # Ayrı doğrusal değer tüketme deneyi.
            "tüket": "// Bu değer yalnız bir kez tüketilir.\ndeğişken t#: tekkez<tam32> = tekkez_olustur(1); kullan(t#);",
            "boş_tip": "eğer yanlış { ver; }",
        }[ad]
        govde = "değişken x = 1;\n"
        if derin:
            govde += sar(["eğer doğru { " + satir + " @ }"], n, "")
        else:
            govde += "".join(satir.replace("#", str(i)) + "\n" for i in range(n))
        if ad == "boş_tip":
            on, govde = "işlev dur() -> boş { " + govde + " }\n", "dur();"
    elif ad == "karşılıklı":
        for i in range(n):
            diger = (i + 1) % n if derin else (i ^ 1) % n
            on += (f"işlev g{i}<T>(x: T, s: tam32) -> T {{ eğer s == 0 {{ ver x; }} "
                   f"ver g{diger}::<T>(x, s - 1); }}\n")
            if not derin or i == 0:
                govde += f"g{i}::<tam32>(1, 2);\n"
    elif ad == "somut":
        on = ON
        for i in range(n):
            on += f"yapı N{i} {{ x: tam32; }}\n"
            govde += f"kim(N{i} {{ x: 1 }});\n"
    elif ad in ("genel_zincir", "sınır"):
        sinir = ""
        if ad == "sınır":
            on = "özellik O { işlev oku(kendin) -> tam32; } uygula O için tam32 { işlev oku(kendin) -> tam32 { ver kendin; } }\n"
            sinir = ": O"
        for i in range(n):
            e = f"f{i-1}::<T>(x)" if derin and i else "x"
            on += f"işlev f{i}<T{sinir}>(x: T) -> T {{ ver {e}; }}\n"
            if not derin or i == n-1:
                govde += f"f{i}::<tam32>(1);\n"
    elif ad in ("modüller", "kullan"):
        for i in range(n):
            zincir = ad == "kullan" and i
            bag = f"kullan m{i-1};\n" if zincir else ""
            e = f"m{i-1}::oku()" if zincir else "1"
            moduller[f"m{i}.kem"] = bag + f"genel işlev oku() -> tam32 {{ ver {e}; }}\n"
            if ad == "modüller" or i == n-1:
                on += f"kullan m{i};\n"
                govde += f"m{i}::oku();\n"
    else:
        raise ValueError(ad)
    son = "doğru" if hata else "0"
    return {"ana.kem": on + "işlev main() -> tam32 {\n" + govde + "\nver " + son + ";\n}\n", **moduller}


def yaz(d, kaynaklar):
    for ad, metin in kaynaklar.items():
        (Path(d) / ad).write_text(metin, encoding="utf-8", newline="")
    return Path(d) / "ana.kem"


def ikililer():
    """Aynı deliğe girebilen iki biçimin her iki sıradaki bütün çiftleri."""
    for grup in (SAR, [k for k, v in DEYIM.items() if "@" in v],
                 [k for k in TIP if k != "sabit_süre"]):
        for a, b in combinations(grup, 2):
            yield a + "+" + b
            yield b + "+" + a
