#!/usr/bin/env python3
"""GNU make tam takımını iki süreçte koşturur ve kapı sonuçlarını birleştirir."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import dataclass, field
from functools import partial
import json
import math
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import mkdtemp
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
from make_tarifleri import make_programi, onkosul_agaci, tarifleri_oku
from siniflar import KOK, agac, dogrula
from olcum import cpu_ornekleme, kaynaklari_yaz
from kabul import havuz_ortami

# Bu üç kapının kapsadığı ARM çalışma kümesi KVM gerektiren matrislerden
# bağımsızdır. UART mock, Spark imaj kapısının ortak önkoşuludur.
ARM_TCG_KOKLER = {"calistir_spark_imaj_denetimi", "calistir_arm_uart_mmio32"}
# Dalga 40: bu kapılar Spark'ta geçti, WSL2 ölçümünde aktarım, örnekleme, disk
# veya QMP IOAPIC başlığı kâhinlerinde düştü. Şemsiye ve yaprakları birlikte kalır.
WSL_YEREL_KAPILAR = {
    "calistir_bm_x86_ag_parca",
    "calistir_bm_x86_ag_saglamlik",
    "calistir_bm_x86_cok_surec",
    "calistir_bm_x86_disk",
    "calistir_bm_x86_msi",
    "calistir_bm_x86_smp_saglamlik",
    "calistir_bm_x86_smp_surec_hesap",
    "calistir_bm_x86_tcp_kayip",
    "calistir_bm_x86_tcp_secenek",
    "calistir_bm_x86_tcp_temel",
    "calistir_bm_x86_tcp_verim",
}


# Korpus içindeki koşullu senaryolar (ör. RAM hücresine özgü [24] satırı)
# kapı atlaması değildir. Konak önkoşulu yüzünden yapılan atlamalar aranır.
def atlama_satiri(satirlar):
    araclar = ("qemu", "ovmf", "lake", "lean", "fsck.fat", "mtools", "mkfs", "dtc", "socat")
    for satir in satirlar:
        kucuk = satir.casefold().strip()
        if kucuk.startswith("(") or not ("atlandı" in kucuk or "atlandi" in kucuk):
            continue
        if any(arac in kucuk for arac in araclar) and (
                " yok" in kucuk or "bulunamad" in kucuk or kucuk.startswith("atlandi (")):
            return satir.strip()
    return None


@dataclass
class Parca:
    ad: str
    hedefler: tuple
    kapsam: set
    tarifli: set
    onbellekli: set = field(default_factory=set)


def gecmis_sureleri(yol):
    try:
        satirlar = yol.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return {}
    sureler = {}
    hatalar = set()
    for satir in satirlar:
        alan = satir.split("\t")
        if len(alan) < 4:
            continue
        ad, bas, son, kod = alan[:4]
        if not ad.startswith("calistir_"):
            continue
        if kod != "0":
            hatalar.add(ad)
            continue
        try:
            sure = float(son) - float(bas)
        except ValueError:
            continue
        if math.isfinite(sure) and sure >= 0:
            sureler[ad] = sureler.get(ad, 0.0) + sure
    return {ad: sure for ad, sure in sureler.items() if ad not in hatalar}


def uzak_sirala(tarifler, hedefler, sureler):
    def agirlik(ad):
        return max((sureler.get(k, 0.0) for k in agac(tarifler, (ad,))), default=0.0)

    return tuple(sorted(hedefler, key=agirlik, reverse=True)) if sureler else hedefler


def kapi_gruplari(tarifler, hedefler):
    kumeler = []
    for ad in hedefler:
        yeni = ({ad}, agac(tarifler, (ad,)))
        kalan = []
        for kokler, kapsam in kumeler:
            if kapsam & yeni[1]:
                yeni[0].update(kokler)
                yeni[1].update(kapsam)
            else:
                kalan.append((kokler, kapsam))
        kumeler = [*kalan, yeni]
    return kumeler


def lpt_yerlesim(tarifler, siniflar, hedefler, kaynaklar, bellek, sureler, arm_tcg):
    """Paylaşılan kapıları tek grupta tutup iş yükünü make slotlarına böler."""
    gruplar = kapi_gruplari(tarifler, hedefler)
    izinli_arm = agac(tarifler, ARM_TCG_KOKLER & set(hedefler)) if arm_tcg else set()
    temiz = [s for s in sureler.values() if s > 0]
    varsayilan = median(temiz) if temiz else 1.0

    def agirlik(kapsam):
        return sum(sureler.get(k, varsayilan) for k in sorted(kapsam) if tarifler[k].komut)

    def uygunluk(kapsam):
        gereken = max((bellek.get(k, 0) for k in kapsam), default=0)
        if any(siniflar[k] != "x86-qemu" and k not in izinli_arm for k in kapsam):
            return [0]
        wsl_uyumlu = not kapsam.intersection(WSL_YEREL_KAPILAR)
        uzak = [i for i, bilgi in enumerate(kaynaklar[1:], 1)
                if gereken <= bilgi["konuk_havuzu_mib"]
                and (wsl_uyumlu or not bilgi.get("wsl"))]
        return uzak if uzak and kapsam & izinli_arm else [0, *uzak]

    agirlikli = [(kokler, agirlik(kapsam), uygunluk(kapsam)) for kokler, kapsam in gruplar]
    yuk = [0.0] * len(kaynaklar)
    yollar = [set() for _ in kaynaklar]
    for kokler, sure, uygun in sorted(agirlikli, key=lambda g: (len(g[2]), -g[1])):
        i = min(uygun, key=lambda i: ((yuk[i] + sure) / kaynaklar[i]["is"], -i))
        yollar[i].update(kokler)
        yuk[i] += sure
    return [uzak_sirala(tarifler, tuple(k for k in hedefler if k in yol), sureler)
            for yol in yollar]


def planla(tarifler, siniflar, kaynaklar=(), *, arm_tcg=False, sureler=None):
    sirali = tuple(dict.fromkeys(tarifler["test_tumu"].onkosullar))
    if len(kaynaklar) < 2:
        secimler = [("yerel", sirali)]
    else:
        from bellek import tablo_oku
        yollar = lpt_yerlesim(tarifler, siniflar, sirali, kaynaklar, tablo_oku(), sureler or {}, arm_tcg)
        adlar = ("yerel", "kosucu", "kosucu-2")
        secimler = [(adlar[i], yol) for i, yol in enumerate(yollar) if i == 0 or yol]
    parcalar = []
    gorulen = set()
    for ad, hedefler in secimler:
        kapsam = agac(tarifler, hedefler)
        if tekrar := gorulen & kapsam:
            raise ValueError(f"kapılar iki tarafa birden atanmış: {sorted(tekrar)}")
        gorulen.update(kapsam)
        # Dosya ürünleri sıcaksa onların tarifindeki alt-make çağrısı gerekmez.
        dogrudan = set().union(*(onkosul_agaci(tarifler, h) for h in hedefler))
        onbellekli = kapsam - dogrudan
        tarifli = {k for k in kapsam & dogrudan if tarifler[k].komut}
        if "calistir_lexer_test" in kapsam:  # gerçek tarif geçmişteki 'test' hedefinde
            tarifli.add("calistir_lexer_test")
        parcalar.append(Parca(ad, hedefler, kapsam, tarifli, onbellekli))
    if gorulen != siniflar.keys():
        raise ValueError(f"kapı kümesi değişti: {sorted(gorulen ^ siniflar.keys())}")
    return parcalar


def isci_ortam():
    adlar = {"MAKEFLAGS", "MFLAGS", "MAKEOVERRIDES", "MAKELEVEL", "GNUMAKEFLAGS",
             "KEMGU_TARIF_EK", "KEMGU_QEMU_KAYDI", "KEMGU_BELLEK_HAVUZU",
             "KEMGU_BELLEK_AYRILAN_HEDEF"}
    env = {k: v for k, v in os.environ.items() if k not in adlar}
    sarmal = KOK / "tests/qemu/sarmal"
    env["PATH"] = os.pathsep.join(p for p in os.get_exec_path()
                                  if not Path(p).resolve().is_relative_to(sarmal))
    env["KEMGU_TAM_TAKIM"] = "1"
    return env


def isci(kok, cikti, hedefler, is_sayisi):
    """Bir tarafın make çıktısını ve ölçümlerini kendi dizinine yazar."""
    cikti.mkdir(parents=True, exist_ok=True)
    build = kok / "build"
    build.mkdir(exist_ok=True)
    env = isci_ortam()
    kaynak_yolu = cikti / "kaynaklar.json"
    kaynaklar = (json.loads(kaynak_yolu.read_text(encoding="utf-8")) if kaynak_yolu.is_file()
                 else kaynaklari_yaz(cikti, is_sayisi))
    env.update(havuz_ortami(cikti / "bellek-havuzu", kaynaklar))
    olc = cikti / "zaman.ham.tsv"
    olc.touch()
    make = [make_programi(), "-k", f"-j{is_sayisi}", "--output-sync=target",
            f"ZAMAN_KAYDI={olc}", f"KEMGU_QEMU_KAYIT_DIZINI={cikti / 'qemu'}", *hedefler]
    disk = [sys.executable, "test/disk_denetimi.py"]
    bas = monotonic()
    with cpu_ornekleme(cikti / "cpu.procstat"), (cikti / "make.log").open("wb") as log:
        def kos(komut):
            return subprocess.run(komut, cwd=kok, env=env, stdout=log,
                                  stderr=subprocess.STDOUT, check=False).returncode

        taban = cikti / "disk.json"
        kod = kos([*disk, "basla", str(build), str(taban)])
        if kod == 0:
            kod = kos(make)
            disk_kodu = kos([*disk, "denetle", str(build), str(taban)])
            kod = kod or disk_kodu
    (cikti / "sonuc.json").write_text(
        json.dumps({"kod": kod, "sure": monotonic() - bas, "is": is_sayisi}) + "\n", encoding="utf-8")
    return kod


def birlestir(cikti, parcalar, siniflar, hatalar):
    basarisiz = False
    ozet = ["kapi\tsinif\tkonum\thizlandirici\tsure_sn\tkod"]
    zaman = []
    for parca in parcalar:
        dizin = cikti / parca.ad
        if parca.ad in hatalar:
            basarisiz = True
            for ad in sorted(parca.kapsam):
                ozet.append(f"{ad}\t{siniflar[ad]}\t{parca.ad}\t-\t-\ttaşıma-hatası")
            continue
        sonuc = json.loads((dizin / "sonuc.json").read_text(encoding="utf-8"))
        with (dizin / "make.log").open(encoding="utf-8", errors="replace") as log:
            atlas = atlama_satiri(log)
        if atlas:
            print(f"{parca.ad}: önkoşul yüzünden atlama: {atlas}", flush=True)
            basarisiz = True
        sureler = {}
        kodlar = {}
        for satir in (dizin / "zaman.ham.tsv").read_text(encoding="utf-8").splitlines():
            ad, bas, son, kod = satir.split("\t")
            if ad == "test" and "calistir_lexer_test" in parca.kapsam:
                ad = "calistir_lexer_test"
            if ad.startswith("calistir_") and ad not in parca.kapsam:
                raise ValueError(f"{parca.ad}: beklenmeyen kapı {ad}")
            sureler[ad] = sureler.get(ad, 0.0) + float(son) - float(bas)
            kodlar[ad] = kodlar.get(ad, 0) or int(kod)
            zaman.append(f"{satir}\t{siniflar.get(ad, 'diger')}")
        eksik = parca.tarifli - sureler.keys()
        if eksik:
            print(f"{parca.ad}: kapı kaydı eksik: {', '.join(sorted(eksik))}", flush=True)
            basarisiz = True
        for ad in sorted(parca.kapsam):
            dosya = dizin / "qemu" / f"{ad}.tsv"
            hizlar = set()
            if dosya.is_file():
                for satir in dosya.read_text(encoding="utf-8").splitlines():
                    mimari, hiz, _, _ = satir.split("\t")
                    hizlar.add(f"{mimari}/{hiz}")
            sure = sureler.get(ad, 0.0)
            kod = kodlar.get(ad, 0)
            durum = str(kod) if ad in sureler else (
                "eksik" if ad in eksik else "önbellek" if ad in parca.onbellekli else "şemsiye")
            ozet.append(f"{ad}\t{siniflar[ad]}\t{parca.ad}\t{','.join(sorted(hizlar)) or '-'}\t{sure:.6f}\t{durum}")
            basarisiz |= bool(kod)
        print(f"{parca.ad}: {len(parca.kapsam)} kapı, rc={sonuc['kod']}, "
              f"{sonuc['sure']:.1f} sn, günlük {dizin / 'make.log'}", flush=True)
        basarisiz |= bool(sonuc["kod"])
    for dosya, satirlar in (("kapilar.tsv", ozet), ("zaman.tsv", zaman)):
        (cikti / dosya).write_text("".join(s + "\n" for s in satirlar), encoding="utf-8")
    return int(basarisiz)


def koordinasyon(cikti, parcalar, siniflar, yerel, uzaklar=()):
    hatalar = {}
    with ThreadPoolExecutor(max_workers=len(parcalar)) as havuz:
        sonuclar = {
            parca.ad: havuz.submit(kos, cikti / parca.ad, parca.hedefler)
            for parca, kos in zip(parcalar, (yerel, *uzaklar), strict=True)
        }
        for ad, sonuc in sonuclar.items():
            try:
                sonuc.result()
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as hata:
                if isinstance(hata, subprocess.TimeoutExpired):
                    hata = f"zaman aşımı ({hata.timeout:g} sn)"
                tanim = f"{ad} kırmızı: {hata}"
                hatalar[ad] = tanim
                print(tanim, flush=True)
    if hatalar:
        (cikti / "hatalar.json").write_text(json.dumps(hatalar, ensure_ascii=False) + "\n",
                                             encoding="utf-8")
    return birlestir(cikti, parcalar, siniflar, hatalar)


def ana(kosucu, is_sayisi):
    from paket import yap
    from tasima import baglanti

    if is_sayisi <= 0:
        raise ValueError("yerel iş sayısı pozitif olmalı")
    tarifler = tarifleri_oku(KOK)
    siniflar = dogrula(tarifler)
    ana_dizin = KOK / "build/kosucu"
    ana_dizin.mkdir(parents=True, exist_ok=True)
    cikti = Path(mkdtemp(prefix="run-", dir=ana_dizin))

    def yerel(hedef, kapilar):
        return isci(KOK, hedef, kapilar, is_sayisi)

    # Taşıma, iki parça ayrılmadan önce bağlantının kullanılabilirliğini belirler.
    arm_tcg = os.environ.get("KOSUCU_ARM_TCG", "0")
    if arm_tcg not in ("0", "1"):
        raise ValueError("KOSUCU_ARM_TCG 0 veya 1 olmalı")
    if os.environ.get("KOSUCU_X86_TCG", "0") not in ("0", "1"):
        raise ValueError("KOSUCU_X86_TCG 0 veya 1 olmalı")
    adresler = tuple(s.strip() for s in kosucu.split(","))
    if (not all(adresler) or len(adresler) > 2 or len(set(adresler)) != len(adresler)
            or (len(adresler) > 1 and "yerel" in adresler)):
        raise ValueError("KOSUCU bir veya iki ayrı koşucu adresi ya da yerel olmalı")
    sahte_sayisi = sum(s.startswith("sahte:") for s in adresler)
    bas = monotonic()
    with ExitStack() as bag:
        uzaklar = []
        for adres in adresler:
            uzak = bag.enter_context(baglanti(adres, cikti, is_sayisi, sahte_sayisi=sahte_sayisi,
                                              yedek_yerel=len(adresler) == 1))
            if uzak is not None:
                uzaklar.append(uzak)
        if len(adresler) > 1 and not uzaklar:
            print("Hiçbir koşucuya ulaşılamadı. Tüm kapılar yerelde.", flush=True)
        sureler = gecmis_sureleri(KOK / "build/zaman.tsv") if uzaklar else None
        kaynaklar = [{"is": is_sayisi}, *(uzak.kaynaklar for uzak in uzaklar)]
        parcalar = planla(tarifler, siniflar, kaynaklar, arm_tcg=arm_tcg == "1", sureler=sureler)
        kip = "bölünmüş" if len(parcalar) > 1 else "yerel"
        print(f"Takım kipi: {kip}. Sonuç dizini: {cikti}", flush=True)
        if uzaklar and len(parcalar) > 1:
            paket = cikti / "kaynak.tar"
            kaynak = paket, yap(KOK, paket)
            konumlar = dict(zip(("kosucu", "kosucu-2"), uzaklar))
            uzaklar = [partial(konumlar[p.ad], kaynak=kaynak) for p in parcalar[1:]]
        else:
            if uzaklar:
                print("Koşuculara atanabilecek kapı yok. Tüm kapılar yerelde.", flush=True)
            uzaklar = []
        kod = koordinasyon(cikti, parcalar, siniflar, yerel, uzaklar)
    is_toplami = sum(
        json.loads(p.read_text(encoding="utf-8"))["is"]
        for parca in parcalar if (p := cikti / parca.ad / "sonuc.json").is_file()
    )
    komut = [sys.executable, str(KOK / "tools/kosucu/rapor.py"), str(cikti / "zaman.tsv"),
             str(KOK / "build"), "--kip", kip, "--duvar", str(monotonic() - bas),
             "--is", str(is_toplami or is_sayisi)]
    for parca in parcalar:
        dizin = cikti / parca.ad
        if (dizin / "kaynaklar.json").is_file():
            komut.extend(("--makine", parca.ad, str(dizin)))
    r = subprocess.run(komut, cwd=KOK, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    (cikti / "zaman_raporu.txt").write_bytes(r.stdout)
    print(r.stdout.decode("utf-8", errors="replace"), end="", flush=True)
    for ad in ("zaman.tsv", "kapilar.tsv", "zaman_raporu.txt"):
        gecici = ana_dizin / f"{ad}.yeni"
        gecici.write_bytes((cikti / ad).read_bytes())
        gecici.replace(KOK / "build" / ad)
    return kod or r.returncode


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kosucu", default=os.environ.get("KOSUCU", "yerel"))
    p.add_argument("--is", dest="is_sayisi", type=int, default=10)
    a = p.parse_args()
    try:
        return ana(a.kosucu, a.is_sayisi)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as hata:
        p.exit(1, f"Koşucu kırmızı: {hata}\n")


if __name__ == "__main__":
    raise SystemExit(main())
