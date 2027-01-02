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
from atlama import SATIR, olculmeyenler
from make_tarifleri import make_programi, onkosul_agaci, tarifleri_oku
from siniflar import KOK, agac, dogrula
from olcum import cpu_ornekleme, kaynaklari_yaz
from kabul import havuz_ortami
from kaynak import saglik, sagligi_yaz, yerel_is_sayisi
from sureler import gecmisi_oku, kaydet, medyanlar, profil, oranlar

# Bu üç kapının kapsadığı ARM çalışma kümesi KVM gerektiren matrislerden
# bağımsızdır. UART mock, Spark imaj kapısının ortak önkoşuludur.
ARM_TCG_KOKLER = {"calistir_spark_imaj_denetimi", "calistir_arm_uart_mmio32"}
# WSL2'de kırmızı veren veya iki hızlandırıcıyla da belirgin biçimde
# yavaş kalan kapı grupları Spark'ta kalır.
WSL_YEREL_KAPILAR = {
    "calistir_bm_x86_ag_arac",
    "calistir_bm_x86_ag_parca",
    "calistir_bm_x86_ag_saglamlik",
    "calistir_bm_x86_ag_udp",
    "calistir_bm_x86_cok_surec",
    "calistir_bm_x86_disk",
    "calistir_bm_x86_dosyalar",
    "calistir_bm_x86_ekran_fare",
    "calistir_bm_x86_http",
    "calistir_bm_x86_msi",
    "calistir_bm_x86_paket",
    "calistir_bm_x86_ps2_irq",
    "calistir_bm_x86_ps2_karma",
    "calistir_bm_x86_smp_saglamlik",
    "calistir_bm_x86_smp_surec_hesap",
    "calistir_bm_x86_tcp_kayip",
    "calistir_bm_x86_tcp_secenek",
    "calistir_bm_x86_tcp_temel",
    "calistir_bm_x86_tcp_verim",
    "calistir_bm_x86_uefi_kabuk",
    "calistir_x86_usb_matris",
}


# Korpus içindeki koşullu senaryolar (ör. RAM hücresine özgü [24] satırı)
# kapı atlaması değildir. Konak önkoşulu yüzünden yapılan atlamalar aranır.
def atlama_satirlari(satirlar):
    araclar = ("qemu", "ovmf", "lake", "lean", "fsck.fat", "mtools", "mkfs", "dtc", "socat",
               "keytool", "java", "xorriso", "arm efi")
    for satir in satirlar:
        m = SATIR.match(satir)
        if m and any(arac in m[1].casefold() for arac in araclar):
            yield satir.strip()


def atlama_satiri(satirlar):
    return next(atlama_satirlari(satirlar), None)


@dataclass
class Parca:
    ad: str
    hedefler: tuple
    kapsam: set
    tarifli: set
    onbellekli: set = field(default_factory=set)


def hedefleri_sirala(tarifler, hedefler, sureler):
    # Bu kökler sonraki kapılar için ortak ürünleri, özellikle derleyiciyi
    # ve disk imajını, ilk make işlerinde başlatır.
    once = {"calistir_codegen_bootstrap", "calistir_altin_sonuc", "calistir_bm_x86_disk"}

    from rapor import bagimlilik_zinciri

    def agirlik(ad):
        # Paralel kardeşleri seri sayma. Alt make ile erişilen ek kapılar
        # da eski en uzun tek kapı hesabının içinde kalır.
        alt = [sureler.get(k, 0.0) for k in sorted(agac(tarifler, (ad,)))]
        zincir, _ = bagimlilik_zinciri(tarifler, sureler, ad)
        return ad in once, max([zincir, *alt]), sum(alt)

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
    yerel = sureler[0]
    temiz = [s for s in yerel.values() if s > 0]
    varsayilan = median(temiz) if temiz else 1.0
    tahminler = [{k: yerel.get(k, varsayilan) for k in siniflar}]
    for bilgi, olcum in zip(kaynaklar[1:], sureler[1:], strict=True):
        oran = oranlar(siniflar, yerel, olcum, wsl=bilgi.get("wsl"))
        tahminler.append({k: olcum.get(k, tahminler[0][k] * oran[sinif])
                          for k, sinif in siniflar.items()})

    def uygunluk(kapsam):
        gereken = max((bellek.get(k, 0) for k in kapsam), default=0)
        if any(siniflar[k] != "x86-qemu" and k not in izinli_arm for k in kapsam):
            return [0]
        wsl_uyumlu = not kapsam.intersection(WSL_YEREL_KAPILAR)
        uzak = [i for i, bilgi in enumerate(kaynaklar[1:], 1)
                if gereken <= bilgi["konuk_havuzu_mib"]
                and (wsl_uyumlu or not bilgi.get("wsl"))]
        return [0, *uzak]

    agirlikli = []
    for kokler, kapsam in gruplar:
        uygun = uygunluk(kapsam)
        kapilar = sorted(k for k in kapsam if tarifler[k].komut)
        agirlik = {}
        for i in uygun:
            bilgi = kaynaklar[i]
            isler = bilgi.get("etkin_is", bilgi["is"])
            havuz = bilgi.get("konuk_havuzu_mib") or math.inf
            # Havuzun çoğunu tek başına kullanan bir matris, make işinin
            # yanında diğer misafirlerin yürütme kapasitesini de tüketir.
            agirlik[i] = sum(tahminler[i][k] * max(1 / isler, bellek.get(k, 0) / havuz)
                             for k in kapilar)
        uzun = {i: max((tahminler[i][k] for k in kapilar), default=0) for i in uygun}
        agirlikli.append((kokler, agirlik, uzun, uygun))
    yuk = [0.0] * len(kaynaklar)
    taban = [0.0] * len(kaynaklar)
    bitis = [0.0] * len(kaynaklar)
    yollar = [set() for _ in kaynaklar]
    for kokler, agirlik, uzun, uygun in sorted(agirlikli, key=lambda g: (len(g[3]), -min(g[1].values()))):
        def bitis_tahmini(i):
            return max(taban[i], uzun[i], yuk[i] + agirlik[i])

        i = min(uygun, key=lambda i: (max(max(bitis), bitis_tahmini(i)), bitis_tahmini(i), -i))
        bitis[i] = bitis_tahmini(i)
        yollar[i].update(kokler)
        yuk[i] += agirlik[i]
        taban[i] = max(taban[i], uzun[i])
    return [hedefleri_sirala(tarifler, tuple(k for k in hedefler if k in yol), tahmin or {})
            for yol, tahmin in zip(yollar, sureler, strict=True)]


def planla(tarifler, siniflar, kaynaklar=(), *, arm_tcg=False, sureler=None):
    sirali = tuple(dict.fromkeys(tarifler["test_tumu"].onkosullar))
    # Ortak derleme önkoşulları paylaşılabilir. Bağımsız deneyler tam
    # takımın yerel veya uzak parçasına hiçbir yoldan girmemeli.
    ayri = {ad for ad in agac(tarifler, sirali) if ad.startswith("calistir_surucu84_")}
    if ayri:
        raise ValueError(f"Bağımsız sürücü kapısı tam takımda: {sorted(ayri)}")
    if len(kaynaklar) < 2:
        secimler = [("yerel", sirali)]
    else:
        from bellek import tablo_oku
        if sureler is None:
            sureler = [{} for _ in kaynaklar]
        yollar = lpt_yerlesim(tarifler, siniflar, sirali, kaynaklar, tablo_oku(), sureler, arm_tcg)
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


def birlestir(cikti, parcalar, siniflar, hatalar, yedekler):
    basarisiz = False
    ozet = ["kapi\tsinif\tkonum\thizlandirici\tsure_sn\tkod"]
    zaman = []
    for parca in parcalar:
        yedek = parca.ad in yedekler
        dizin = cikti / (f"yerel-yedek-{parca.ad}" if yedek else parca.ad)
        if parca.ad in hatalar:
            basarisiz = True
            for ad in sorted(parca.kapsam):
                ozet.append(f"{ad}\t{siniflar[ad]}\t{parca.ad}\t-\t-\ttaşıma-hatası")
            continue
        sonuc = json.loads((dizin / "sonuc.json").read_text(encoding="utf-8"))
        with (dizin / "make.log").open(encoding="utf-8", errors="replace") as log:
            atlas = list(atlama_satirlari(log))
            log.seek(0)
            olculmeyen = olculmeyenler(log.read())
        if olculmeyen:
            # Kapıyı düşürmez (makine farkı), ama yeşil özetin içinde kaybolmaz.
            print(f"{parca.ad} · ölçülemeyen ölçüt ({len(olculmeyen)})", *olculmeyen, sep="\n", flush=True)
        if atlas:
            print(f"{parca.ad} · önkoşul yüzünden atlama ({len(atlas)})", *atlas, sep="\n", flush=True)
            basarisiz = True
        sureler = {}
        kodlar = {}
        for satir in (dizin / "zaman.ham.tsv").read_text(encoding="utf-8").splitlines():
            ad, bas, son, kod = satir.split("\t")
            if ad == "test" and "calistir_lexer_test" in parca.kapsam:
                ad = "calistir_lexer_test"
            # Kök takımın kapısı yanlış parçada koşmuş olamaz. Kök takımda OLMAYAN ad, bir şemsiye
            # kapının alt make ile çağırdığı iç hedeftir (ör. calistir_x86_ps_yigin → calistir_ps_qmp).
            if ad in siniflar and ad not in parca.kapsam:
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
            konum = "yerel-yedek" if yedek else parca.ad
            ozet.append(f"{ad}\t{siniflar[ad]}\t{konum}\t{','.join(sorted(hizlar)) or '-'}\t{sure:.6f}\t{durum}")
            basarisiz |= bool(kod)
        print(f"{dizin.name}: {len(parca.kapsam)} kapı, rc={sonuc['kod']}, "
              f"{sonuc['sure']:.1f} sn, günlük {dizin / 'make.log'}", flush=True)
        basarisiz |= bool(sonuc["kod"])
    for dosya, satirlar in (("kapilar.tsv", ozet), ("zaman.tsv", zaman)):
        (cikti / dosya).write_text("".join(s + "\n" for s in satirlar), encoding="utf-8")
    return int(basarisiz)


def koordinasyon(cikti, parcalar, siniflar, yerel, uzaklar=(), *, bas=None):
    from tasima import BaglantiKoptu

    hatalar = {}
    yedekler = {}
    evreler = {}
    bas = monotonic() if bas is None else bas

    def olc(kos, dizin, hedefler):
        ilk = monotonic() - bas
        try:
            return kos(dizin, hedefler)
        finally:
            evreler[dizin.name] = [ilk, monotonic() - bas]

    def hata_yaz(ad, hata):
        if isinstance(hata, subprocess.TimeoutExpired):
            hata = f"zaman aşımı ({hata.timeout:g} sn)"
        tanim = f"{ad} kırmızı: {hata}"
        hatalar[ad] = tanim
        print(tanim, flush=True)

    with ThreadPoolExecutor(max_workers=len(parcalar)) as havuz:
        sonuclar = {
            parca.ad: havuz.submit(olc, kos, cikti / parca.ad, parca.hedefler)
            for parca, kos in zip(parcalar, (yerel, *uzaklar), strict=True)
        }
        for ad, sonuc in sonuclar.items():
            try:
                sonuc.result()
            except BaglantiKoptu as hata:
                if ad == "yerel":
                    hata_yaz(ad, hata)
                else:
                    yedekler[ad] = str(hata)
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as hata:
                hata_yaz(ad, hata)
    if yedekler:
        (cikti / "yedekler.json").write_text(json.dumps(yedekler, ensure_ascii=False) + "\n",
                                             encoding="utf-8")
        for parca in parcalar:
            if parca.ad in yedekler:
                print(f"{parca.ad}: {yedekler[parca.ad]}. "
                      "Sonucu doğrulanamayan kapılar Spark'ta çalışıyor.", flush=True)
                try:
                    olc(yerel, cikti / f"yerel-yedek-{parca.ad}", parca.hedefler)
                except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as hata:
                    hata_yaz(parca.ad, hata)
    if hatalar:
        (cikti / "hatalar.json").write_text(json.dumps(hatalar, ensure_ascii=False) + "\n",
                                             encoding="utf-8")
    (cikti / "evreler.json").write_text(json.dumps(evreler) + "\n", encoding="utf-8")
    return birlestir(cikti, parcalar, siniflar, hatalar, yedekler)


def ana(kosucu, is_sayisi):
    from bellek import tablo_oku
    from kabul import kapasite
    from paket import yap
    from tasima import baglanti

    if is_sayisi <= 0:
        raise ValueError("yerel iş sayısı pozitif olmalı")
    tarifler = tarifleri_oku(KOK)
    siniflar = dogrula(tarifler)
    ana_dizin = KOK / "build/kosucu"
    gecmis_yolu = ana_dizin / "sure-gecmisi.json"
    ana_dizin.mkdir(parents=True, exist_ok=True)
    cikti = Path(mkdtemp(prefix="run-", dir=ana_dizin))
    is_sayisi = yerel_is_sayisi(is_sayisi, KOK)
    yerel_bilgi = {}
    if Path("/proc/meminfo").is_file():
        try:
            yerel_bilgi = saglik(cikti)
            sagligi_yaz(cikti / "saglik-yerel.json", "yerel", yerel_bilgi)
        except (OSError, ValueError) as hata:
            raise ValueError(f"yerel takım sağlık denetimi: {hata}") from hata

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
        for sira, adres in enumerate(adresler, 1):
            uzak = bag.enter_context(baglanti(adres, cikti, is_sayisi, sahte_sayisi=sahte_sayisi,
                                             yedek_yerel=len(adresler) == 1, arm_tcg=arm_tcg == "1",
                                             yerel_llvm=yerel_bilgi.get("llvm_ana"),
                                             saglik_adi=f"saglik-kosucu-{sira}.json"))
            if uzak is not None:
                uzaklar.append(uzak)
        if len(adresler) > 1 and not uzaklar:
            print("Hiçbir koşucuya ulaşılamadı. Tüm kapılar yerelde.", flush=True)
        tcg = os.environ.get("KOSUCU_X86_TCG") == "1" or os.environ.get("KEMGU_HIZLANDIRICI") == "tcg"
        kimlikler = ["yerel", *(profil(uzak.adres, wsl=uzak.kaynaklar["wsl"], tcg=tcg)
                                for uzak in uzaklar)]
        gecmis = gecmisi_oku(gecmis_yolu)
        sureler = medyanlar(gecmis, kimlikler)
        # Ara takımlarda -j10 Spark ve -j12 WSL2 yaklaşık sekiz eşdeğer
        # işi taşıdı. Bellek bekleme ve önkoşul aralıkları make işini azaltır.
        kaynaklar = [{"is": is_sayisi, "etkin_is": max(1, is_sayisi * .8)}]
        if yerel_bilgi:
            kaynaklar[0]["konuk_havuzu_mib"] = kapasite(yerel_bilgi["kullanilabilir_mib"], is_sayisi)
        for uzak in uzaklar:
            bilgi = uzak.kaynaklar
            kaynaklar.append({**bilgi, "etkin_is": max(1, bilgi["is"] * (2 / 3 if bilgi["wsl"] else 1))})
        parcalar = planla(tarifler, siniflar, kaynaklar, arm_tcg=arm_tcg == "1", sureler=sureler)
        if yerel_bilgi:
            tablo = tablo_oku()
            gereken = max((tablo.get(ad, 0) for ad in parcalar[0].kapsam), default=0)
            tavan = kaynaklar[0]["konuk_havuzu_mib"]
            if tavan < gereken:
                raise ValueError(f"yerel konuk havuzu {tavan} MiB, en büyük kapı {gereken} MiB gerektiriyor")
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
        kod = koordinasyon(cikti, parcalar, siniflar, yerel, uzaklar, bas=bas)
    takim_suresi = monotonic() - bas
    konumlar = dict(zip(("yerel", "kosucu", "kosucu-2"), kimlikler))
    is_toplami = sum(
        json.loads(p.read_text(encoding="utf-8"))["is"]
        for parca in parcalar if (p := cikti / parca.ad / "sonuc.json").is_file()
    )
    komut = [sys.executable, str(KOK / "tools/kosucu/rapor.py"), str(cikti / "zaman.tsv"),
             str(KOK / "build"), "--kip", kip, "--duvar", str(takim_suresi),
             "--is", str(is_toplami or is_sayisi), "--kosum", str(cikti), "--gecmis", str(gecmis_yolu)]
    for dizin in sorted(cikti.iterdir()):
        if (dizin / "kaynaklar.json").is_file():
            komut.extend(("--makine", dizin.name, str(dizin)))
            komut.extend(("--profil", dizin.name, konumlar.get(dizin.name, "yerel")))
    r = subprocess.run(komut, cwd=KOK, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    kaydet(gecmis_yolu, cikti / "kapilar.tsv", {**konumlar, "yerel-yedek": "yerel"})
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
