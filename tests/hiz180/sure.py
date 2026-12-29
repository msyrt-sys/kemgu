"""Dalga 172'nin zaman sayacıyla sabit işler. Kapıda süre eşiği yok."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/hiz"))
import mikro as m


def tablo(w, ad, boy, dolu, adim, sil, sorgu):
    # -1'den başlar, çakışmada başa sarar. Aranan yok, güncellenen son anahtar.
    n = 2**23 if adim == 1 else 2**18
    kod = f"""kullan stdlib::tablo::*;
işlev iş(n: tam32, t: tam32) -> tam64 {{
    değişken a = tablo_olustur({boy});
    değişken i = 0;
    iken i < {dolu} {{
        tablo_koy(a, i * {adim} - 1, t + i);
        i = i + 1;
    }}
    i = 0;
    iken i < {sil} {{ tablo_sil(a, i * {adim} - 1); i = i + 1; }}
    değişken s: tam64 = 0;
    i = 0;
    iken i < n {{
        {sorgu}
        i = i + 1;
    }}
    ver s;
}}
""" + m.oku(m.IS / 'ana.kem.in')
    m.kem_derle(w, ad, kod)
    veriler = [m.kos(w, ad, 'k', n) for _ in range(3)]
    if any(int(x[0]) != n for x in veriler):
        raise ValueError(ad)
    print(ad, n, min(x[1] for x in veriler) * 1000 / n, [x[1] for x in veriler])


def toplu(w, ad, moduller, ifade, n, taban):
    def oku(modul):
        yol = Path("stdlib", modul + ".kem")
        if taban:
            return sp.check_output(["git", "show", taban + ":" + yol.as_posix()]).decode()
        return m.oku(yol)

    kod = "\n".join(map(oku, moduller))
    hazirlik = """
    değişken d: Dizi<sabitsüre<dtam8>> = dizi_olustur(n);
    değişken i = 0;
    iken i < n {
        dizi_ekle(d, sabitsüre_olustur(((i + t) % 251) olarak dtam8));
        i = i + 1;
    }
"""
    if ad == "matris":
        hazirlik = """
    değişken a = mat_olustur(n, n, t);
    değişken b = mat_olustur(n, n, 3);
"""
    kod += "\nişlev iş(n: tam32, t: tam32) -> tam64 {\n" + hazirlik + ifade + "\n}\n"
    m.kem_derle(w, ad, kod + m.oku(m.IS / "ana.kem.in"))
    # Birkaç ms süren süreçlerde tek wait4 örneğinin çözünürlüğüne dayanma.
    adet = 2 if ad == "matris" else 96
    toplamlar = []
    cikti = set()
    for _ in range(3):
        veri = [m.kos(w, ad, "k", n) for _ in range(adet)]
        cikti.update(x[0] for x in veri)
        toplamlar.append(sum(x[1] for x in veri))
    print(ad, taban or "güncel", n, adet, toplamlar, "µs", flush=True)
    return cikti


def karsilastir(w, taban):
    for ad, moduller, ifade, n in [
        ("matris", ["matris"], """
    değişken c = mat_carp(a, b, n, n, n);
    değişken r: tam64 = 0;
    için x: c { r = r + (x olarak tam64); }
    ver r;""", 513),
        ("sha256", ["kripto/karma"], "değişken h = sha256_bayt(d, n); ver ifşa(h[0]) olarak tam64;", 262144),
        ("blake3", ["kripto/karma", "kripto/blake3"], "değişken h = blake3_bayt(d, n); ver ifşa(h[0]) olarak tam64;", 262144),
        ("chacha20", ["kripto/cekirdek/sifre_cekirdek"], """
    değişken rc = chacha20_akis(sifre_sifir32(8), sifre_sifir32(3), 1, d, d);
    eğer rc != 0 { ver -1; }
    ver ifşa(d[n-1]) olarak tam64;""", 262144),
        ("poly1305", ["kripto/cekirdek/sifre_cekirdek"], """
    değişken anahtar = sifre_sifir32(8);
    anahtar[0] = sabitsüre_olustur(t olarak dtam32);
    değişken h = poly1305_etiket(anahtar, d); ver ifşa(h[0]) olarak tam64;""", 262144),
    ]:
        once = toplu(w, ad, moduller, ifade, n, taban)
        sonra = toplu(w, ad, moduller, ifade, n, None)
        if once != sonra or len(once) != 1 or b"-1\n" in once:
            raise ValueError(ad)


with tempfile.TemporaryDirectory(dir=m.KOK / "build") as td:
    w = Path(td)
    m.hazirla(w)
    if len(sys.argv) == 2:
        karsilastir(w, sys.argv[1])
    for ad in m.ISLEMLER:
        if ad.startswith("sözlük"):
            print(m.mikro(w, ad))
    for ad, k, dolu, adim, sil in [('yarım', 128, 64, 1, 0), ('yoğun', 127, 120, 1, 0),
                                   ('çakışma', 128, 128, 128, 0), ('mezar', 128, 128, 128, 127)]:
        tablo(w, ad, k, dolu, adim, sil,
              f'eğer değil tablo_var_mi(a, {dolu*adim-1} + i % 2 * {k}) {{ s = s + 1; }}')
        tablo(w, ad + '-yaz', k, dolu, adim, sil,
              f'eğer tablo_koy(a, {(dolu-1)*adim-1}, i) == 0 {{ s = s + 1; }}')
