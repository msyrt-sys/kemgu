"""Dalga 172'nin zaman sayacıyla sabit işler. Kapıda süre eşiği yok."""
from pathlib import Path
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


with tempfile.TemporaryDirectory(dir=m.KOK / "build") as td:
    w = Path(td)
    m.hazirla(w)
    for ad in m.ISLEMLER:
        if ad.startswith("sözlük"):
            print(m.mikro(w, ad))
    for ad, k, dolu, adim, sil in [('yarım', 128, 64, 1, 0), ('yoğun', 127, 120, 1, 0),
                                   ('çakışma', 128, 128, 128, 0), ('mezar', 128, 128, 128, 127)]:
        tablo(w, ad, k, dolu, adim, sil,
              f'eğer değil tablo_var_mi(a, {dolu*adim-1} + i % 2 * {k}) {{ s = s + 1; }}')
        tablo(w, ad + '-yaz', k, dolu, adim, sil,
              f'eğer tablo_koy(a, {(dolu-1)*adim-1}, i) == 0 {{ s = s + 1; }}')
