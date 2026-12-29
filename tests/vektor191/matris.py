"""Şerit ve dönüşüm matrisi. Kâhin C'de, sınanan işlemler KEMGU'da."""
from islemler import (BOYLAR, TIPLER, KESIRLER, TAMLAR, donustur, karistir,
                      maske, tablo, vek, yarilar)

C_TIP = {t: ("u" if t.startswith("d") else "") + "int" + t.split("tam")[1] + "_t"
         for t in TAMLAR}
C_TIP.update(kesirli32="float", kesirli64="double", mantıksal="int32_t")


def kaynak():
    kod = [tablo(), """
işlev tablo191(a: Dizi<dtam8>, b: Dizi<dtam8>, s: Dizi<dtam8>) {
    değişken x: vektör<dtam8, 16> = vektor_yukle(a, 0);
    değişken y: vektör<dtam8, 16> = vektor_yukle(b, 0);
    vektor_sakla(s, 0, vektor_tablo(x, y));
}
"""]
    deney = []
    tipler = []
    for n in BOYLAR:
        kod.append(maske(n, str(n)))
        kod.append(f"""
işlev bit{n}(d: Dizi<mantıksal>, s: Dizi<dtam64>) -> dtam64 {{
    değişken a: {vek("mantıksal", n)} = vektor_yukle(d, 0);
    değişken b: dtam64 = vektor_bit_say{n}(a) olarak dtam64;
    eğer vektor_ve_azalt(a) {{ b = b + 128; }}
    eğer vektor_veya_azalt(a) {{ b = b + 256; }}
    değişken v: vektör<dtam64, 2> = vektor_doldur(b);
    vektor_sakla(s, 0, v);
    ver vektor_maske{n}(a);
}}
""")
        deney.append(f"BIT({n});")
        for j, t in enumerate(TIPLER):
            ek = f"_{j}_{n}"
            v = vek(t, n)
            # Son şerit iki kez seçilir. Bir permütasyonla sınırlı kalma.
            dizin = [n-1 if i == n-1 else n-1-i for i in range(n)]
            kod.append(karistir("vektor_karistir"+ek, t, n, dizin))
            yari = ""
            if n > 2:
                kod.append(yarilar(t, n, ek))
                yari = f"vektor_sakla(s, {n}, vektor_birlestir{ek}(vektor_ust{ek}(a), vektor_alt{ek}(a)));"
            kod.append(f"""
işlev sira{ek}(d: Dizi<{t}>, s: Dizi<{t}>) {{
    değişken a: {v} = vektor_yukle(d, 0);
    vektor_sakla(s, 0, vektor_karistir{ek}(a));
    {yari}
}}
""")
            if n == 2:
                tipler.append(f"SIRALAMA({C_TIP[t]}, {j})")
            deney.append(f"SIRA(sira{ek}, {j}, {n});")
            for k, u in enumerate(TIPLER[:-1]):
                if t == u or t == "mantıksal":
                    continue
                if (t in TAMLAR[6:] and u in TAMLAR[:4]) or (t, u) == KESIRLER[::-1]:
                    continue
                ad = f"cevir{ek}_{k}"
                kod.append(donustur("islem"+ad, t, u, n))
                kod.append(f"""
işlev {ad}(d: Dizi<{t}>, s: Dizi<{u}>) {{
    değişken a: {v} = vektor_yukle(d, 0);
    vektor_sakla(s, 0, islem{ad}(a));
}}
""")
                if n == 2:
                    tipler.append(f"DONUSUM({C_TIP[t]}, {C_TIP[u]}, {j}, {k})")
                deney.append(f"CEVIR({ad}, {j}, {k}, {n});")
    if (len(tipler), len(deney)) != (92, 558):
        raise ValueError("Tür veya şerit matrisi eksik")
    return tuple("\n".join(x) + "\n" for x in (kod, tipler, deney))
