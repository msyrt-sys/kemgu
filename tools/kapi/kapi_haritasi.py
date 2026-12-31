"""Make tüketicilerini, harness girdilerini ve geçişli KEMGU modüllerini eşler."""

import argparse
import ast
from fnmatch import fnmatchcase
import re
import subprocess
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

from make_tarifleri import onkosul_agaci, tarifleri_oku
from u045_tavan import kem_dosyalari as u045_dosyalari

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "test"))
from cekirdek_modulleri import dogrudan_moduller

DIZIN_HARITA = KOK / "test/kapi_haritasi.d"
SURUCU_TABLOSU = Path(__file__).with_name("surucu_kapilari.tsv")
# Kabuğun ve Python'un yer tutucuları dosya deseni olarak genişletilir. Böylece
# örneğin {MODE}_qtest.kem bütün olası kipleri kapsar.
YOL = re.compile(
    r"(?<![\w/])((?:boot|test|tests|drivers|runtime|stdlib|tools|otomasyon|belgeler|selfhost)/"
    r"(?:[\w./*?-]|\$?\{\w+\}|\$\w+)+?\.(?:kem|py|sh|md))\b"
)
# [D-864] G1: harness'ın DİZİN olarak andığı korpus (`d=test/arayuz` + `$d/*.kem`) ve kâhinlerin çıplak adla
# derlediği konuklar (`deney_derle(td, 'arm_x_konuk.kem')` → tests/qemu/). KONUK olmadan konuk dosyaları yalnız
# dizin anan kapılara bağlanıyordu (yanlış kapı kümesi; ölçüldü: harita belgesi değişiyor).
KONUK = re.compile(r"""deney_derle\([^,]+,\s*['"](\w+\.kem)['"]""")
DIZIN = re.compile(r"(?<![\w/])((?:test|tests)/[\w/]+?)/?(?=[\s\"';)]|$)")
KOK_GLOB = re.compile(r"""Path\(['"]([\w/-]+)['"]\)\.glob\(['"]([\w.*-]+\.kem)['"]\)""")
BELGE_KAPILARI = ("calistir_belge_kapisi", "calistir_bm_x86_belge15")
SURUCU_BASLIGI = "# Kaynak içe aktarmalarından üretilen sürücü satırları"


def kaynak_grafi(kok, *, tarifler=None, kapilar=None):
    if tarifler is None:
        tarifler = tarifleri_oku(kok)

    genis = kapilar is not None
    uzantilar = (".kem", ".sh", ".py", ".md")
    if genis:
        uzantilar += (".c", ".h", ".S")

    @cache
    def yollar(desen):
        desen = re.sub(r"\$?\{\w+\}|\$\w+", "*", desen)
        if ".." in Path(desen).parts:
            return ()
        return tuple(
            p.relative_to(kok).as_posix() for p in kok.glob(desen) if p.is_file()
        )

    @cache
    def kaynak_adlari(metin):
        metin = "\n".join(
            s for s in metin.splitlines() if not s.lstrip().startswith("#")
        )
        desenler = set(YOL.findall(metin))
        # Bu kâhin seçiliyken ad çağıran tarifte SUREC_KAHIN olarak verilir.
        # Bütün Python dosyalarını olası girdi saymak ilgisiz kapıları da seçer.
        desenler.discard("tests/qemu/$SUREC_KAHIN.py")
        desenler.update(f"{a}/{b}" for a, b in KOK_GLOB.findall(metin))
        desenler.update(f"tests/qemu/{ad}" for ad in KONUK.findall(metin))
        desenler.update(
            f"{d}/*.kem" for d in DIZIN.findall(metin) if (kok / d).is_dir()
        )
        desenler.update(
            f"tests/qemu/{ad}.py" for ad in re.findall(r"\bSUREC_KAHIN=(\w+)", metin)
        )
        return {p for desen in desenler for p in yollar(desen)}

    @cache
    def girdiler(ad):
        p = kok / ad
        if ad.startswith("tools/kapi/"):
            # Üst testlerde geçen örnek dosya adları KEMGU derlemesine girmez.
            return set()
        if ad.endswith(".kem"):
            return {d.relative_to(kok).as_posix() for _, d in dogrudan_moduller(p, kok)}
        if ad.endswith((".sh", ".py")):
            metin = p.read_text(encoding="utf-8")
            bulunan = kaynak_adlari(metin)
            if ad.endswith(".py"):
                for n in ast.walk(ast.parse(metin)):
                    if isinstance(n, ast.ImportFrom) and n.module:
                        isimler = (n.module,)
                    elif isinstance(n, ast.Import):
                        isimler = (a.name for a in n.names)
                    else:
                        continue
                    for isim in isimler:
                        komsu = p.with_name(isim.split(".")[0] + ".py")
                        if komsu.is_file():
                            bulunan.add(komsu.relative_to(kok).as_posix())
            return bulunan
        return set()

    def yapim_girdileri(ad):
        bekleyen = [ad]
        gorulen = set()
        bulunan = set()
        while bekleyen:
            hedef = bekleyen.pop()
            if hedef in gorulen or hedef not in tarifler:
                continue
            gorulen.add(hedef)
            t = tarifler[hedef]
            bulunan.update(kaynak_adlari(t.komut))
            if genis:
                bulunan.update(p for p in re.findall(r"\b(?:runtime|boot|test|tests)/[\w/.-]+\.(?:c|h|S)\b", t.komut)
                               if (kok / p).is_file())
            for on in t.onkosullar:
                if on.endswith(uzantilar) and (kok / on).is_file():
                    bulunan.add(on)
                elif on in tarifler:
                    bekleyen.append(on)
        return bulunan

    tuketici = defaultdict(set)
    # Varsayılan harita yalnız kısa takımdır. Geniş grafiğe girecek adları
    # çağıran, make kayıt denetiminin takım ayrımından alır.
    if kapilar is None:
        kapilar = {k for k in onkosul_agaci(tarifler, "test_tumu")
                   if k.startswith("calistir_") and tarifler[k].komut}
    for kapi in kapilar:
        # Bağımsız bölümler zamanlamada ayrı, kaynak seçiminde şemsiyeleriyle temsil edilir.
        kok_kapi, ayirac, _ = kapi.partition("_bolum_")
        sahip = (kok_kapi if ayirac and kok_kapi in tarifler
                 and kapi in tarifler[kok_kapi].onkosullar else kapi)
        girdiler_kapi = yapim_girdileri(kapi)
        if kapi == "calistir_u045_tavan":
            # Kaynak kümesi tarifteki globdan değil, git ve fikstür hariçlerinden gelir.
            girdiler_kapi.update(u045_dosyalari(kok))
            girdiler_kapi.update({"tools/kapi/guvensiz.py", "tools/kapi/guvensiz.tsv"})
            girdiler_kapi.update(p.relative_to(kok).as_posix()
                                 for p in (kok / "test/kullanici").rglob("*.kem.in"))
        bekleyen = list(girdiler_kapi)
        gorulen = set()
        while bekleyen:
            ad = bekleyen.pop()
            if ad in gorulen:
                continue
            gorulen.add(ad)
            tuketici[ad].add(sahip)
            bekleyen.extend(girdiler(ad) - gorulen)
    return tuketici


def surucu_kapilari(kok, tuketici):
    alanlar = {
        p.relative_to(kok).parts[1] for p in (kok / "drivers").glob("*/**/*.kem")
    }
    sonuc = {alan: set() for alan in sorted(alanlar)}
    for yol, hedefler in tuketici.items():
        bolum = Path(yol).parts
        if bolum[0] == "drivers" and len(bolum) >= 3 and bolum[1] in sonuc:
            sonuc[bolum[1]].update(hedefler)
    return sonuc


def harita_oku(dizin=DIZIN_HARITA, surucu=SURUCU_TABLOSU):
    # Sabit sıra yalnız tekrarlanabilir çıktı içindir. Eşleşmede öncelik yok.
    parcalar = sorted(dizin.glob("*.tsv"), key=lambda p: p.name)
    if not parcalar:
        raise ValueError(f"Kapı haritası boş: {dizin}")
    konumlar = {}
    satirlar = []
    for yol in [*parcalar, surucu]:
        if yol == surucu:
            satirlar.append(SURUCU_BASLIGI)
        for no, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
            if satir == SURUCU_BASLIGI:
                raise ValueError(f"{yol}:{no} ayrılmış sürücü başlığı")
            if satir and not satir.startswith("#"):
                desen = satir.partition("\t")[0].removeprefix("+")
                konum = f"{yol}:{no}"
                if desen in konumlar:
                    raise ValueError(f"Çift desen {desen}: {konumlar[desen]} ve {konum}")
                konumlar[desen] = konum
            satirlar.append(satir)
    return "\n".join(satirlar) + "\n"


def tutan_desenler(kurallar, yol):
    return (d for d in kurallar if fnmatchcase(yol, d.removeprefix("+")))


def eslesme(kurallar, yol):
    """Tutan satırlar ve kapıları. Eşleşmeyen yolun politikası çağırana aittir."""
    desenler = sorted(tutan_desenler(kurallar, yol))
    return desenler, frozenset().union(*(kurallar[d] for d in desenler))


def haritayi_denetle(kurallar, dosyalar, hedefler):
    """Her satır en az bir dosyada seçilmeli ve kayıtlı kapılara bağlanmalı."""
    bilinmeyen = {d: sorted(k - hedefler) for d, k in kurallar.items() if k - hedefler}
    if bilinmeyen:
        raise ValueError(f"Haritada olmayan veya takım dışı kapı: {bilinmeyen}")
    olu = set(kurallar)
    for yol in dosyalar:
        desenler, _ = eslesme(kurallar, yol)
        olu.difference_update(desenler)
    if olu:
        raise ValueError(f"Ölü harita satırları: {sorted(olu)}")


def depo_denetle(kurallar, tarifler):
    takim = onkosul_agaci(tarifler, "test_tumu")
    ek = set(tarifler["kapi_secili_ek"].onkosullar) if "kapi_secili_ek" in tarifler else set()
    hedefler = {k for k in takim | ek if k in tarifler
                and (tarifler[k].komut or tarifler[k].onkosullar)}
    # Geçici dosyalar silinmiş bir girdiyi canlı gösteremez.
    if (KOK / ".git").exists():
        veri = subprocess.check_output(["git", "ls-files", "-z"], cwd=KOK)
        dosyalar = (y for y in veri.decode("utf-8").split("\0") if y and (KOK / y).is_file())
    else:
        dosyalar = (p.relative_to(KOK).as_posix() for p in KOK.rglob("*")
                    if p.relative_to(KOK).parts[0] != "build" and p.is_file())
    haritayi_denetle(kurallar, dosyalar, hedefler)


def harita_metni(alanlar, metin):
    sabit, ayir, _ = metin.partition(SURUCU_BASLIGI + "\n")
    if not ayir:
        raise ValueError("Tabloda üretilen sürücü bölümü bulunamadı")
    satirlar = [sabit.rstrip("\n"), SURUCU_BASLIGI]
    for alan, kapilar in sorted(alanlar.items()):
        satirlar.append(
            f"drivers/{alan}/*\t" + (" ".join(sorted(kapilar)) or "test_tumu")
        )
    return "\n".join(satirlar) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    a = p.parse_args()
    metin = harita_metni(
        surucu_kapilari(KOK, kaynak_grafi(KOK)), harita_oku()
    )
    if a.yaz:
        _, _, suruculer = metin.partition(SURUCU_BASLIGI + "\n")
        SURUCU_TABLOSU.write_text(suruculer, encoding="utf-8")
    else:
        print(metin, end="")
