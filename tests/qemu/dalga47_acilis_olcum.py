"""Aynı Q35 aygıtlarında eşlenmiş başlangıç süresi ölçümü."""

import argparse
import csv
from pathlib import Path
from statistics import median
from time import monotonic_ns

from acilis_kaydi import icerik
from bekle import bekle, seri_oku
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def olc(w, usb, nvme, sata):
    bas = []
    ag = ("-nic", "none", "-audiodev", "none,id=ses", "-device", "intel-hda",
          "-device", "hda-output,audiodev=ses")
    with boot(w, usb, nvme, sata, pci_topolojisi="kok", ag_aygitlari=ag,
              baslatma=lambda: bas.append(monotonic_ns())) as (q, p, seri):
        _, son = bekle("Kabuk hazır", lambda: (seri_oku(seri), monotonic_ns()),
                       lambda x: b"KABUK_HAZIR\n" in x[0], aralik=.005, sure=45, surec=p)
        acilis_konsolu(w, q, p, seri).shutdown()
    assert len(bas) == 1
    return (son - bas[0]) / 1e6


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("temel", type=Path)
    p.add_argument("asama", type=Path)
    p.add_argument("csv", type=Path)
    p.add_argument("--cift", type=int, default=7)
    a = p.parse_args()
    if a.cift < 3:
        p.error("en az üç çift gerekli")
    ortamlar = {}
    for ad, w in (("temel", a.temel.resolve()), ("asama", a.asama.resolve())):
        usb, nvme, sata = imajlar(w, {})
        fat = w / "olcum-esp.img"
        hazirla_uefi(fat, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf", tani=True)
        ortamlar[ad] = (w, fat, usb[1], nvme, sata)
    farklar = []
    with a.csv.open("w", encoding="utf-8", newline="") as f:
        yaz = csv.writer(f)
        yaz.writerow(("çift", "temel_ms", "aşama_ms", "fark_yüzde"))
        for i in range(a.cift):
            sureler = {}
            for ad in (("temel", "asama") if i % 2 == 0 else ("asama", "temel")):
                w, fat, veri, nvme, sata = ortamlar[ad]
                esp, _ = gpt(w / "olcum.img", [(fat, 2048, ESP), (veri.disk, veri.start, DATA)])
                sureler[ad] = olc(w, esp, nvme, sata)
                log = icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
                assert (b"ACILIS_ASAMA MASAUSTU\n" in log) == (ad == "asama")
            etki = 100 * (sureler["asama"] / sureler["temel"] - 1)
            farklar.append(etki)
            yaz.writerow((i + 1, sureler["temel"], sureler["asama"], etki))
            f.flush()
            print(f"DALGA47 ACILIS {i+1} temel {sureler['temel']:.2f} ms, "
                  f"aşama {sureler['asama']:.2f} ms, fark %{etki:.2f}", flush=True)
    etki = median(farklar)
    print(f"DALGA47 ACILIS medyan etki %{etki:.3f}", flush=True)
    assert etki <= 3.0, etki


if __name__ == "__main__":
    main()
