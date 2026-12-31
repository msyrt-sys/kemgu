"""Genel imzalardan konak sürücüsü. Derlenen modülün her çıktısını oku."""
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

DIZIN = Path(__file__).resolve().parent
sys.path.insert(1, str(DIZIN.parent / "paralel216"))
from olc import derle, kos, olc
sys.path.pop(1)


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def modul(ad):
    kod = oku(f"stdlib/{ad}.kem")
    imzalar = re.findall(r"^genel işlev (\w+)\(([^)]*)\) -> sonuç<(.+?), tam32>", kod, re.M)
    if not imzalar or len(imzalar) != kod.count("genel işlev "):
        raise ValueError(ad)
    ithal = "kullan stdlib::" + ad + "::{ " + ", ".join(i[0] for i in imzalar) + " };\n"
    return kod, imzalar, ithal


def surucu(imzalar, saat):
    kaynak = """işlev main() -> tam32 {
    değişken adet = metin_tam(arg_al(1)) olarak tam32;
    değişken s = 2;
    iken adet > 0 {
        değişken no = metin_tam(arg_al(s)) olarak tam32;
        s = s+1;
        adet = adet-1;
"""
    for no, (ad, args, tur) in enumerate(imzalar):
        kaynak += f"        eğer no == {no} {{\n"
        liste = []
        for i, arg in enumerate(args.split(",")):
            tip = arg.split(":")[1].strip()
            isim = f"v{i}"
            liste.append(isim)
            oku_arg = {"metin": "arg_al(s)", "mantıksal": "metin_tam(arg_al(s)) != 0",
                       "tam32": "metin_tam(arg_al(s)) olarak tam32", "kesirli64": "metin_kesirli(arg_al(s))"}
            if tip.startswith("Dizi"):
                deger = oku_arg[tip[5:-1]]
                kaynak += f"""            değişken n{i} = metin_tam(arg_al(s)) olarak tam32;
            s = s+1;
            değişken {isim}: {tip} = dizi_olustur(n{i});
            iken dizi_boyut({isim}) < n{i} {{ dizi_ekle({isim},{deger}); s = s+1; }}
"""
            else:
                kaynak += f"            değişken {isim}: {tip} = {oku_arg[tip]}; s = s+1;\n"
        yaz = {"Dizi<kesirli64>": "için z: x { yazdir_metin(kesirli_metin(z)); }",
               "Dizi<tam32>": "için z: x { yazdir_tam(z); }", "metin": "yazdir_metin(x);"}[tur]
        boy = "1" if tur == "metin" else "dizi_boyut(x)"
        if saat:
            kaynak += "            bas185();\n"
        kaynak += f"""            değişken yanit = {ad}({','.join(liste)});
            {'bit185();' if saat else ''}
            eşleş yanit {{
                tamam(x) => {{ yazdir_tam({boy}); {yaz} }}
                hata(h) => {{ yazdir_tam(0-h); }}
            }}
        }}
"""
    return kaynak + "    }\n    ver 0;\n}\n"


def girdi(imzalar, vakalar):
    s = [len(vakalar)]
    for isim, args, _ in vakalar:
        no, = [j for j, (ad, _, _) in enumerate(imzalar) if ad == isim]
        s.append(no)
        for x in args:
            if isinstance(x, list):
                s.extend([len(x), *x])
            else:
                s.append(int(x) if isinstance(x, bool) else x)
    return list(map(str, s))


def denetle(ham, vakalar):
    en_buyuk = 0.0
    satirlar = iter(ham.decode().splitlines())
    for ad, args, bek in vakalar:
        n = int(next(satirlar))
        sonuc = [next(satirlar) for _ in range(max(n, 0))]
        if isinstance(bek, int):
            dogru = n == -bek
        elif isinstance(bek, str):
            dogru = n == 1 and sonuc == [bek]
        else:
            dogru = n == len(bek) and all(
                int(x) == y if isinstance(y, int) else math.isclose(float(x), y, rel_tol=2e-10, abs_tol=2e-10)
                for x, y in zip(sonuc, bek))
            if ad.startswith("fft_") and dogru:
                en_buyuk = max(en_buyuk, max(abs(float(x)-y) for x,y in zip(sonuc,bek)))
        if not dogru:
            raise AssertionError((ad, str(args)[:200], str(bek)[:200], n, sonuc[:12]))
    if next(satirlar, None) is not None:
        raise ValueError("Fazladan yanıt")
    return en_buyuk


def sina(ad, vakalar, bozmalar, boz):
    kod, imzalar, ithal = modul(ad)
    adlar = {i[0] for i in imzalar}
    for hata in (True, False):
        if {a for a, _, b in vakalar if isinstance(b, int) == hata} != adlar:
            raise ValueError((ad, "eksik örnek", hata))
    if set(bozmalar) != adlar:
        raise ValueError("Eksik bozma")
    kaynak = surucu(imzalar, False)
    with TemporaryDirectory(dir="build") as tmp:
        td = Path(tmp)
        ornek = ithal + oku(f"test/stdlib/test_{ad}.kem")
        kos(derle(td, "ornek", ornek, False))
        exe = derle(td, "temiz", ithal + kaynak, False)
        fark = 0.0
        for i in range(0, len(vakalar), 32):
            grup = vakalar[i:i+32]
            hata = denetle(kos(exe, *girdi(imzalar, grup)).stdout, grup)
            fark = max(fark, hata)
        if ad == "fft":
            print(f"DFT en büyük mutlak bileşen farkı {fark:.6g}")
        print(f"{ad} · {len(vakalar)} girdi, {len(adlar)} işlev ve belge örneği geçti", flush=True)
        if boz:
            for isim, (eski, yeni) in bozmalar.items():
                if kod.count(eski) != 1 or eski == yeni:
                    raise ValueError(eski)
                # İç çarpım bozulduğunda üst düzey çıkarmada önkoşul
                # kalmaz. Tek düzeyin sonucunu bağımsız karşılaştır.
                grup = [v for v in vakalar if v[0] == isim][:20]
                if isim == "buyuk_carp":
                    grup = [v for v in grup if max(map(len, v[1])) <= 65]
                exe = derle(td, isim, kod.replace(eski, yeni) + kaynak, False)
                ham = kos(exe, *girdi(imzalar, grup)).stdout
                try:
                    denetle(ham, grup)
                except AssertionError as e:
                    print("KIRMIZI", isim, eski, "→", yeni, str(e)[:95], flush=True)
                else:
                    raise ValueError("Sessiz bozma " + isim)
