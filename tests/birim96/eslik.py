"""Gerçek bağlayıcıyla dört yol. Her yolun stdout ve çıkışı Python hesabına karşı."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shlex
from tempfile import TemporaryDirectory
from time import monotonic

from ortak import BUILD, CC, KOK, RT, arayuz, artimli, esle, hazirla, kos, okuma
from uret import SAYI, SEKILLER, uret


def kararlilik(d):
    temel = """yapı Kap { genel alan: tam32; }
genel sabit EK: tam32 = 5;
genel işlev kur(n: tam32) -> Kap { ver Kap { alan: 1 }; }
"""
    def oku(kod):
        (d / "kap.kem").write_text(kod, encoding="utf-8")
        kos(d, CC, "--check", "kap.kem")
        return arayuz(d, "kap")

    ilk = oku(temel)
    for eski, yeni, fark in [
        ("alan: 1", "alan: 2", False), ("kur(n: tam32", "kur(n: tam64", True),
        ("alan: tam32", "alan: tam64", True), ("= 5", "= 6", True),
    ]:
        if temel.count(eski) != 1 or (oku(temel.replace(eski, yeni)) != ilk) != fark:
            raise ValueError(f"Arayüz kararlılığı: {eski} → {yeni}, fark={fark}")


def simgeler(dosyalar, ortak, ic=False):
    gorulen = {}
    say = Counter()
    for yol in dosyalar:
        kod = yol.read_text(encoding="utf-8")
        for govde in re.findall(r"^define .*?^\}", kod, re.S | re.M):
            if not ic and govde.startswith(("define internal ", "define private ")):
                continue
            ad = govde.partition("@")[2].partition("(")[0]
            if ad in gorulen and (not govde.startswith("define linkonce_odr ")
                                 or gorulen[ad] != govde):
                raise ValueError(f"Çift/farklı tanım @{ad}: {yol}")
            gorulen[ad] = govde
            say[ad] += 1
    if say["main"] != 1 or (ortak and say["tur.ikile$i32"] != 2):
        raise ValueError(f"Beklenen tanım sayısı yok: {say}")
    return {ad for ad in say if not ad.startswith("lambda")}


def araclar(d):
    # .ll girdisinde clang bayrağı tek başına gövdeleri işaretlemez.
    # Dört yolda da gerçek KEMGU IR'ına sanitize_address ekle.
    rt = d / "asan.o"
    kos(d, "clang", "-fsanitize=address", "-O1", "-c",
        KOK / "runtime/kdl_runtime.c", "-o", rt)
    cc, clang = d / "tahliye", d / "asan"
    cc.write_text(f'#!/bin/bash\nexec {shlex.quote(str(CC))} --tahliye "$@"\n',
                  encoding="utf-8")
    clang.write_text(r'''#!/bin/bash
set -eu
for f in "$@"; do
    case "$f" in
        *.ll) sed -E '/^define /{ / sanitize_address /!s/ *\{$/ sanitize_address {/; }' "$f" > "$f.asan"
              mv "$f.asan" "$f"
              if grep '^define ' "$f" | grep -v ' sanitize_address '; then exit 1; fi ;;
    esac
done
exec clang -fsanitize=address "$@"
''', encoding="utf-8")
    cc.chmod(0o755)
    clang.chmod(0o755)
    return cc, rt, clang


def dort(d, p, ay, cc, rt, clang):
    d.mkdir()
    bek = p.beklenen()
    proje = d.parent

    def derle(ad, *bayrak):
        yol = d / (ad + ".ll")
        ir = kos(proje, cc, "--llvm", *bayrak, ad + ".kem").stdout
        yol.write_bytes(ir)
        return yol

    def bagla(ad, dosyalar):
        yol = d / ad
        kos(d, clang, "-w", "-O0", *dosyalar, rt, "-o", yol)
        esle(d, yol, bek)

    # Her birim dosyasını ayrı üret. Modül nesnelerini iki ana birimle bağla.
    tek = d / "tek.ll"
    tek.write_bytes(kos(proje, cc, "--llvm", "ana.kem").stdout)
    # Tek birimde dışarıdan çağrılmayan işlev `internal` yazılır. Ayrı birimde
    # genel kalır: dışa açıkların hepsi bulunmalı, fazlası tek birimde de olmalı.
    beklenen = simgeler([tek], False)
    hepsi = simgeler([tek], False, True)

    def denetle(dosyalar):
        adlar = simgeler(dosyalar, "ortak" in p.sekiller)
        if not beklenen <= adlar <= hepsi:
            raise ValueError(f"Tek ve ayrı birim tanımları farklı: {(beklenen - adlar) | (adlar - hepsi)}")

    bagla("tek", [tek])
    moduller = [derle(ad, "--birim-modul", ad) for ad in p.kaynak if ad != "ana"]
    ana = derle("ana", "--birim")
    if not re.search(rb"^declare .*@kok\.", ana.read_bytes(), re.M):
        raise ValueError("--birim: kok bildirimi yok")
    denetle([*moduller, ana])
    imza = d / "imza.ll"
    imza.write_bytes(kos(proje, cc, "--llvm", "--birim", "--arayuz-dizini",
                         ay, "ana.kem").stdout)
    denetle([*moduller, imza])
    bagla("birim", [*moduller, ana])
    bagla("arayuz", [*moduller, imza])
    der, atla = artimli(proje, bek, ob=d / "ob", cikti=d / "prog",
                        cc=cc, rt=rt, clang=clang)
    if der != (p.kaynak.keys() - {"ana"}) | {"__giris__"} or atla:
        raise ValueError(f"Temiz yapım: {der} {atla}")
    denetle((d / "ob/birim").glob("*.ll"))


def dene(i, kok, kipler):
    p = uret(i)
    with TemporaryDirectory(dir=kok) as td:
        d = Path(td)
        ay = hazirla(d, p)
        say = Counter(okuma(d, ay, p).values())
        for ad, arac in kipler.items():
            dort(d / ad, p, ay, *arac)
        return say


def olc(numaralar, isci, kip):
    bas = monotonic()
    say, hata = Counter(), 0
    with TemporaryDirectory(dir=BUILD, prefix="b96.") as td:
        d = Path(td)
        kararlilik(d)
        kipler = {}
        if kip != "asan":
            kipler["normal"] = (CC, RT, "clang")
        if kip != "normal":
            kipler["asan"] = araclar(d)

        def calis(i):
            try:
                return dene(i, d, kipler)
            except Exception as e:
                print(f"HATA {i} {uret(i).sekiller}: {e}", flush=True)
                return None

        with ThreadPoolExecutor(isci) as havuz:
            for no, sonuc in enumerate(havuz.map(calis, numaralar), 1):
                if sonuc is None:
                    hata += 1
                else:
                    say.update(sonuc)
                if no % 100 == 0 or no == len(numaralar):
                    print(f"{no} program, {hata} hata, {dict(say)}, "
                          f"{','.join(kipler)}, {monotonic()-bas:.1f} sn", flush=True)
    if hata or not say["arayuz"]:
        raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--genis", action="store_true")
    ap.add_argument("--no", nargs="+", type=int)
    ap.add_argument("--is", dest="isci", type=int, default=2, choices=range(1, 5))
    ap.add_argument("--kip", default="ikisi", choices=["ikisi", "normal", "asan"])
    a = ap.parse_args()
    olc(a.no or range(SAYI if a.genis else len(SEKILLER)), a.isci, a.kip)
