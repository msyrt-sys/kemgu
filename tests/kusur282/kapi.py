"""Altı düzeltmenin olumlu tanıkları ve gerçek kaynak bozmaları."""
from io import BytesIO
from pathlib import Path
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sunucu
import bag
import tani
import ek
from istemci import cerceve, oku

TANILAR = tani.ORNEK + ek.IKINCI + ek.UCUNCU


def degistir(s, eski, yeni, adet=1):
    if s.count(eski) != adet:
        raise ValueError(("Bozma yeri değişmiş", eski, adet))
    return s.replace(eski, yeni)


def boz(s):
    s = degistir(s, "veya (p.ici_konak ve (metin_uzunluk(p.mod_onek) > 0))", "veya yanlış")
    s = degistir(s, "uygun = dizi_al(iz.bag, i) == dizi_al(iz.bag, n);", "uygun = doğru;")
    satir = "    değişken d: LsB = ls_belge(metni);\n"
    once = "    değişken p: Ayr = ls_ayr(metni, uri, ls_bos());\n"
    s = degistir(degistir(s, satir, ""), once, satir + once)
    # Yalnız not üreten yolları kes. Genel başlık ve dönüş kodu aynı kalmalı.
    s = degistir(s, 'metin_agac_birlestir(["Not: ", ', 'metin_agac_birlestir(["BOZUK ", ', 7)
    return degistir(s, 'metin_birlestir("Not: ", ', 'metin_birlestir("BOZUK ", ', 3)


def adas_boz(s):
    s = degistir(s, '["Not: ", yazilan_ad(oz),', '["Not: ", oz,', 2)
    s = degistir(s, 'tani_yontem_adi(key)', 'key', 5)
    return degistir(s, 'ad = metin_agac_birlestir([yazilan_ad(ad), "::", son_segment(ad)]);', 'ad = ad;')


def kur(cg, d, s):
    kaynak = d / "selfhost/codegen.kem"
    kaynak.parent.mkdir(exist_ok=True)
    shutil.copyfile("selfhost/konak.kem", kaynak.with_name("konak.kem"))
    s = degistir(s, "işlev ls_belge(s: metin) -> LsB {",
                 'işlev ls_belge(s: metin) -> LsB { yazdir_hata("DIZIN282");')
    kaynak.write_text(s, encoding="utf-8", newline="")
    ll = d / "aday.ll"
    exe = d / "aday.exe"
    with ll.open("wb") as f:
        sp.run([cg, "--llvm", "--tahliye", kaynak], stdout=f, check=True, timeout=180)
    sp.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=180)
    return exe


def dizin(exe):
    # Aynı açılışı çıkararak isteğin kendisinde kurulan konum tablolarını say.
    def paket(ad, i=None, **prm):
        return cerceve(dict(jsonrpc="2.0", method=ad, params=prm, **({"id": i} if i else {})))

    belge = dict(uri=sunucu.URI)
    metin = "// deneme\n" * 100 + "işlev ölç() {}"
    ac = (paket("initialize", 1, capabilities={}) + paket("initialized") +
          paket("textDocument/didOpen", textDocument=dict(belge, version=1, languageId="kemgu", text=metin)))
    kapat = paket("shutdown", 3) + paket("exit")

    def say(istek):
        veri = ac
        if istek:
            veri += paket("textDocument/" + istek, 2, textDocument=belge, position=sunucu.konum(0, 0))
        p = sp.run([exe, "--lsp"], input=veri + kapat, capture_output=True, check=True, timeout=5)
        akis = BytesIO(p.stdout)
        yanit = [oku(akis) for _ in range(3 + bool(istek))]
        if (akis.read() or yanit[-1].get("id") != 3 or
                istek and (yanit[2].get("id") != 2 or not yanit[2].get("result"))):
            raise ValueError("Eksik yanıt")
        if p.stderr.replace(b"DIZIN282", b"").strip():
            raise ValueError(p.stderr)
        return p.stderr.count(b"DIZIN282")

    taban = say("")
    if say("documentSymbol") - taban != 1:
        raise ValueError("Konum sayacı duyarsız")
    if say("completion") - taban != 0:
        raise ValueError("Tamamlamada gereksiz konum tablosu")


def kirmizi(dene, bek):
    try:
        dene()
    except ValueError as e:
        if bek not in str(e):
            raise
    else:
        raise ValueError("Sessiz bozma " + bek)


def kapi(cg):
    bag.dene(cg)
    sunucu.tamamla(cg)
    sunucu.golge(cg)
    sunucu.desen(cg)
    for x in TANILAR:
        tani.dene(cg, x)
        sunucu.ileti(cg, x)
    s = Path("selfhost/codegen.kem").read_bytes().decode("utf-8")
    with TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        for x in tani.ADAS:
            tani.adas(cg, d, x)
        dizin(kur(cg, d, s))
        aday = kur(cg, d, boz(s))
        kirmizi(lambda: dizin(aday), "Tamamlamada gereksiz konum tablosu")
        kirmizi(lambda: bag.dene(aday), "C195-001 dış simge")
        kirmizi(lambda: sunucu.golge(aday), "C255-001 üst düzey başvuru")
        for x in TANILAR:
            kirmizi(lambda: tani.dene(aday, x), "Eksik not")
        aday = kur(cg, d, adas_boz(s))
        for x in tani.ADAS:
            kirmizi(lambda: tani.adas(aday, d, x), "$yan")
    print(f"KUSUR282 · bağlama, konum dizini, gölgeleme, {len(TANILAR)} tanı ve onarım, "
          f"{len(tani.ADAS)} adaş modül deneyi, {3 + len(TANILAR) + len(tani.ADAS)} kırmızı tanık")


if __name__ == "__main__":
    kapi(sys.argv[1])
