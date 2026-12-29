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
            yield Durum(yer, t, "aç", t, b, a, f"DT-BEL-001,{kural},{dt}", "", "", aile="yazma")
        for yer, dt in YONTEM.items():
            tani = neden = ""
            if yer == "alıcı_sabit":
                tani, neden = "T022", "sabit üzerinde değiştiren yöntem"
            if yer == "alıcı_öğe":
                neden = "öğeye açık değişebilir başvuru yasak, örtük alıcı belirtilmiyor"
            kurallar = dict.fromkeys(("DT-BEL-001", "DT-TIP-006", kural, dt))
            yield Durum(yer, t, "değiştir", t, b, a, ",".join(kurallar), tani, neden, aile="yazma")


def beklenen(d):
    # Her gözlem ayrı bir sütun. Ağırlıklı toplam iki hatayı birbirine sildirebilir.
    n = d.ilk if d.islem == "aç" else d.yeni
    return f"{n} {n}"


def onsoz(grup):
    t = grup[0].tur
    ata = "güvensiz { *kendin = n; } ver *kendin;"
    satirlar = [f"yapı Kap {{ sol: tam32; v: {t}; sağ: tam32; }}",
                f"uygula {t} {{ işlev koy(&değişken kendin, n: {t}) -> {t} {{ {ata} }} }}"]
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
    if d.islem == "aç":
        def oku(r):
            return f"yaz_tam64((*{r}) olarak tam64); yaz_karakter(' ');"
        if y == "yerel":
            islem = "yaz_tam64(x olarak tam64); yaz_karakter(' ');"
        else:
            destek, islem = bagla(d, ad, oku)
        return f"{destek}\nişlev {ad}() -> tam64 {{ {bas} {islem} ver x olarak tam64; }}"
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
    govde = f"{bas} {islem} yaz_tam64(yol olarak tam64); yaz_karakter(' '); ver {x} olarak tam64;"
    if y == "alıcı_küresel":
        govde = "güvensiz { " + govde + " }"
    return f"{destek}\nişlev {ad}() -> tam64 {{ {govde} }}"
