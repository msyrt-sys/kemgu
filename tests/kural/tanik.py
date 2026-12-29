"""Aynı tanı farklı katmanlarda yeniden reddedilebiliyor. Her hükmü ayrı sına."""
from yuzey import Deney

# Nokta kapanınca ana dosyanın tekil dökümü. Bağımlılık kipinde ise
# ayrıştırılan modülün tek ret nedeni ortadan kalkmalı.
BAG = {2114355783: "P000 0 0", 74327868: "P000 0 0",
       684196139: "T011 3 13", 1340041970: "V002 2 13"}


def baglar(td, ciftler):
    bag = {}
    for yol, bek, n in ciftler:
        if n not in BAG:
            continue
        alt = td / yol.stem
        alt.mkdir()
        (alt / "m.kem").write_bytes(yol.read_bytes())
        ana = alt / "ana.kem"
        ana.write_text("kullan m;\n", encoding="utf-8", newline="")
        bag[n, bek == "OK"] = Deney("bağımlılık/" + yol.name, ana, "--bagimliliklar")
    if set(bag) != {(n, kabul) for n in BAG for kabul in (True, False)}:
        raise ValueError("Bağımlılık tanığı eksik")
    return bag


def dokum(d, der, *numaralar):
    kip = "," + ",".join(map(str, numaralar)) + ","
    return d.kos(der, kip)[1].decode("utf-8").splitlines()


def denetle(der, temel, durum, ciftler, bag):
    for yol, bek, n in ciftler:
        d = Deney(yol.as_posix(), yol)
        if bek == "OK":
            if temel[d]:
                raise ValueError(f"Kabul ikizi reddedildi {yol}")
            if n == 388296473:
                # Muafiyette hüküm ters yönde değişir. Kapanış döndüğü başvuruyu korur.
                if durum[n].get(d) != "yakalandı" or dokum(d, der, n) != ["DRF005\t2\t67"]:
                    raise ValueError(f"Muafiyet kalkınca tek DRF005 bekleniyor {yol}")
            continue
        if temel[d] != (tuple(bek.encode().split(b"\t")),):
            raise ValueError(f"Tekil ret tanığı geçersiz {yol} {n}")
        if n in BAG:
            ret, kabul = bag[n, False], bag[n, True]
            if (temel[ret] != 1 or temel[kabul] != 0 or durum[n].get(ret) != "yakalandı"
                    or dokum(d, der, n) != ["\t".join(BAG[n].split())]):
                raise ValueError(f"Modül reddi veya yedek tanı değişti {yol}")
        elif n == 388296473:
            if durum[2107886583].get(d) != "yakalandı":
                raise ValueError(f"DRF005 ret ikizi değişti {yol}")
        elif durum[n].get(d) != "yakalandı":
            raise ValueError(f"Tekil ret tanığı noktayı yakalamıyor {yol} {n}")
    print(f"{len(ciftler)} tam hüküm, {len(bag)//2} bağımlılık çifti doğrulandı.")


# Önceden tek başına yeterli olup artık başka denetimle örtüşen iki eski
# örneği de tut. İlk tanı kapatılınca hangisi devreye giriyor?
def yedekler():
    yield (508180158, 1610670055, "P211 2 26", "M001 2 14",
           "işlev f() { eşleş 1 { => {} } }", "işlev f() { eşleş 1 { _ => {} } }")
    # Tek tüketim, ilk alan denetimi ve sonradan çıkarılan tipin denetimi arasında korunur.
    yield (1397558988, 1873155205, "LR002 2 55", "LR002 2 51",
           "yapı K<T> { v: T; } işlev f(b: tekkez<tam32>) { K { v: b }; }",
           "yapı K<T> { v: T; } işlev f(b: tekkez<tam32>) { imha(b); }")
    # HATALI belirteci tek başına da P001 üretir. Birleşik kabul tekil yakalama sayılmaz.
    for n, kod, bozuk, iyi in [(93214039, "L013", "0x", "0x1"),
                               (2004949441, "L010", "'\\''", "'\\'"),
                               (1854425211, "L010", "'ab'", "'a'")]:
        yield n, 971322050, kod + " 2 1", "P001 2 1", bozuk, "işlev f() { " + iyi + "; }"


def yedek_dene(td):
    for n, m, asil, ikinci, ret, kabul in yedekler():
        for i, s in enumerate((ret, kabul)):
            yol = td / f"yedek{n}_{i}.kem"
            yol.write_text("// Aynı girdinin iki denetimi\n" + s + "\n", encoding="utf-8", newline="")
            yield Deney(f"yedek/{n}/{i}", yol)


def yedek_dogrula(der, temel, durum, deneyler):
    for (n, m, asil, ikinci, _, _), d, iyi in zip(yedekler(), deneyler[::2], deneyler[1::2], strict=True):
        if (temel[d] != (tuple(asil.encode().split()),) or temel[iyi]
                or d not in durum[n] or dokum(d, der, n) != ["\t".join(ikinci.split())]
                or dokum(d, der, m) != ["\t".join(asil.split())] or dokum(d, der, n, m) != ["OK"]):
            raise ValueError(f"Yedek denetim değişti {n}, {m}")
    print(f"Yedek denetim {len(deneyler)//2} çift, tek tek ret, birlikte kabul.")
