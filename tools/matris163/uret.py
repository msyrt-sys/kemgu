"""Her grupta tek somut tip, her satırda iki bağımsız çağrı."""

from dataclasses import replace

from model import aileler


def olcu(t, x):
    if t == "üçlü":
        return x[0] * 101 + x[1] + x[2] * 7
    if t == "dizi":
        return x[0] + 101 * len(x) + (x[-1] if len(x) > 1 else 0)
    if t == "metin":
        return int.from_bytes(x.encode("ascii"), "big")
    if t == "karakter":
        return ord(x)
    if t.startswith("kesirli"):
        return int(x * 4)
    return int(x)


def beklenen(d):
    if d.aile:
        return aileler()[d.aile].beklenen(d)
    t, i, a, b = d.tip, d.islem, d.ilk, d.yeni
    if i == "ata":
        return olcu(t, b)
    if i == "alan_yaz":
        return olcu(t, [a[0], 73, a[2]] if t == "üçlü" else 73)
    if i == "kopya":
        if d.ek and t == "dizi":
            # DT-BEL-001: iki başlık aynı boyu ve öğeleri gösterir.
            return 4 * olcu(t, a + [73])
        if d.alan_kopyasi:
            b = [a[0], 73, a[2]] if t == "üçlü" else 73
        return olcu(t, a) * 3 + olcu(t, b)
    if i == "büyüt":
        return olcu(t, a + [73])
    if i == "olarak":
        n = ord(a) if t == "karakter" else int(a)
        return (n + 2**31) % 2**32 - 2**31
    if i == "aritmetik":
        if t.startswith("kesirli"):
            return olcu(t, a / b)
        return (-1 if a < 0 else 1) * (abs(a) // b)
    if i == "sırala":
        return int(a < b)
    if i in {"eşit", "farklı"}:
        # Ek havuz iki işlemin de doğruluk değerini değiştirir.
        es = (i == "eşit" or t == "metin") != d.ek
        sag = a if es else b
        return int(a == sag if i == "eşit" else a != sag)
    if i == "ve":
        return int(a and True)
    if i == "veya":
        return int(a or False)
    return olcu(t, a)


def literal(t, a):
    if t == "metin":
        return f'metin_birlestir("{a[:1]}", "{a[1:]}")'
    if t == "karakter":
        return f"'{a}'"
    if t == "mantıksal":
        return "doğru" if a else "yanlış"
    if t == "üçlü":
        return f"Üçlü {{ sol: {a[0]}, orta: {a[1]}, sağ: {a[2]} }}"
    if t == "kutu":
        return f"Kutu {{ orta: {a} }}"
    if t == "dizi":
        return f"[{a[0]}]"
    ad = {"seçim": "değer", "sonuç": "tamam", "çeşit": "Olay::Gel"}.get(t)
    return f"{ad}({a})" if ad else str(a)


def ayir(t, x):
    desen = {"seçim": "değer(n)", "sonuç": "tamam(n)", "çeşit": "Olay::Gel(n)"}
    if t in desen:
        return f"eşleş {x} {{ {desen[t]} => {{ ver n olarak tam64; }} _ => {{ ver -901; }} }}"
    if t == "üçlü":
        return (f"eşleş {x} {{ Üçlü {{ sol, orta, sağ }} => {{ "
                "ver (sol olarak tam64) * 101 + orta + (sağ olarak tam64) * 7; } _ => { ver -902; } }")
    if t == "kutu":
        return f"eşleş {x} {{ Kutu {{ orta }} => {{ ver orta; }} _ => {{ ver -903; }} }}"
    return f"eşleş {x} {{ n => {{ ver ölç(n); }} }}"


def olcum(t):
    if t in {"seçim", "sonuç", "çeşit"}:
        return ayir(t, "x")
    if t == "dizi":
        return ("değişken n = dizi_boyut(x); değişken s = x[0] + (n olarak tam64) * 101; "
                "eğer n > 1 { s = s + x[n - 1]; } ver s;")
    if t.startswith("kesirli"):
        return "ver (x * 4.0) olarak tam64;"
    return {
        "metin": ("değişken s: tam64 = 0; değişken n = 0; iken n < metin_uzunluk(x) { "
                  "s = s * 256 + (metin_bayt(x, n) olarak tam64); n = n + 1; } ver s;"),
        "mantıksal": "ver bitçe(x);",
        "üçlü": "ver (x.sol olarak tam64) * 101 + x.orta + (x.sağ olarak tam64) * 7;",
        "kutu": "ver x.orta;",
    }.get(t, "ver x olarak tam64;")


def islem(d, x):
    i, t, tur = d.islem, d.tip, d.tur
    if i in {"ata", "kopya"}:
        once = f"değişken eski: {tur} = {x}; " if i == "kopya" else ""
        sonra = "ölç(eski) * 3 + " if once else ""
        ata = f"{x} = y;"
        if d.yer == "değişir":
            ata = "güvensiz { *r = y; }"
        if d.ek and i == "kopya":
            hedef = "r" if d.yer == "değişir" else x
            if t == "dizi":
                ata = f"dizi_ekle({hedef}, 73);"
            elif d.alan_kopyasi:
                ata = f"{hedef}.orta = 73;"
        return f"{once}{ata} ver {sonra}ölç({x});"
    if i == "alan_yaz":
        hedef = "r" if d.yer in {"başvuru", "değişir"} else x
        return f"{hedef}.orta = 73; ver ölç({x});"
    if i == "eşleş":
        return ayir(t, x)
    if i == "ekle":
        return f"değişken z: Dizi<{tur}> = []; dizi_ekle(z, {x}); ver ölç(z[0]);"
    if i == "büyüt":
        hedef = {"başvuru": "r", "değişir": "r", "çift": "(*p)"}.get(d.yer, x)
        if t == "dizi" and d.yer in {"dönüş", "modül"}:
            # İkinci çağrı başka dizi yaratır. Paylaşılan başlığı çağırandan gözle.
            yol = "kaynak::" if d.yer == "modül" else ""
            return (f"değişken asıl: {tur} = {literal(t, d.ilk)}; "
                    f"dizi_ekle({yol}ilet(asıl), 73); ver ölç(asıl);")
        return f"dizi_ekle({hedef}, 73); ver ölç({x});"
    if i in {"eşit", "farklı", "sırala", "ve", "veya"}:
        op = {"eşit": "==", "farklı": "!=", "sırala": "<", "ve": "ve", "veya": "veya"}[i]
        sag = {"ve": "doğru", "veya": "yanlış"}.get(i, "y")
        return f"ver bitçe({x} {op} {sag});"
    if i == "olarak":
        return f"ver ({x} olarak tam32) olarak tam64;"
    ifade = {"oku": x, "aritmetik": f"{x} / y", "işlev": f"özdeş({x})",
             "değerle": f"taşı({x})", "başvuruyla": f"göster(&{x})",
             "yöntem": f"{x}.yansıt()"}[i]
    return f"ver ölç({ifade});"


def genel(d, ad, a, b):
    # İşlemin kendisi T üzerinde yapılır. Yalnız ölçüm somut çağrıda.
    i, tur = d.islem, d.tur
    kosul = i in {"eşit", "farklı", "sırala"}
    sonuc = "mantıksal" if kosul else "T"
    if i == "ekle":
        govde = "değişken z: Dizi<T> = []; dizi_ekle(z, x); ver z[0];"
    elif i == "eşleş":
        govde = "eşleş x { n => { ver n; } }"
    elif d.sinif == "belirsiz" and i not in {"aritmetik", "sırala"}:
        # Bunlar tanım için sorudur. Kabulü ya da sonucu başarı sayma.
        sonuc, govde = {
            "ata": ("T", "x = y; ver x;"),
            "kopya": ("T", "değişken eski = x; x = y; ver eski;"),
            "alan_yaz": ("T", "x.orta = 73; ver x;"),
            "büyüt": ("T", "dizi_ekle(x, 73); ver x;"),
            "olarak": ("tam32", "ver x olarak tam32;"),
            "ve": ("mantıksal", "ver x ve doğru;"),
            "veya": ("mantıksal", "ver x veya yanlış;"),
        }[i]
    else:
        ifade = {"oku": "x", "işlev": "özdeş(x)", "değerle": "geç(x)",
                 "başvuruyla": "aç(&x)", "yöntem": "x.yansıt()", "aritmetik": "x / y",
                 "eşit": "x == y", "farklı": "x != y", "sırala": "x < y"}[i]
        govde = f"ver {ifade};"
    yardim = f"işlev genel{ad}<T>(x: T, y: T) -> {sonuc} {{ {govde} }}"
    if i == "olarak":
        return yardim, f"değişken x: {tur} = {a}; değişken y: {tur} = {b}; ver genel{ad}(x, y) olarak tam64;"
    islev = "bitçe" if sonuc == "mantıksal" else "ölç"
    return yardim, f"değişken x: {tur} = {a}; değişken y: {tur} = {b}; ver {islev}(genel{ad}(x, y));"


def ornek(d, ad):
    y, t, tur = d.yer, d.tip, d.tur
    a = literal(t, d.ilk)
    ayni = d.islem == "eşit" or (t == "metin" and d.islem == "farklı")
    if d.ek and d.islem in {"eşit", "farklı"}:
        ayni = not ayni
    b = literal(t, d.ilk if ayni else d.yeni)
    ilk = f"değişken x: {tur} = {a}; "
    sag = f"değişken y: {tur} = {b}; "
    destek = ""
    konum = {"alan": "k.v", "iç_alan": "u.k.v", "öğe": "s[0]", "öğe_alanı": "s[0].v",
             "başvuru": "(*r)", "değişir": "(*r)", "çift": "(*(*p))",
             "alıcı": "kendin", "dönüş": "getir()", "modül": "kaynak::getir()"}
    if y == "generic":
        destek, govde = genel(d, ad, a, b)
    else:
        konum["küresel"] = f"x{ad}"
        e = islem(d, konum.get(y, "x"))
        if y == "parametre":
            destek = f"işlev bak{ad}(x: {tur}) -> tam64 {{ {sag}{e} }}"
            govde = ilk + f"ver bak{ad}(x);"
        elif y == "küresel":
            başlangıç = f'"{d.ilk}"' if t == "metin" else a
            destek = f"küresel değişken x{ad}: {tur} = {başlangıç};"
            govde = sag + "güvensiz { " + e + " }"
        elif y in {"yük", "iç_yük"}:
            tip, kur, desen = f"seçimlik<{tur}>", "değer(v)", "değer(x)"
            if y == "iç_yük":
                tip, kur, desen = f"seçimlik<{tip}>", f"değer({kur})", f"değer({desen})"
            govde = (f"değişken v: {tur} = {a}; değişken zarf: {tip} = {kur}; "
                     f"eşleş zarf {{ {desen} => {{ {sag}{e} }} _ => {{ ver -911; }} }}")
        elif y == "tur":
            govde = (f"değişken v: {tur} = {a}; değişken liste: Dizi<{tur}> = [v]; "
                     f"için x: liste {{ {sag}{e} }} ver -912;")
        elif y in {"lambda", "yakalama"}:
            par, deger = (f"x: {tur}", "v") if y == "lambda" else ("q: tam32", "0")
            on = f"değişken v: {tur} = {a}; " if y == "lambda" else ilk
            govde = on + f"değişken f = |{par}| {{ {sag}{e} }}; ver f({deger});"
        elif y == "alıcı":
            destek = f"uygula {tur} {{ işlev bak{ad}(kendin) -> tam64 {{ {sag}{e} }} }}"
            govde = ilk + f"ver x.bak{ad}();"
        else:
            on = {
                "yerel": ilk, "alan": ilk + "değişken k = Kap { v: x }; ",
                "iç_alan": ilk + "değişken u = Üst { k: Kap { v: x } }; ",
                "öğe": ilk + f"değişken s: Dizi<{tur}> = [x]; ",
                "öğe_alanı": ilk + "değişken s: Dizi<Kap> = [Kap { v: x }]; ",
                "başvuru": ilk + "değişken r = &x; ",
                "değişir": ilk + "değişken r = &değişken x; ",
                "çift": ilk + "değişken r = &x; değişken p = &r; ",
                "dönüş": "", "modül": "",
            }[y]
            govde = on + sag + e
    return f"{destek}\nişlev {ad}() -> tam64 {{ {govde} }}"


def program(grup):
    d = grup[0]
    tur, t = d.tur, d.tip
    if d.aile:
        aile = aileler()[d.aile]
        return birlestir(grup, aile.onsoz(grup), aile.ornek)
    satirlar = [s for s in (
        {"üçlü": "yapı Üçlü { sol: tam32; orta: tam64; sağ: tam32; }",
         "kutu": "yapı Kutu<T> { orta: T; }",
         "çeşit": "çeşit Olay { Gel(tam64), Git }"}.get(t),
        f"yapı Kap {{ v: {tur}; }}", "yapı Üst { k: Kap; }",
        "işlev bitçe(x: mantıksal) -> tam64 { eğer x { ver 1; } ver 0; }",
        f"işlev ölç(x: {tur}) -> tam64 {{ {olcum(t)} }}",
        "işlev özdeş<T>(v: T) -> T { ver v; }",
        "işlev geç<T>(v: T) -> T { ver v; }",
        "işlev aç<T>(v: &T) -> T { ver *v; }",
        f"işlev taşı(v: {tur}) -> {tur} {{ ver v; }}",
        f"işlev göster(v: &{tur}) -> {tur} {{ ver *v; }}",
    ) if s]
    getir = f"işlev getir() -> {tur} {{ değişken a: {tur} = {literal(t, d.ilk)}; ver a; }}"
    ilet = f"işlev ilet(v: {tur}) -> {tur} {{ ver v; }}"
    if any(k.yer == "dönüş" for k in grup):
        satirlar.extend([getir, ilet])
    if any(k.yer == "modül" for k in grup):
        satirlar.append(f"modül kaynak {{ genel {getir} genel {ilet} }}")
    if any(k.islem == "yöntem" for k in grup):
        satirlar.append(f"uygula {tur} {{ işlev yansıt(kendin) -> {tur} {{ ver kendin; }} }}")
    return birlestir(grup, satirlar, ornek)


def birlestir(grup, satirlar, yaz):
    d = grup[0]
    ana = ["işlev main() -> tam32 {"]
    for n, k in enumerate(grup):
        if (k.aile, k.tip, k.tur) != (d.aile, d.tip, d.tur):
            raise ValueError(k.ad)
        satirlar.extend([f"// {k.ad}", yaz(k, f"dene{n}")])
        if k.sinif == "geçerli":
            satirlar.append(yaz(replace(k, yer="yerel"), f"ikiz{n}"))
            ana.append(f"yaz_tam64(dene{n}()); yaz_karakter(' '); yazdir_tam64(ikiz{n}());")
        else:
            ana.append(f"yazdir_tam64(dene{n}());")
    return "\n".join(satirlar + ana + ["ver 0;", "}", ""])
