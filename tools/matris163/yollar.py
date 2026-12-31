"""Değiştiren yöntem alıcısının okuduğu yerle çağıranın yerini karşılaştır."""

from model import Durum

YOL = {
    "çift_değişir": "DT-BEL-001",
    "alan_başvurusu": "DT-TIP-004",
    "eşleş_başvurusu": "DT-TIP-007",
    "yük_başvurusu": "DT-TIP-007",
    "tur_başvurusu": "DT-SOZDIZIM-002",
    "modül_başvurusu": "DT-MOD-002",
}

YONTEM = {
    "alıcı_yerel": "DT-TIP-001",
    "alıcı_alan": "DT-TIP-004",
    "alıcı_öğe": "DT-BEL-001",
    "alıcı_küresel": "DT-BEL-004",
    "alıcı_generic": "DT-TIP-006",
    "alıcı_varsayılan": "DT-TIP-010",
    "alıcı_sabit": "DT-SOZDIZIM-003",
}


def durumlar(tipler):
    for t in ("tam8", "tam64", "dtam64"):
        _, kural, a, b = tipler[t]
        for yer, dt in YOL.items():
            for i in ("aç", "bütün", "iki_yaz", "kopyala", "ikinci", "çağır"):
                kurallar = dict.fromkeys(("DT-BEL-001", "DT-SOZDIZIM-001", kural, dt))
                if i == "çağır":
                    kurallar["DT-TIP-006"] = None
                yield Durum(yer, t, i, t, b, a, ",".join(kurallar), "", "", aile="yazma")
        for yer, dt in YONTEM.items():
            tani = neden = ""
            if yer == "alıcı_sabit":
                tani, neden = "T022", "sabit üzerinde değiştiren yöntem"
            if yer == "alıcı_öğe":
                neden = "öğeye açık değişebilir başvuru yasak, örtük alıcı belirtilmiyor"
            kurallar = dict.fromkeys(("DT-BEL-001", "DT-TIP-006", kural, dt))
            yield Durum(yer, t, "değiştir", t, b, a, ",".join(kurallar), tani, neden, aile="yazma")


    for yer, dt in YOL.items():
        temel = ("DT-BEL-001", "DT-TIP-004", "DT-SOZDIZIM-001", dt)
        for i in ("alan", "iç_alan", "bütün", "kopyala", "ikinci", "iki_yaz", "çağır", "öğe"):
            t = "Dizi<tam64>" if i == "öğe" else "Kayıt"
            kurallar = dict.fromkeys(temel + (("DT-TIP-006",) if i == "çağır" else ()))
            yield Durum(yer, t, i, t, 13, 2**34 + 37, ",".join(kurallar), "", "", aile="yazma")


def beklenen(d):
    # Her gözlem ayrı bir sütun. Ağırlıklı toplam iki hatayı birbirine sildirebilir.
    n = d.ilk if d.islem == "aç" else d.yeni
    once = {"kopyala": f"{d.ilk} ", "iki_yaz": "29 "}.get(d.islem, "")
    ikinci = f"{n} " if d.islem == "ikinci" else ""
    return f"{once}{n} {ikinci}{n}"


def onsoz(grup):
    t = grup[0].tur
    ata = "güvensiz { *kendin = n; } ver *kendin;"
    satirlar = []
    if t == "Kayıt":
        satirlar.extend(["yapı İç { v: tam64; yan: tam32; }",
                         "yapı Kayıt { sol: tam32; orta: tam64; iç: İç; sağ: tam32; }",
                         "uygula Kayıt { işlev koy(&değişken kendin, n: tam64) { kendin.orta = n; } }"])
    elif t != "Dizi<tam64>":
        satirlar.extend([f"yapı Kap {{ sol: tam32; v: {t}; sağ: tam32; }}",
                         f"uygula {t} {{ işlev koy(&değişken kendin, n: {t}) -> {t} {{ {ata} }} }}"])
    if any(d.yer == "alıcı_generic" for d in grup):
        satirlar.append(f"uygula {t} {{ işlev seç<T>(&değişken kendin, n: {t}, iz: T) -> {t} {{ {ata} }} }}")
    if any(d.yer == "alıcı_varsayılan" for d in grup):
        imza = f"işlev yaz(&değişken kendin, n: {t}) -> {t}"
        satirlar.extend([
            f"özellik Yaz {{ {imza}; işlev aktar(&değişken kendin, n: {t}) -> {t} {{ ver kendin.yaz(n); }} }}",
            f"uygula Yaz için {t} {{ {imza} {{ {ata} }} }}"])
    if any(d.yer == "alan_başvurusu" for d in grup):
        satirlar.append(f"yapı Bağ {{ r: &değişken {t}; }}")
    return satirlar


def bagla(d, ad, eylem):
    # Gösterileni bağlama kapsamı içinden, özgünü kapsam kapandıktan sonra oku.
    t = d.tur
    on = "değişken r = &değişken x; "
    ifade = {"çift_değişir": "(*p)", "alan_başvurusu": "k.r"}.get(d.yer, "z")
    govde = eylem(ifade)
    if d.yer == "çift_değişir":
        return "", on + f"değişken p: &değişken &değişken {t} = &değişken r; " + govde
    if d.yer == "alan_başvurusu":
        return "", on + "değişken k = Bağ { r: r }; " + govde
    if d.yer == "eşleş_başvurusu":
        return "", f"eşleş &değişken x {{ z => {{ {govde} }} }}"
    if d.yer == "yük_başvurusu":
        return "", (on + f"değişken k: seçimlik<&değişken {t}> = değer(r); "
                    f"eşleş k {{ değer(z) => {{ {govde} }} _ => {{ ver -502; }} }}")
    if d.yer == "tur_başvurusu":
        return "", on + f"değişken s: Dizi<&değişken {t}> = [r]; için z: s {{ {govde} }}"
    if d.yer == "modül_başvurusu":
        return (f"modül m{ad} {{ genel işlev uygula_yol(z: &değişken {t}) {{ {govde} }} }}",
                f"m{ad}::uygula_yol(&değişken x);")
    raise ValueError(d.ad)


def ornek(d, ad):
    y, t, a, b = d.yer, d.tur, d.ilk, d.yeni
    destek = ""
    bas = f"değişken x: {t} = {a};"
    if d.islem != "değiştir":
        return yazma(d, ad)
    x = "x"
    if y == "alıcı_alan":
        x, bas = "k.v", f"değişken k = Kap {{ sol: 31, v: {a}, sağ: 47 }};"
    elif y == "alıcı_öğe":
        x, bas = "s[1]", f"değişken s: Dizi<{t}> = [31, {a}, 47];"
    elif y in ("alıcı_küresel", "alıcı_sabit"):
        x, bas = f"g{ad}", ""
        tur = "sabit" if y == "alıcı_sabit" else "küresel değişken"
        destek = f"{tur} {x}: {t} = {a};"
    cagri = {"alıcı_generic": f"seç::<tam32>({b}, 3)",
             "alıcı_varsayılan": f"aktar({b})"}.get(y, f"koy({b})")
    islem = f"değişken yol = {x}.{cagri};"
    if y == "yerel":
        islem = f"x = {b}; değişken yol = x;"
    if y == "alıcı_alan":
        islem += " eğer k.sol != 31 veya k.sağ != 47 { ver -501; }"
    elif y == "alıcı_öğe":
        islem += " eğer s[0] != 31 veya s[2] != 47 { ver -501; }"
    govde = f"{bas} {islem} yaz_tam64(yol olarak tam64); yaz_karakter(' '); ver {x} olarak tam64;"
    if y == "alıcı_küresel":
        govde = "güvensiz { " + govde + " }"
    return f"{destek}\nişlev {ad}() -> tam64 {{ {govde} }}"


def yazma(d, ad):
    i, t, n = d.islem, d.tur, d.yeni
    alan, ilk, yeni = "", str(d.ilk), str(n)
    komsu = ""
    if t == "Kayıt":
        ic = i == "iç_alan"
        alan = ".iç.v" if ic else ".orta"
        orta, v = (19, d.ilk) if ic else (d.ilk, 19)
        ilk = f"Kayıt {{ sol: 31, orta: {orta}, iç: İç {{ v: {v}, yan: 23 }}, sağ: 47 }}"
        yeni = f"Kayıt {{ sol: 53, orta: {n}, iç: İç {{ v: 59, yan: 61 }}, sağ: 67 }}"
        # Bütünü değiştirirken yeni komşuların da taşındığını doğrula.
        if i == "bütün":
            komsu = "x.sol != 53 veya x.iç.v != 59 veya x.iç.yan != 61 veya x.sağ != 67"
        else:
            diger = "x.orta" if ic else "x.iç.v"
            komsu = f"x.sol != 31 veya {diger} != 19 veya x.iç.yan != 23 veya x.sağ != 47"
    elif i == "öğe":
        alan, ilk = "[1]", f"[31, {d.ilk}, 47]"
        komsu = "x[0] != 31 veya x[2] != 47 veya dizi_boyut(x) != 3"

    def bas(x):
        return f"yaz_tam64(({x}) olarak tam64); yaz_karakter(' '); "

    def eylem(r):
        kok = f"(*{r})" if r else "x"
        hedef = r or "x"
        oku = hedef + alan if alan else kok

        def ata(s):
            if alan and i != "bütün":
                return f"{oku} = {s}; "
            return f"güvensiz {{ *{r} = {s}; }} " if r else f"x = {s}; "

        islem = ""
        if i == "kopyala":
            islem = f"değişken eski: {t} = {kok}; "
        if i == "iki_yaz":
            islem = ata(29) + bas(oku)
        if i == "çağır" and r:
            islem = f"{r}.koy({n}); "
        elif i != "aç":
            islem += ata(yeni if i == "bütün" else n)
        if i == "kopyala":
            islem += bas("eski" + alan)
        return islem + bas(oku)

    destek, islem = ("", eylem(None)) if d.yer == "yerel" else bagla(d, ad, eylem)
    govde = f"değişken x: {t} = {ilk}; "
    if i == "ikinci":
        govde += "değişken başka = &x; "
    govde += islem
    if i == "ikinci":
        govde += bas("başka" + alan if alan else "*başka")
    if komsu:
        govde += f"eğer {komsu} {{ yaz_tam64(-503); yaz_karakter(' '); }} "
    return f"{destek}\nişlev {ad}() -> tam64 {{ {govde} ver x{alan} olarak tam64; }}"
