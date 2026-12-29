"""Üç okur programının sonuçlarını bağımsız hesapla. --ek daha çok girdi üretir."""
from pathlib import Path
from random import Random
import tempfile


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
                assert komut == "kenar"
                return (x, y) in dolu and not arti <= dolu
            d = ["".join("#" if boya(x, y) else "." for x in range(len(s)))
                 for y, s in enumerate(d)]
    alan = sum(s.count("#") for s in d)
    # Yatay ve düşey her kesintisiz parçanın iki ucu vardır.
    cevre = 2 * sum(len("".join(s).replace(".", " ").split()) for s in [*d, *zip(*d)])
    return "\n".join([*d, f"alan {alan}", f"çevre {cevre}"])


def mozaikler(ek):
    for args, hata in [([], "girdi"), (["x"], "simge"), ([".#/."], "genişlik"),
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
                       (["AB", "A", "AA"], "2 tekrar"), (["AB", "C"], "1 aday"),
                       (["AB", ""], "1 boy"), (["AB"] + ["A"]*257, "girdi")]:
        yield args, "HATA " + hata
    for args in [["AB", "B", "A"], ["ABC", "AC", "BA", "C", "CB"],
                 ["CAB", "C", "A", "B"], ["ABD", "BA", "B", "D", "DA", "AD"],
                 ["AB", "B"], ["AB"] + ["AB"]*128 + ["B"]*128,
                 ["ABCDEFGHIJKL", "A", "F", "B", "F", "BF"]]:
        yield args, sandik(*args)
    if ek:
        r = Random(149)
        for _ in range(64):
            adlar = "ABCDEFG"[:r.randint(2, 7)]
            args = [adlar, *("".join(r.sample(adlar, r.randint(1, len(adlar))))
                             for _ in range(r.randint(1, 25)))]
            yield args, sandik(*args)
