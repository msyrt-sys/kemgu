"""Sabit sınama dosyalarında üç tek etkeni Dalga 112 boyutunda ayır."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from deney112 import KOK, RT, bagla, degistir, ir, nesne, oku
from dilsinama110_program import c_derle
from olcum112 import buyut, olc
from program112 import program

# Yalnız değişmeyen yerel deney dosyası için. Paylaşılan tutamacı kullanmaz.
OKU = """
int32_t oku113(const char *yol, KdlBolge *rho, KdlDizi *d) {
    FILE *f = fopen(yol, "rb");
    if (!f) return -2;
    unsigned char b[65536];
    size_t n;
    while ((n = fread(b, 1, sizeof b, f))) {
        for (size_t i = 0; i < n; ++i)
            kdl_dizi_ekle_tam(rho, d, b[i]);
    }
    int hata = ferror(f);
    return fclose(f) || hata ? -2 : -1;
}
"""


def ana():
    for ad in ("sikistir", "zamanlayici", "ifade"):
        with TemporaryDirectory(dir="build", prefix="ayir113-") as td:
            d = Path(td)
            c_derle(d, "sure")
            g = d / "g"
            g.write_bytes(buyut(ad))
            rt = nesne(d, "rt", oku(RT) + "\n" + OKU)
            s = oku(KOK / (ad + ".kem"))
            ll = ir(d, s)
            if ad == "sikistir":
                yeni = degistir(ll, "%43 = call i32 @kdl_dosya_bayt_oku(i64 %42)",
                                "%43 = call i32 @oku113(ptr %a0, ptr %rho, ptr %41)")
                yeni += "\ndeclare i32 @oku113(ptr, ptr, ptr)\n"
            else:
                yeni = ir(d, program(ad, s))
            olc(d, max(os.sched_getaffinity(0)), ad, {
                "K": bagla(d, "k", ll, rt), "P": bagla(d, "p", yeni, rt)}, g)


if __name__ == "__main__":
    ana()
