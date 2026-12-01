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
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi_haritasi import KOK, kaynak_grafi  # noqa: E402

BELGE = KOK / "belgeler/KAPI_YUZEY_HARITASI.md"
GOSTER = 6


def kem_dosyalari():
    for p in sorted(KOK.rglob("*.kem")):
        r = p.relative_to(KOK)
        if r.parts[0] in ("build", ".git"):
            continue
        yield r.as_posix()


def metin_uret(tuketici):
    dizinler = defaultdict(list)
    for f in kem_dosyalari():
        dizinler[str(Path(f).parent)].append(f)
    satirlar = [
        "# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)",
        "",
        "Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.",
        "Her `.kem` dizini için: dosya sayısı, en az bir kapının okuduğu dosya sayısı ve o kapılar",
        "(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).",
        f"Kapı listesi {GOSTER}'dan uzunsa ilk {GOSTER}'sı + kalan sayı gösterilir.",
        "",
        "| dizin | dosya | ölçülen | kapı | kapılar |",
        "|---|---|---|---|---|",
    ]
    for d in sorted(dizinler):
        dosyalar = dizinler[d]
        kapilar = set()
        olculen = 0
        for f in dosyalar:
            k = tuketici.get(f, set())
            if k:
                olculen += 1
                kapilar |= k
        ks = sorted(kapilar)
        goster = ", ".join(k.removeprefix("calistir_") for k in ks[:GOSTER])
        if len(ks) > GOSTER:
            goster += f" (+{len(ks) - GOSTER})"
        satirlar.append(f"| `{d}` | {len(dosyalar)} | {olculen} | {len(ks)} | {goster} |")
    return "\n".join(satirlar) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaz", action="store_true")
    a = ap.parse_args()
    tuketici = kaynak_grafi(KOK)
    metin = metin_uret(tuketici)
    if a.yaz:
        BELGE.write_text(metin, encoding="utf-8")
        print(f"yazıldı: {BELGE.relative_to(KOK)}")
        return 0
    hata = 0
    olcusuz = [f for f in kem_dosyalari() if not tuketici.get(f)]
    for f in olcusuz:
        print(f"  🔴 {f} — HİÇBİR KAPI OKUMUYOR (korpusa konmuş ama ölçülmüyor; bir harness'a bağla)")
        hata = 1
    mevcut = BELGE.read_text(encoding="utf-8") if BELGE.is_file() else ""
    if mevcut != metin:
        print("  🔴 belgeler/KAPI_YUZEY_HARITASI.md bayat: python3 tools/kapi/yuzey_haritasi.py --yaz")
        hata = 1
    n = sum(1 for _ in kem_dosyalari())
    if not hata:
        print(f"Kapı-yüzey haritası geçti: {n} .kem dosyasının hepsi en az bir kapıca okunuyor; belge güncel.")
    return hata


if __name__ == "__main__":
    sys.exit(main())
