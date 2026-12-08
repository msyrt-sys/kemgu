#!/usr/bin/env python3
"""Dalga 23'ün QEMU yük taramasını ham günlük ve sonuç tablosuyla çalıştır."""

import argparse
import concurrent.futures
from contextlib import contextmanager
import csv
import os
from pathlib import Path
import signal
import subprocess
import sys
from threading import Event
import time

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from make_tarifleri import onkosul_agaci, tarifleri_oku


ACILIS = "calistir_bm_x86_acilis_suresi"
GRUPLAR = (
    (
        "calistir_bm_x86_ag_l3", "calistir_bm_x86_tcp_verim_self_olcekli",
        "calistir_bm_x86_tcp_kayip", "calistir_bm_x86_ag_parca",
        "calistir_bm_x86_tcp_temel", "calistir_bm_x86_nic_matris",
    ),
    (
        "calistir_x86_usb_cikar_tak", "calistir_x86_usb_matris",
        "calistir_bm_x86_usb_hub", "calistir_x86_usb_cok_uc",
        "calistir_bm_x86_usb", "calistir_bm_x86_usb_ag",
    ),
    (
        "calistir_bm_x86_smp_saglamlik", "calistir_bm_x86_smp_tik",
        "calistir_bm_x86_smp_surec_boru", "calistir_bm_x86_smp_tlb",
        "calistir_bm_x86_smp_ap",
    ),
    (
        "calistir_bm_x86_program15", "calistir_x86_rtc_fat",
        "calistir_bm_x86_ntp", "calistir_arm_zaman_orani",
        "calistir_bm_x86_guc", "calistir_arm_smp_saglamlik",
    ),
)
TUR = range(1, 4)
ISCI = 18
ACILIS_SINIR = 1450
SURE_DOLUNCA = 15
TOPLAM_SINIR = 4 * 60 * 60
SESSIZLIK_OLAYI = "sessizlik bekleniyor"
BASLIK = "kapı\ttur\tderleyici\trc\tsn\tatlama_satırı\tişçi\tsakin_tekrar"


@contextmanager
def yuk():
    isciler = []
    try:
        for _ in range(ISCI):
            isciler.append(subprocess.Popen([sys.executable, "-c", "while True: pass"]))
        yield isciler
    finally:
        for isci in isciler:
            if isci.poll() is None:
                isci.terminate()
        for isci in isciler:
            isci.wait()


def olc(cikti, kapi, tur, sinir, isciler, dur, derleyici=""):
    bas = time.monotonic()
    isci_sayisi = sum(isci.poll() is None for isci in isciler)
    if isci_sayisi != ISCI:
        raise RuntimeError(f"{kapi}: {ISCI} yerine {isci_sayisi} işçi çalışıyor")
    son_ek = f".{derleyici}" if derleyici else ""
    gunluk = cikti / f"{kapi}.{tur}{son_ek}.log"
    ortam = dict(os.environ)
    if derleyici:
        ortam["SUREC_DERLEYICILER"] = f"build/{derleyici}"
    eszaman = "none" if derleyici else "target"
    komut = ["timeout", "-k", f"{SURE_DOLUNCA}s", f"{sinir}s", "make", "-j2",
             f"--output-sync={eszaman}", kapi]
    sakin_tekrar = False
    with gunluk.open("wb") as yaz, gunluk.open("rb") as oku:
        with subprocess.Popen(komut, env=ortam, stdout=yaz, stderr=subprocess.STDOUT,
                              start_new_session=True) as kosum:
            try:
                # İlk açılış örneği yük altında ölçülür. Kâhin sakin ortam
                # istediğinde işçiler durur ve aynı eşikle ikinci örnek alınır.
                kismi = ""
                while kosum.poll() is None and not dur.is_set():
                    if derleyici and not sakin_tekrar:
                        kismi += oku.read().decode("utf-8", errors="replace")
                        if SESSIZLIK_OLAYI in kismi:
                            for isci in isciler:
                                isci.terminate()
                            sakin_tekrar = True
                        kismi = kismi[-len(SESSIZLIK_OLAYI):]
                    dur.wait(0.2)
                kod = 130 if dur.is_set() else kosum.returncode
            finally:
                if kosum.poll() is None:
                    os.killpg(kosum.pid, signal.SIGTERM)
    metin = gunluk.read_text(encoding="utf-8", errors="replace")
    atlama = sum("ATLANDI" in satir for satir in metin.splitlines())
    print(f"{kapi}\t{tur}\t{derleyici}\t{kod}\t{time.monotonic() - bas:.2f}\t"
          f"{atlama}\t{isci_sayisi}\t{int(sakin_tekrar)}", flush=True)
    return kod


def grup_olc(cikti, grup, butceler, isciler, dur):
    return [olc(cikti, kapi, tur, butceler[kapi], isciler, dur)
            for kapi in grup for tur in TUR if not dur.is_set()]


def kes(_sinyal, _cerceve):
    """SIGTERM de Ctrl+C ile aynı geçici süreç temizliğini izler."""
    raise KeyboardInterrupt


def butce_oku(kapilar):
    with (KOK / "test/kapi_butce.tsv").open(encoding="utf-8") as dosya:
        tarif_butceleri = {r["kapi"]: int(r["butce_sn"])
                          for r in csv.DictReader(dosya, delimiter="\t")}
    tarifler = tarifleri_oku(KOK)
    butceler = {}
    for kapi in kapilar:
        agac = onkosul_agaci(tarifler, kapi)
        if not agac:
            raise ValueError(f"Make hedefi bulunamadı: {kapi}")
        # Ölçüm tablosu ayrı Make tariflerini, dış sınır bütün çağrıyı ölçer.
        toplam = sum(tarif_butceleri[ad] for ad in agac if ad.startswith("calistir_"))
        butceler[kapi] = max(120, (6 * toplam + 4) // 5)
    return butceler


def main(kapi_gruplari=GRUPLAR):
    ayrac = argparse.ArgumentParser(description=__doc__)
    ayrac.add_argument("cikti", type=Path, help="Günlükler için yeni dizin")
    ayrac.add_argument("--kapi", choices=(ACILIS, *(k for grup in kapi_gruplari for k in grup)))
    ayrac.add_argument("--plan", action="store_true", help="Bütçeyi yaz ve QEMU başlatma")
    args = ayrac.parse_args()
    gruplar = [tuple(k for k in grup if args.kapi in (None, k)) for grup in kapi_gruplari]
    gruplar = [g for g in gruplar if g]
    butceler = butce_oku(k for grup in gruplar for k in grup)
    acilis = args.kapi in (None, ACILIS)
    grup_sureleri = [len(TUR) * sum(butceler[k] + SURE_DOLUNCA for k in grup) for grup in gruplar]
    acilis_suresi = len(TUR) * 2 * (ACILIS_SINIR + SURE_DOLUNCA) if acilis else 0
    ust_sinir = max(grup_sureleri, default=0) + acilis_suresi
    if ust_sinir > TOPLAM_SINIR:
        ayrac.error(f"tarama bütçesi {ust_sinir} sn > {TOPLAM_SINIR} sn")
    print(f"# grup bütçeleri {grup_sureleri}, açılış {acilis_suresi} sn", flush=True)
    if args.plan:
        return 0
    args.cikti.mkdir(parents=True)
    signal.signal(signal.SIGTERM, kes)
    print(BASLIK, flush=True)
    kodlar = []
    dur = Event()
    if gruplar:
        with yuk() as isciler, concurrent.futures.ThreadPoolExecutor(len(gruplar)) as havuz:
            turlar = [havuz.submit(grup_olc, args.cikti, grup, butceler, isciler, dur)
                      for grup in gruplar]
            try:
                for sonuc in concurrent.futures.as_completed(turlar):
                    kodlar.extend(sonuc.result())
            finally:
                dur.set()
    if acilis:
        dur.clear()
        for tur in TUR:
            for derleyici in ("kemgu", "codegen"):
                with yuk() as isciler:
                    kodlar.append(olc(args.cikti, ACILIS, tur, ACILIS_SINIR, isciler, dur, derleyici))
    return int(any(kodlar))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
