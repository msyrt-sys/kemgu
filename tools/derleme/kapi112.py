"""Süre eşiği yok. C, KEMGU ve deney çıktıları ile kaynak düzeyindeki olayları karşılaştır."""

from pathlib import Path
from tempfile import TemporaryDirectory

from deney112 import EKLER, KOK, RT, bagla, hazirla, ir, nesne, oku
from dilsinama110_ortak import karsilastir
from dilsinama110_program import ADLAR, veri
from kucuk112 import BOY, kucuk
from program112 import program
from sayac112 import calistir, say, sayacli


def dene(d, ad, rt, olay):
    g, yol = d / "girdi", d / "son"
    if ad in ADLAR:
        ikili = hazirla(d, ad, rt)
        if ad in ("ifade", "zamanlayici"):
            s = program(ad, oku(KOK / (ad + ".kem")))
            ikili["P"] = bagla(d, "program", ir(d, s), rt)
        girdi = veri(ad, False)
        if ad == "ifade":
            girdi += b"000000000001\n2147483648\n9223372036854775808\n"
        g.write_bytes(girdi)
        ek = [yol] if ad in ("sikistir", "depo") else []
    else:
        ikili, ek = kucuk(d, ad, rt, g, False)
    ilk = None
    sonuc = None
    for kip, x in [*ikili.items(), ("sayaç", None)]:
        yol.unlink(missing_ok=True)
        if x:
            out = calistir(x, [g, *ek]).stdout
        else:
            out, sonuc = say(d, oku(d / "temel.ll"), olay, [g, *ek])
        v = (out.replace(b"\r\n", b"\n"), yol.read_bytes() if yol in ek else b"")
        if ilk is None:
            ilk = v
        else:
            for a, b in zip(v, ilk):
                karsilastir(f"{ad}/{kip}", a, b)
    return sonuc


def ana():
    tablo = {}
    for s in oku(Path("test/olcum/olay112.tsv")).splitlines():
        if s and not s.startswith("#"):
            ad, *sayilar = s.split()
            tablo[ad] = tuple(map(int, sayilar))
    with TemporaryDirectory(dir="build", prefix="h112-") as td:
        kok = Path(td)
        rt = nesne(kok, "rt", oku(RT) + "\n" + oku(EKLER / "deney112.inc"))
        olay = sayacli(kok)
        for ad in [*ADLAR, *BOY]:
            d = kok / ad
            d.mkdir()
            sonuc = dene(d, ad, rt, olay)
            if sonuc != tablo.pop(ad):
                raise ValueError((ad, sonuc))
            print(ad, "çıktı ve on sayaç OK")
    if tablo:
        raise ValueError(tablo)


if __name__ == "__main__":
    ana()
