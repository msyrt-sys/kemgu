"""Mevcut şerit işlemleriyle yazılan KEMGU başvuru işlevleri."""
TAMLAR = tuple(f"{isaret}tam{bit}" for bit in (8, 16, 32, 64) for isaret in ("", "d"))
KESIRLER = ("kesirli32", "kesirli64")
TIPLER = (*TAMLAR, *KESIRLER, "mantıksal")
BOYLAR = (2, 4, 8, 16, 32, 64)


def vek(t, n):
    if t not in TIPLER or n not in BOYLAR:
        raise ValueError((t, n))
    return f"vektör<{t}, {n}>"


def kur(ad, parametre, t, degerler):
    """Sabit şeritleri açık yaz. İlk şeritle doldur, kalanını yerleştir."""
    v = vek(t, len(degerler))
    satir = [f"işlev {ad}({parametre}) -> {v} {{",
             f"    değişken r: {v} = vektor_doldur({degerler[0]});"]
    for i, x in enumerate(degerler[1:], 1):
        satir.append(f"    r = vektor_eleman_yerlestir(r, {i}, {x});")
    return "\n".join([*satir, "    ver r;", "}\n"])


def karistir(ad, t, n, dizin):
    if len(dizin) != n or any(type(i) is not int or not 0 <= i < n for i in dizin):
        raise ValueError("Sabit şerit dizini geçersiz")
    return kur(ad, f"a: {vek(t, n)}", t, [f"vektor_eleman(a, {i})" for i in dizin])


def yarilar(t, n, ek=""):
    v, y = vek(t, n), vek(t, n//2)
    kod = ""
    for ad, bas in (("alt", 0), ("ust", n//2)):
        kod += kur("vektor_"+ad+ek, f"a: {v}", t,
                   [f"vektor_eleman(a, {i})" for i in range(bas, bas+n//2)])
    return kod + kur("vektor_birlestir"+ek, f"a: {y}, b: {y}", t,
                     [f"vektor_eleman({x}, {i})" for x in "ab" for i in range(n//2)])


def donustur(ad, t, u, n):
    # E004 olan doğrudan daraltmaları iki ayrı dönüşümle gizleme.
    if (t not in TIPLER[:-1] or u not in TIPLER[:-1] or
            (t in ("tam64", "dtam64") and u in TAMLAR[:4]) or
            (t == "kesirli64" and u == "kesirli32")):
        raise ValueError((t, u))
    return kur(ad, f"a: {vek(t, n)}", u,
               [f"vektor_eleman(a, {i}) olarak {u}" for i in range(n)])


def tablo():
    # Dizin, şerit erişimine gitmez. Hiçbir değerle eşleşmeyen sonuç sıfır kalır.
    v = vek("dtam8", 16)
    satir = [f"işlev vektor_tablo(a: {v}, d: {v}) -> {v} {{",
             f"    değişken r: {v} = vektor_doldur(0);"]
    for i in range(16):
        satir += [f"    değişken k{i}: {v} = vektor_doldur({i});",
                  f"    değişken z{i}: {v} = vektor_doldur(vektor_eleman(a, {i}));",
                  f"    r = vektor_sec(vektor_esit(d, k{i}), z{i}, r);"]
    return "\n".join([*satir, "    ver r;", "}\n"])


def maske(n, ek=""):
    m, v = vek("mantıksal", n), vek("dtam8", n)
    t = f"dtam{max(n, 8)}"
    agirlik = kur("agirlik"+ek, "", t, [f"(1 olarak {t}) << {i}" for i in range(n)])
    return agirlik + f"""
işlev vektor_maske{ek}(a: {m}) -> dtam64 {{
    değişken sifir: {vek(t, n)} = vektor_doldur(0);
    ver vektor_topla(vektor_sec(a, agirlik{ek}(), sifir)) olarak dtam64;
}}
işlev vektor_bit_say{ek}(a: {m}) -> tam32 {{
    değişken bir: {v} = vektor_doldur(1);
    değişken sifir: {v} = vektor_doldur(0);
    ver vektor_topla(vektor_sec(a, bir, sifir)) olarak tam32;
}}
"""


def temel():
    return (donustur("genis191", "tam32", "tam64", 4) +
            donustur("dar191", "dtam32", "tam8", 4) +
            donustur("kesir191", "kesirli32", "tam32", 4) +
            yarilar("dtam8", 16) + karistir("vektor_karistir", "dtam8", 16, range(15, -1, -1))
            + tablo() + maske(16))


def kaydir(adim):
    """Süzmede sağdan boşalan şeritler okunmaz. Kaynakların tümü sabittir."""
    v = vek("dtam8", 16)
    satir = [f"işlev kaydir{adim}(a: {v}) -> {v} {{", "    değişken r = a;"]
    for j in range(16-adim):
        satir.append(f"    r = vektor_eleman_yerlestir(r, {j}, vektor_eleman(a, {j+adim}));")
    return "\n".join([*satir, "    ver r;", "}\n"])
