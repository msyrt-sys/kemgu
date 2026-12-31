"""Tek arabirim: listele() sınamaların kendi tablolarından Kalip üretir."""
import ast
import os
import re
import subprocess
from functools import lru_cache

from kalip import Sinama, deger, oku

ARM = "build/kem_os_comb.kem"
RAMFB = "tests/qemu/ramfb_eski.kem.in"
KABUK = "test/ornekler/kem_os_x86_kabuk.kem"
MASA = "test/kullanici/masaustu.kem"
DER = "selfhost/codegen.kem"


@lru_cache(None)
def arm():
    # Önceki koşumun build çıktısı bayat olabilir. Tarifin cat girdilerini kullan.
    satir, = re.findall(r"^\s*@cat (.+) > \$\(BUILD\)/kem_os_comb.kem$", oku("Makefile"), re.M)
    return "".join(oku(yol) for yol in satir.split())


def qemu():
    s = Sinama("tests/qemu/gunluk127.py", "calistir_gunluk_masa127")
    for x in s.cagrilar("ekle"):
        yield s.kalip(x, MASA, *x.args)
    s = Sinama("tests/drivers/fs/dalga49_acilis_olcum.py")
    for x in s.cagrilar("yama"):
        yield s.kalip(x, KABUK, *x.args[1:])

    s = Sinama("tests/qemu/sabotaj100.py", "calistir_x86_sabotaj100")
    masa, = (x.args[0] for x in s.cagrilar("degistir") if ast.unparse(x.args[0]).startswith("Path("))
    for _, (liste,) in s.dongu("degisiklik"):
        for c in liste.elts:
            yield s.kalip(c, s.sabitler(c.lineno)["vt"], *c.elts, kapi="lint100")
    for c in s.cagrilar("kirmizi", "derle", "degistir"):
        ad = ast.unparse(c.func)
        if ad == "kirmizi" or (ad == "derle" and isinstance(c.args[0], ast.Constant)):
            yield s.kalip(c, masa, *c.args[-2:])
        if ad == "degistir" and ast.unparse(c.args[0]) == "kabuk100.CEKIRDEK":
            for x in c.args[2].elts:
                yield s.kalip(x, KABUK, *x.elts)

    s = Sinama("tests/qemu/dalga101_fp.py")
    kaynak, = (x.value for x in s.dugumler if isinstance(x, ast.Assign)
               and ast.unparse(x.targets[0]) == "kaynak")
    atamalar = [x for x in s.dugumler if isinstance(x, ast.Assign) and ast.unparse(x.targets[0]) == "hata"]
    ek, = (x for x in s.dugumler if isinstance(x, ast.Assign) and "len(hata)" in ast.unparse(x.value))
    for x, yol in zip(atamalar, (kaynak.body, kaynak.orelse), strict=True):
        yield s.kalip(x, "boot/"+s.hesapla(yol), x.value, ek.value.left.right,
                      bolum="FP_GERI", sayiyor=False)

    for n in (102, 103):
        s = Sinama(f"tests/qemu/sabotaj{n}.py", f"calistir_arm_sabotaj{n}")
        for grup in s.tablo("DENEYLER"):
            for x in grup.elts if n == 102 else [grup]:
                yield s.kalip(x, ARM, *x.elts[1:3], bolum="ramfb" if n == 102 else "")

    for n in (104, 105, 108, 109):
        kapi = "calistir_" + ("arm_" if n < 108 else "") + f"sabotaj{n}"
        s = Sinama(f"tests/qemu/sabotaj{n}.py", kapi)
        yield from s.ciftler(ARM, kapi="calistir_arm_sabotaj108" if n == 108 else kapi)
        for c in s.cagrilar("degistir"):
            kaynak, eski, yeni = c.args
            if ast.unparse(yeni) == "yeni":
                continue  # Yukarıdaki for tablosu.
            ad = ast.unparse(kaynak)
            if ad.startswith("dalga62.SAYFA"):
                yield s.kalip(c, "tests/qemu/dalga62.py", eski, yeni, bolum="liste")
            elif ast.unparse(eski) == "bekle":
                # Kaynakta iki işlev arasındaki dilimi değiştiren iç çağrı.
                yield s.kalip(c, ARM, *yeni.args, bolum="av_ag_bekle", adet=2, kapi="calistir_arm_sabotaj108")
            else:
                hedef = ARM
                if ad.startswith("CEKIRDEK"):
                    hedef = KABUK
                elif ad.startswith("Path(") or ad in ("s", "normal"):
                    hedef = MASA
                elif n == 105 and ad == "k":
                    hedef = "test/kullanici/ekranden.kem"
                yield s.kalip(c, hedef, eski, yeni)

    s = Sinama("tests/qemu/sabotaj107.py", "calistir_sabotaj107")
    masa, = (x.args[0].func.value for x in s.cagrilar("degis") if ast.unparse(x.args[0]).startswith("Path("))
    for x, (dene, arg) in s.dongu("dene", "arg"):
        yield s.kalip(x, {"pxe": KABUK, "masa": masa}[dene.id], *arg.elts[:2])

    for betik, kapi in [("uyku115", "calistir_arm_uyku115"), ("yanki109", "calistir_sabotaj109")]:
        s = Sinama(f"tests/qemu/{betik}.py", kapi)
        for c in s.cagrilar("degistir"):
            yield s.kalip(c, ARM, *c.args[1:])


def surucu():
    for n in (24, 25):
        s = Sinama(f"tests/drivers/dalga{n}_sabotaj.py")
        for x in s.tablo("DENEYLER"):
            kapi = "calistir_dalga25" if x.func.id == "deney" else s.hesapla(x.args[3].elts[-1])
            yield s.kalip(x, *x.args[:3], kapi="elle→"+kapi)
    s = Sinama("tests/drivers/uart/dalga75_sabotaj.py")
    for x in s.tablo("DENEY"):
        yield s.kalip(x, s.sabitler(x.lineno)["KAYNAK"], *x.elts[:2])
    s = Sinama("tests/drivers/dalga99/sabotaj.py", "calistir_chatgpt_kopru_bolum_99")
    for x in s.cagrilar("replace"):
        if ast.unparse(x.args[0]) == "kural":
            hedef = "drivers/uygulama/bicim.kem" if ast.unparse(x.func.value) == "metin" and x.lineno < next(
                n.lineno for n in s.agac.body if isinstance(n, ast.FunctionDef) and n.name == "panel_sabotaji"
            ) else "test/kullanici/dosyalar.kem"
            yield s.kalip(x, hedef, *x.args)

    s = Sinama("tests/drivers/omur140/boz.py", "omur140_boz")
    for x in s.cagrilar("degis"):
        if ast.unparse(x.args[0]) == "s":
            yield s.kalip(x, "test/kullanici/sunucu.kem", *x.args[1:])
    yield from s.ciftler("tests/qemu/bellek111.kem.in", bolum="nc")
    s = Sinama("tests/drivers/omur151/boz.py", "omur151_boz")
    yield from s.ciftler("test/kullanici/dosyalar.kem")
    for c in s.cagrilar("yaz"):
        if ast.unparse(c.args[-1]) == "yeni":
            continue
        if isinstance(c.args[1], ast.Name):
            dongu, = (x for x in s.dugumler if isinstance(x, ast.For) and c in ast.walk(x))
            adlar = s.hesapla(dongu.iter)
        else:
            adlar = [s.hesapla(c.args[1])]
        for ad in adlar:
            yield s.kalip(c, f"test/kullanici/{ad}.kem", *c.args[2:])


def oncekiler():
    for ad, tablo, bas in [("dalga11", "cases", 1), ("dalga11_irq", "cases", 1),
                            ("dalga12_disk", "LAYERS", 0), ("dalga14", "CASES", 1),
                            ("surec", "CASES", 2)]:
        s = Sinama(f"tools/codex/{ad}_sabotaj.py")
        for x in s.tablo(tablo):
            yield s.kalip(x, *x.elts[bas:bas+3])
    for ad in ("apic", "guc", "karma"):
        s = Sinama(f"tools/codex/dalga11_{ad}_sabotaj.py")
        for x in s.cagrilar("replace"):
            hedef = "f" if x.func.value.id == "saved" else "p"
            yield s.kalip(x, s.sabitler(x.lineno)[hedef], *x.args)
    s = Sinama("tools/codex/dalga12_blok_sabotaj.py")
    x, = s.cagrilar("replace")
    yield s.kalip(x, s.sabitler(x.lineno)["p"], *x.args[:2], bolum="LRU")
    s = Sinama("tools/codex/surec_sabotaj.py")
    x, = (x for x in s.cagrilar("replace") if isinstance(x.args[0], ast.Constant))
    yield s.kalip(x, "belgeler/KEMGU_OS_Syscall_ABI.md", *x.args[:2], sayiyor=False)


def araclar():
    s = Sinama("tests/drivers/masa139/palet.py", "calistir_masa139")
    for x, (a, b) in s.dongu("a", "b"):
        if s.hesapla(a):
            yield s.kalip(x, s.sabitler(x.lineno)["PENCERE"], a, b)
    s = Sinama("tests/qemu/ramfb_eski.py", "calistir_arm_sabotaj102")
    dal, govde = oku(RAMFB).split("// --- gövdeler ---\n")
    for x, (a, b) in s.dongu("eski", "yeni"):
        yield s.kalip(x, ARM, a, deger(b, {"dal": dal, "govde": govde}))
    s = Sinama("tools/kural/isaretle.py", "calistir_kural_sabotaj")
    for x in s.cagrilar("ek"):
        yer, ek = x.args
        if not isinstance(yer, ast.Call):
            continue
        islem = ast.unparse(yer.func)
        if islem in ("alan_yeri", "tek_yer"):
            alan = islem == "alan_yeri"
            eski = s.hesapla(yer.args[2 if alan else 1])
            bolum = "yapı " + s.hesapla(yer.args[1]) if alan else ""
            yield s.kalip(x, DER, eski, s.hesapla(ek)+eski, bolum=bolum)
        elif islem != "s.index":
            continue
        elif len(yer.args) == 1:
            eski = s.hesapla(yer.args[0])
            yield s.kalip(x, DER, eski, s.hesapla(ek)+eski, sayiyor=False)
        elif isinstance(yer.args[1], ast.Call) and ast.unparse(yer.args[1].func) == "s.index":
            eski = s.hesapla(yer.args[0])
            islev = s.hesapla(yer.args[1].args[0]).removeprefix("işlev ").removesuffix("(")
            yield s.kalip(x, DER, eski, s.hesapla(ek)+eski, bolum=islev, sayiyor=False)
    s = Sinama("tests/kural/boz.py", "calistir_kural_sabotaj")
    for x in s.cagrilar("replace"):
        if ast.unparse(x.func.value) == "kaynak":
            yield s.kalip(x, "tools/kural/olc.py", x.args[0], ast.unparse(x.args[1]),
                          neden="Yakalanan iz numarası korpus koşumunda belirleniyor")
    s = Sinama("tests/birim96/eslik.py", "calistir_birim96")
    yield from s.ciftler(s.yol, bolum="temel")
    s = Sinama("tools/derleme/dizin126.py")
    dongu, = (x for x in s.dugumler if isinstance(x, ast.For) and ast.unparse(x.target) == "n"
              and isinstance(x.iter, ast.Tuple))
    for x, (ad, eski, yeni) in s.dongu("ad", "eski", "yeni"):
        for n in s.hesapla(dongu.iter):
            yield s.kalip(x, DER, eski, deger(yeni, {"n": n}), bolum=s.hesapla(ad))
            if isinstance(yeni, ast.Constant):
                break
    for x in s.cagrilar("replace"):
        if isinstance(x.args[0], ast.Constant):
            yield s.kalip(x, DER, *x.args, sayiyor=False)

    rt = "runtime/kdl_runtime.c"
    s = Sinama("tools/derleme/sayi113.py")
    bas, = (x.value for x in s.dugumler if isinstance(x, ast.Assign) and ast.unparse(x.targets[0]) == "bas")
    yama, = s.cagrilar("replace")
    for x, (kosul, adet) in s.dongu("kosul", "adet"):
        adlar = {"kosul": s.hesapla(kosul)}
        yield s.kalip(x, rt, deger(bas, adlar), deger(yama.args[1], adlar), adet=s.hesapla(adet))
    for x in s.cagrilar("degistir"):
        yield s.kalip(x, rt, *x.args[1:])
    s = Sinama("tools/derleme/program112.py")
    for x in s.cagrilar("degistir"):
        yield s.kalip(x, "test/programlar110/zamanlayici.kem", *x.args[1:])
    s = Sinama("tools/derleme/sayac112.py")
    yama, = s.cagrilar("degistir")
    for x in s.cagrilar("ekle"):
        ad, a, b = x.args
        hedef = {"b": "runtime/kdl_bolge.c", "z": "runtime/kdl_dizi.inc", "s": rt}[ad.id]
        yield s.kalip(x, hedef, a, deger(yama.args[2], {"imza": s.hesapla(a), "ek": s.hesapla(b)}))

    s = Sinama("tests/lsp153/sabotaj.py")
    for x in s.tablo("BOZ"):
        yield s.kalip(x, "editor/vscode-kemgu/istemci.js", *x.elts[1:3])
    s = Sinama("tests/birim96/sabotaj.py", "calistir_birim96")
    for x in s.cagrilar("replace"):
        if ast.unparse(x.args[0]) == "karar":
            yield s.kalip(x, "tools/kemgu_artimli.py", *x.args)

    for x, (yeni,) in s.dongu("yeni"):
        yield s.kalip(x, "m.kemi", s.sabitler(x.lineno)["satir"], yeni, bolum="üretilen",
                      neden="Derleme anında üretilen modül arayüzü")
    for n in (130, 138):
        s = Sinama(f"tools/derleme/bozma{n}.py")
        for x in s.tablo("BOZMA"):
            if n == 130:
                bolum = "tanı" if s.hesapla(x.elts[0]) == "tanı" else ""
                yield s.kalip(x, DER, *x.elts[2:4], adet=s.hesapla(x.elts[4]), bolum=bolum)
            else:
                yield s.kalip(x, DER, *x.elts[1:3], bolum=s.hesapla(x.elts[0]))
    s = Sinama("tools/derleme/sabotaj142.py")
    for x in s.dugumler:
        if isinstance(x, ast.Yield):
            eski, yeni = x.value.elts[2:4]
            if isinstance(eski, ast.Call):
                nesne, = re.findall(r'"git", "show", "([^"]+)"', s.kod)
                git = subprocess.run(["git", "show", nesne], capture_output=True,
                                     env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
                if git.returncode:
                    yield s.kalip(x, DER, "işlev fh_ozet(", ast.unparse(yeni),
                                  neden=f"Yerel Git nesnesi bulunamadı ({nesne})")
                else:
                    def ozet(k):
                        i = k.index("işlev fh_ozet(")
                        return k[i:k.index("\n}", i)+2]
                    yield s.kalip(x, DER, ozet(oku(DER)), ozet(git.stdout.decode()))
            else:
                yield s.kalip(x, DER, eski, yeni)
    s = Sinama("test/tani136/sabotaj.py")
    kodlar = dict(re.findall(r'metin_esit\(k, "(P\d+)"\) \{ ver "([^"]*)";', oku(DER)))
    for x in s.tablo("degisim"):
        hedef = kodlar["P090"]
        yeni = deger(x.elts[1], {"metin": kodlar, "hedef": hedef})
        yield s.kalip(x, DER, hedef, yeni)


def listele():
    from diger import diger, tablolar, olcumler
    from kurulan import kurulanlar

    yield from tablolar()
    yield from diger()
    yield from olcumler()
    yield from kurulanlar()
    yield from qemu()
    yield from surucu()
    yield from oncekiler()
    yield from araclar()
