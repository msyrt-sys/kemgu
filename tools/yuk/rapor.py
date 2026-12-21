"""Dalga 74 günlüklerinde başarı satırlarını say, eksik turları gizleme."""
import argparse
import json
from pathlib import Path
import re
from statistics import median

from tekrar import ATLAMA

ISARETLER = {
    "calistir_arm_zaman_orani": ("CNTV frekans=", "EL2 giriş, EL1 çalışma doğrulandı"),
    "calistir_arm_smp_paralel": ("ARM ASAL tcg vCPU=",),
    "calistir_bm_x86_paket": ("Paket HTTP + FAT32", "Paket yerel FAT32", "Büyük paket 524349"),
    "calistir_bm_x86_tcp_kayip": ("TCP KAYIP OK 4194304x2",),
    "calistir_x86_usb_cikar_tak": ("USB_CIK 3 USB", "USB_CIK 6 hub", "USB_CIK açık fd"),
}


def eksikler(hedef, metin):
    if hedef not in ISARETLER:
        return []
    if hedef == "calistir_arm_zaman_orani":
        adetler = (3 if "kvm GICv3 EL1" in metin else 2, 1)
    elif hedef == "calistir_arm_smp_paralel":
        adetler = (16,)
    else:
        adetler = (2,) * len(ISARETLER[hedef])
    eksik = [ad for ad, n in zip(ISARETLER[hedef], adetler) if metin.count(ad) != n]
    if hedef == "calistir_arm_zaman_orani":
        if len(re.findall(r"^CNTV frekans=\d+ aralık=\d+ seri/QMP=", metin, re.M)) != adetler[0]:
            eksik.append("CNTV seri ve QMP karşılaştırması")
    if hedef == "calistir_arm_smp_paralel" and "ARM ASAL kvm" in metin:
        # Normal kipte çekişme tekrarı altı ek hız örneği alabilir.
        if metin.count("ARM ASAL kvm vCPU=") not in (20, 26):
            eksik.append("KVM matrisi")
    if hedef == "calistir_bm_x86_tcp_kayip":
        sayilar = re.findall(r"konuk_tekrar=(\d+) pcap_tekrar=(\d+)", metin)
        if len(sayilar) != 2 or any(a != b for a, b in sayilar):
            eksik.append("TCP sayaç eşitliği")
    return eksik


def ozet(hedef, turlar):
    basarili = []
    tutarsiz = dusuk = 0
    for t in turlar:
        metin = Path(t["log"]).read_text(encoding="utf-8", errors="replace")
        dusuk += "YUK_ILERLEME esik-disi" in metin
        if t["rc"] or ATLAMA.search(metin):
            continue
        if eksikler(hedef, metin):
            tutarsiz += 1
        else:
            basarili.append(t["sn"])
    return len(basarili), tutarsiz, dusuk, median(basarili) if basarili else None


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("rapor", nargs="+", type=Path, help="Bir veya daha çok sonuc.json")
    v = a.parse_args()
    gruplar = {}
    yollar = set()
    for yol in v.rapor:
        r = json.loads(yol.read_text(encoding="utf-8"))
        if len(r["turlar"]) != r["istenen"]:
            a.error(f"Eksik tur: {yol}")
        for t in r["turlar"]:
            log = Path(t["log"]).resolve()
            if log in yollar:
                a.error(f"Yinelenen tur: {log}")
            yollar.add(log)
            gruplar.setdefault((r["hedef"], r["profil"]), []).append(t)
    print("hedef\tprofil\tgeçen\ttur\trc0_tutarsız\thız_düşük\tmedyan_sn")
    hata = False
    for (hedef, profil), turlar in sorted(gruplar.items()):
        n, eksik, dusuk, sn = ozet(hedef, turlar)
        print(hedef, profil, n, len(turlar), eksik, dusuk,
              "-" if sn is None else f"{sn:.3f}", sep="\t")
        hata |= n != len(turlar)
    return int(hata)


if __name__ == "__main__":
    raise SystemExit(main())
