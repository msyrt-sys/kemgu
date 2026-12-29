"""Üç okur programının sonuçlarını bağımsız hesapla. --ek daha çok girdi üretir."""
from pathlib import Path
from random import Random
import tempfile
from itertools import permutations, product


def mozaik(resim, *komutlar):
    # Satır dilimleriyle döndür. Çevre için dolu karelerin kenarlarını say.
    d = resim.split("/")
    for komut in komutlar:
        if komut == "sağ":
            d = list(map("".join, zip(*d[::-1])))
        elif komut == "sol":
            d = list(map("".join, zip(*d)))[::-1]
        elif komut == "ayna":
            d = [s[::-1] for s in d]
        elif komut == "ters":
            d = [s.translate(str.maketrans(".#", "#.")) for s in d]
        else:
            dolu = {(x, y) for y, s in enumerate(d) for x, c in enumerate(s) if c == "#"}

            def boya(x, y):
                arti = {(x, y), (x-1, y), (x+1, y), (x, y-1), (x, y+1)}
                if komut == "büyüt":
                    return bool(arti & dolu)
                if komut == "aşındır":
                    return arti <= dolu
                if komut != "kenar":
                    raise ValueError(komut)
                return (x, y) in dolu and not arti <= dolu

            d = ["".join("#" if boya(x, y) else "." for x in range(len(s)))
                 for y, s in enumerate(d)]
    alan = sum(s.count("#") for s in d)
    # Yatay ve düşey her kesintisiz parçanın iki ucu vardır.
    cevre = 2 * sum(len("".join(s).replace(".", " ").split()) for s in [*d, *zip(*d)])
    return "\n".join([*d, f"alan {alan}", f"çevre {cevre}"])


def mozaikler(ek):
    for args, hata in [([], "girdi"), (["x"], "simge"), (["ç"], "simge"), ([".#/."], "genişlik"),
                       (["#/"], "genişlik"), (["."*33], "boy"), ([""], "boy"),
                       (["#", "çiz"], "komut"), (["."] + ["ters"]*17, "girdi")]:
        yield args, "HATA " + hata
    komutlar = ["sağ", "sol", "ayna", "ters", "büyüt", "aşındır", "kenar"]
    for k in komutlar:
        args = ["###./###./.##.", k]
        yield args, mozaik(*args)
    for args in [["#"], ["#../.##", "sağ", "ayna"], ["/".join(["#"*32]*32), "kenar"],
                 ["#.#/..#"] + ["sağ"]*16]:
        yield args, mozaik(*args)
    if ek:
        # 2 × 3 çerçevede her olası şekli dene.
        for p in product(".#", repeat=6):
            args = ["".join(p[:3]) + "/" + "".join(p[3:]), "sağ", "büyüt", "kenar"]
            yield args, mozaik(*args)
        r = Random(148)
        for _ in range(64):
            en = r.randint(1, 12)
            s = "/".join("".join(r.choices(".#", k=en)) for _ in range(r.randint(1, 8)))
            args = [s, *r.choices(komutlar, k=r.randint(0, 5))]
            yield args, mozaik(*args)


def dene(kaynak, vakalar, derle, kos, ek=False):
    satir = len(kaynak.read_bytes().splitlines())
    if not 200 <= satir <= 300:
        raise SystemExit(f"{kaynak} {satir} satır")
    with tempfile.TemporaryDirectory(dir=Path("build").resolve()) as td:
        yer = Path(td)
        ikili, _ = derle(kaynak, yer)
        sayi = 0
        for args, beklenen in vakalar(ek):
            gelen = kos([ikili, *args], yer)[0]
            if gelen != (beklenen + "\n").encode():
                raise SystemExit(f"{kaynak} #{sayi} {args} beklenen {beklenen!r} gelen {gelen!r}")
            sayi += 1
        if not sayi:
            raise SystemExit(f"{kaynak} için vaka yok")
        print(f"OKUR {kaynak.stem} {satir} satır, {sayi} vaka")


def sandik(adlar, *oylar):
    kalan = list(adlar)
    satirlar = []
    while kalan:
        say = {ad: 0 for ad in kalan}
        for oy in oylar:
            for ad in oy:
                if ad in say:
                    say[ad] += 1
                    break
        n = sum(say.values())
        satirlar.append(" ".join([*(f"{a}={say[a]}" for a in kalan), f"tükenen={len(oylar)-n}"]))
        ilk = max(kalan, key=say.get)
        if say[ilk] >= n//2 + 1:
            satirlar.append("kazanan " + ilk)
            return "\n".join(satirlar)
        son = min(reversed(kalan), key=say.get)
        satirlar.append("elenen " + son)
        kalan.remove(son)
    raise AssertionError(oylar)


def sandiklar(ek):
    for args, hata in [(["AB"], "girdi"), (["AA", "A"], "adaylar"), (["AÇ", "A"], "adaylar"),
                       (["AB", "A", "AA"], "2 tekrar"), (["AB", "C"], "1 aday"), (["AB", "ç"], "1 aday"),
                       (["AB", ""], "1 boy"), (["AB"] + ["A"]*257, "girdi")]:
        yield args, "HATA " + hata
    for args in [["AB", "B", "A"], ["ABC", "AC", "BA", "C", "CB"],
                 ["CAB", "C", "A", "B"], ["ABD", "BA", "B", "D", "DA", "AD"],
                 ["AB", "B"], ["AB"] + ["AB"]*128 + ["B"]*128,
                 ["ABCDEFGHIJKL", "A", "F", "B", "F", "BF"]]:
        yield args, sandik(*args)
    if ek:
        # Dört seçmenin bu üç pusulayla kurabildiği tüm sıralar.
        for pusulalar in product(("AC", "BA", "C"), repeat=4):
            args = ["ABC", *pusulalar]
            yield args, sandik(*args)
        r = Random(149)
        for _ in range(64):
            adlar = "ABCDEFG"[:r.randint(2, 7)]
            args = [adlar, *("".join(r.sample(adlar, r.randint(1, len(adlar))))
                             for _ in range(r.randint(1, 25)))]
            yield args, sandik(*args)


def sudokular(ek):
    # Satır permütasyonlarını çarp. KEMGU gibi kare seçip geri dönme.
    satirlar = list(map("".join, permutations("1234")))
    tumu = []
    for a, b in product(satirlar, repeat=2):
        if set(a[:2]) & set(b[:2]):
            continue
        for c in satirlar:
            if any(z in (x, y) for x, y, z in zip(a, b, c)):
                continue
            d = "".join((set("1234") - set(s)).pop() for s in zip(a, b, c))
            if d in satirlar and not set(c[:2]) & set(d[:2]):
                tumu.append(a+b+c+d)
    if len(tumu) != 288:
        raise ValueError("4 × 4 çözüm sayısı farklı")
    yield [], "HATA girdi"
    for s, hata in [("1234", "boy"), ("0" + "."*15, "simge"), ("11" + "."*14, "çakışma"),
                    ("1...1" + "."*11, "çakışma"), ("1....1" + "."*10, "çakışma")]:
        yield [s], "HATA " + hata
    girdiler = ["."*16, tumu[0], tumu[-1][:-1] + ".", "123....4........",
                "1234............", "1..4.41..14.4..1", "1.3..4..2..3.3.1"]
    if ek:
        # Her bitmiş tahta yalnız kendisini çözüm olarak vermeli.
        girdiler.extend(tumu[1:])
        r = Random(150)
        for _ in range(64):
            girdiler.append("".join(r.choice((c, ".")) for c in r.choice(tumu)))
    for s in girdiler:
        eslesen = [t for t in tumu if all(x in (".", y) for x, y in zip(s, t))]
        ortak = "".join(v[0] if len(set(v)) == 1 else "." for v in zip(*eslesen))
        yield [s], f"çözüm {len(eslesen)}" + "".join("\n" + ortak[i:i+4] for i in range(0, len(ortak), 4))


VAKALAR = {"mozaik": mozaikler, "sandik": sandiklar, "sudoku": sudokular}


if __name__ == "__main__":
    import argparse
    from kapi import kaynaktan_derle, kos

    sec = argparse.ArgumentParser(description=__doc__)
    sec.add_argument("--ek", action="store_true")
    args = sec.parse_args()
    for ad, vakalar in VAKALAR.items():
        dene(Path("examples/okur") / f"{ad}.kem", vakalar, kaynaktan_derle, kos, args.ek)
