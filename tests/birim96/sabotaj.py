"""Geçerli kalıp farklı sonuç veren üç değişikliği gerçek eşlik denetiminde yakala."""
from pathlib import Path
from tempfile import TemporaryDirectory

from kesinti import kaynak
from ortak import ARAC, BUILD, CC, RT, arayuz, artimli, esle, kos


def kirmizi(ad, dene, d, bozuk):
    try:
        dene()
    except ValueError:
        # Derleme hatası, çökme, bayat ikili veya rastgele başka sonuç sayılmaz.
        esle(d, d / "prog", bozuk)
        print(f"{ad} kırmızı, koşan ikili {bozuk} verdi")
    else:
        raise ValueError(f"Sessiz sabotaj: {ad}")


def alan(d):
    # On alan: dönüş yazmaçlara sığmaz, bellekten geçer. Yanlış tip komşu alanı okutur.
    adlar = "abcdefghij"
    alanlar = " ".join(f"genel {ad}: tam32;" for ad in adlar)
    degerler = ", ".join(f"{ad}: {11*i}" for i, ad in enumerate(adlar, 1))
    (d / "m.kem").write_text(f"genel yapı Veri {{ {alanlar} }}\n"
                             f"genel işlev oku() -> Veri {{ ver Veri {{ {degerler} }}; }}\n",
                             encoding="utf-8")
    (d / "ana.kem").write_text("""kullan m;
işlev main() -> tam32 { değişken v = m::oku(); yazdir_tam(v.b); ver v.b; }
""", encoding="utf-8")
    ilk = arayuz(d, "m")
    satir = b"ALAN\tVeri\ta\t1\ttam32\n"
    if ilk.count(satir) != 1:
        raise ValueError(f"Beklenen alan yok: {ilk!r}")
    modul = d / "m.ll"
    modul.write_bytes(kos(d, CC, "--llvm", "--birim-modul", "m", "m.kem").stdout)

    def dene(veri):
        (d / "m.kemi").write_bytes(veri)
        ek = ["--arayuz-dizini", d, "ana.kem"]
        if not kos(d, CC, "--bagimliliklar", *ek).stdout.rstrip().endswith(b"\tarayuz"):
            raise ValueError("Kaynağa düştü")
        ana = d / "ana.ll"
        ana.write_bytes(kos(d, CC, "--llvm", "--birim", *ek).stdout)
        kos(d, "clang", "-O0", modul, ana, RT, "-o", "prog")
        esle(d, d / "prog", (22, b"22\n"))

    dene(ilk)
    for ad, yeni, bek in [("satır sil", b"", 11),
                          ("alan tipini değiştir", satir.replace(b"tam32", b"tam64"), 33)]:
        (d / "prog").unlink()
        kirmizi(ad, lambda: dene(ilk.replace(satir, yeni)), d, (bek, f"{bek}\n".encode()))
    dene(ilk)


def karar(d):
    eski = kaynak(d, 41)
    artimli(d, eski)
    bek = kaynak(d, 42)
    metin = ARAC.read_text(encoding="utf-8")
    karar = "guncel = f.read().split() == [girdi, dosya_karmasi(o)]"
    if metin.count(karar) != 1:
        raise ValueError("Tek karar satırı bulunamadı")
    kopya = d / "bozuk.py"
    kopya.write_text(metin.replace(karar, "guncel = True"), encoding="utf-8")
    kirmizi("değişmedi", lambda: artimli(d, bek, arac=kopya), d, eski)
    artimli(d, bek)


if __name__ == "__main__":
    for deney in (alan, karar):
        with TemporaryDirectory(dir=BUILD, prefix="sab96.") as td:
            deney(Path(td))
