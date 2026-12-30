"""Konak kâhini. Tanımın çıktı çitlerini derleyiciden bağımsız olarak da denetle."""


def satir(*degerler):
    return "".join(f"{x}\n" for x in degerler)


def vektor():
    a = [1] * 4
    a[2] = 7
    b = [a[i] for i in (2, 0, 2, 1)]
    maske = sum((x == 1) << i for i, x in enumerate(b))
    tablo = [9] * 16
    d = list(range(1, 7))[2:]
    d[0] = 10
    return {1: (3,), 5: (sum(d), d[0]), 8: ((a[2:] + a[:2])[0], maske, maske.bit_count()),
            10: tuple(tablo[i] if i < len(tablo) else 0 for i in (16, 15)), 12: (42,)}


def beklenenler():
    # Her çoklu blokta anahtar, kabul ve retler birlikte sayıldığında blok sırasıdır.
    # Sabitler gözlenen çıktılardan alınmaz. Örneğin işaretli kalan bölüneni izler.
    bolum = -(7 // 2)
    soz = {
        "SOZ": [{1: (7,)}, {1: (0xA + 0o10 + 0B11 + 1_000, int(2.5e1))},
                {1: (r"a\nb", 'a"b', "K"), 3: (ord("\\"), 4)}],
        "SOZDIZIM": [{1: (10 - 3 - 2 + 2 * 3,)}, {1: (max(sum([1, 2]), 5),)}, {1: (4,)}],
        "TIP": [{1: (3,)}, {1: (2**31 + 1, -2**7)},
                {1: (min(int(300.7), 255), max(0, int(-5.5)), 2**31 - 1, int(-5.5)), 2: (257 % 256,)},
                {1: (5,)}, {1: (7,), 3: (5,), 5: (3, 5, 1)}, {1: (8,), 3: (8,), 6: (7,), 9: (5,)},
                {1: (6,), 3: (2,), 5: (5,), 6: (2,), 8: (2, 3), 9: (1,)}, vektor(), {1: (4,)},
                {1: (8, 2), 3: (8,), 6: (4,)}, {1: (4,), 6: (7,)}, {1: (5,)},
                {1: (1, 2, 5 // 2, int(5 / 2 * 10))}],
        "MOD": [{1: (4, 1)}, {1: (min(8, 3, 7),), 2: (12,), 4: (9,)}, {1: (9,)}],
        "BEL": [{1: (6,), 2: (13,), 5: (3,), 7: (5,), 9: (2, 3, 4, 4)}, {1: (5,), 3: (5,)},
                {1: (9,)}, {1: (-1, 0)}, {1: (7,)}, {1: (7,)}, {1: (7,)}],
        "ES": [{1: (n,)} for n in (9, 8, 3, 5, 1, 9)],
        "CAL": [{1: (-2**7, bolum, -7 - 2 * bolum, 1 << 3, -8 >> 1)}, {1: (6, 8)}],
        "YER": [{1: (1,)}, {1: (len("ağ".encode()),)}, {1: (5, -2, 0)}],
    }
    return {f"DT-{a}-{i:03}#{j}": satir(*d) for a, kurallar in soz.items()
            for i, ornekler in enumerate(kurallar, 1) for j, d in ornekler.items()}


BEK = beklenenler()


def beklenti(ad, o):
    if ad.startswith("DT-"):
        cikis = 7 if ad == "DT-CAL-001#1" else 0
        if (o.cikis, o.cikti) != (cikis, BEK[ad]):
            raise ValueError(f"{ad} çıktı bloğu kâhinle uyuşmuyor")
    return o.cikis, o.cikti.encode(), o.hata.encode(), o.dosya


def calistir(kos, dizin, ir, o, kip=0):
    ll = dizin / "ana.ll"
    ikili = dizin / f"ana{kip}.exe"
    ll.write_bytes(ir)
    bag = kos("clang", f"-O{kip}", ll, "build/kdl_runtime.o", dizin.parent / "panik.o",
              "-lm", "-pthread", "-o", ikili)
    if bag.returncode:
        raise ValueError(f"Clang {bag.returncode} {bag.stderr.decode()[:500]}")
    calisma = dizin / str(kip)
    calisma.mkdir()
    r = kos(ikili, *o.arg, cwd=calisma, input=b"")
    iz = (calisma / "iz").read_bytes() if o.dosya is not None else None
    return r.returncode, r.stdout, r.stderr, iz

def karsilastir(ad, o, gelen):
    bek = beklenti(ad, o)
    if bek != gelen:
        raise ValueError(f"{ad} beklenen {bek!r}, gelen {gelen!r}")
