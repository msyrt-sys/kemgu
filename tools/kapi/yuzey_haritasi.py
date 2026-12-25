#!/usr/bin/env python3
"""[D-864] G1 KAPI-YÜZEY HARİTASI: her `.kem` dizinini onu ÖLÇEN kapılara eşler.

Ders (G1): "kapı yeşil" yüzeyin ölçüldüğü anlamına gelmez — bir korpus dosyası hiçbir kapının
okumadığı yere konursa sessizce dışarıda kalır (C0/C1, D-356 sınıfı). Bu araç:
  * `belgeler/KAPI_YUZEY_HARITASI.md`yi kapi_haritasi.kaynak_grafi'den ÜRETİR (--yaz);
  * denetim kipinde (varsayılan) iki şeyi ister:
      (1) depodaki HER `.kem` dosyası `test_tumu` altındaki en az bir kapıca okunur;
      (2) belge güncel.
Graf kapı tariflerini + harness'ları + KEMGU `kullan` ithalatlarını izler (kapi_haritasi.py).
"""
import argparse
import difflib
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path, PurePosixPath

# [D-864] Belge ORTAMDAN BAĞIMSIZ: Makefile QEMU/OVMF varsa paket deposu önkoşulunu ekliyor (PAKET_DEPOSU_ON);
# yoksa birçok kapının girdi kümesi küçülüyordu (ölçüldü: `selfhost` 124 → 111 kapı) ve CI "bayat" diyordu.
# Harita her zaman TAM KAPSAM varsayımıyla üretilir.
os.environ["KEMGU_TARIF_EK"] = "PAKET_DEPOSU_ON=kem_os_paket_deposu KURULUM_QEMU=1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi_haritasi import KOK, harita_oku, kaynak_grafi  # noqa: E402

from kayit_denetimi import SURUCU_MK, dalga, disarida_oku, kapi, takimlar
from make_tarifleri import tarifleri_oku

BELGE = KOK / "belgeler/KAPI_YUZEY_HARITASI.md"
GOSTER = 6


def kem_dosyalari():
    # [D-864] Yalnız GIT'TE İZLENEN dosyalar: takım paralel koşarken kapıların ürettiği geçici/üretilmiş
    # .kem dosyaları (ör. `selfhost/konak.kem`, harness çalışma dosyaları) belgeyi ORTAMA bağlıyordu —
    # CI'da yerel yeşil belge "bayat" göründü. Git yoksa (arşiv kopyası) dosya sistemi taranır.
    try:
        cikti = subprocess.run(["git", "ls-files", "-z", "--", "*.kem"], cwd=KOK, capture_output=True, check=True)
        yield from sorted(x for x in cikti.stdout.decode("utf-8").split("\0") if x)
        return
    except (OSError, subprocess.CalledProcessError):
        pass
    for p in sorted(KOK.rglob("*.kem")):
        r = p.relative_to(KOK)
        if r.parts[0] in ("build", ".git"):
            continue
        yield r.as_posix()


def metin_uret(tuketici):
    dizinler = defaultdict(list)
    for f in kem_dosyalari():
        # [D-864] PurePosixPath: Windows'ta `str(Path(..).parent)` ters bölü üretiyordu (`drivers\\acilis`) →
        # Windows CI belgeyi "bayat" buldu (#337, ölçüldü).
        dizinler[PurePosixPath(f).parent.as_posix()].append(f)
    satirlar = [
        "# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)",
        "",
        "Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.",
        "Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı",
        "(D-869'da ölçüldü); \"her dosya en az bir kapıca okunur\" değişmezini kapının kendisi denetler.",
        "U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.",
        "(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).",
        f"Kapı listesi {GOSTER}'dan uzunsa ilk {GOSTER}'sı + kalan sayı gösterilir.",
        "",
        "| dizin | kapı | kapılar |",
        "|---|---|---|",
    ]
    for d in sorted(dizinler):
        dosyalar = dizinler[d]
        kapilar = set()
        for f in dosyalar:
            kapilar |= tuketici.get(f, set())
        ks = sorted(kapilar)
        goster = ", ".join(k.removeprefix("calistir_") for k in ks[:GOSTER])
        if len(ks) > GOSTER:
            goster += f" (+{len(ks) - GOSTER})"
        satirlar.append(f"| `{d}` | {len(ks)} | {goster} |")
    # Ayrı deneylerin kapsamını da aynı
    # kayıt grafından üret, ortak önkoşulları ilgili her takımda say.
    gruplar = takimlar(tarifleri_oku(KOK), tarifleri_oku(KOK, "Makefile", SURUCU_MK))
    gruplar["Gerekçeli istisna"] = disarida_oku().keys()
    satirlar.extend([
        "", "## Bağımsız takımlar", "",
        "Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.",
        "Ortak önkoşullar her ilgili satırda sayılır.",
        "İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.",
        "", "| takım | kapı | dalga hedefi |", "|---|---:|---:|",
    ])
    for ad, grup in gruplar.items():
        satirlar.append(f"| {ad} | {sum(map(kapi, grup))} | {sum(map(dalga, grup))} |")
    return "\n".join(satirlar) + "\n"


def kapsami_denetle(tuketici):
    # Toplu uyarı sayımı, dosyaya özgü bir korpus kapısının eksikliğini örtmesin.
    olcusuz = [f for f in kem_dosyalari()
               if not (tuketici.get(f, set()) - {"calistir_u045_tavan"})]
    if olcusuz:
        raise ValueError("HİÇBİR KAPI OKUMUYOR: " + ", ".join(olcusuz))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaz", action="store_true")
    a = ap.parse_args()
    harita_oku()
    tuketici = kaynak_grafi(KOK)
    metin = metin_uret(tuketici)
    if a.yaz:
        BELGE.write_text(metin, encoding="utf-8")
        print(f"yazıldı: {BELGE.relative_to(KOK)}")
        return 0
    hata = 0
    try:
        kapsami_denetle(tuketici)
    except ValueError as hata_metni:
        print(hata_metni)
        hata = 1
    mevcut = BELGE.read_text(encoding="utf-8") if BELGE.is_file() else ""
    if mevcut != metin:
        print("  🔴 belgeler/KAPI_YUZEY_HARITASI.md bayat: python3 tools/kapi/yuzey_haritasi.py --yaz")
        for satir in list(difflib.unified_diff(mevcut.splitlines(), metin.splitlines(), "belge", "üretilen", n=0, lineterm=""))[:12]:
            print(f"      {satir}")
        hata = 1
    n = sum(1 for _ in kem_dosyalari())
    if not hata:
        print(f"Kapı-yüzey haritası geçti: {n} .kem dosyasının hepsi en az bir kapıca okunuyor; belge güncel.")
    return hata


if __name__ == "__main__":
    sys.exit(main())
