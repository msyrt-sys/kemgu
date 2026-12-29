"""PCI sürücü seçimini ve başarısız bağlamayı üç QEMU yerleşimiyle doğrula."""

import gorunum139
import argparse
from pathlib import Path
import re

from dalga12_kahin import boot
from dalga36_donanim_qemu import qmp_aygitlari
from dalga41_kur_qemu import acilis_konsolu, komut
from dalga43_masaustu import baslat, piksel_kontrol
from surec_imaj import imajlar


def deney(w, elf, kip):
    usb, nvme, sata = imajlar(w, {}, ek_dizinler={"": {"masaustu.elf": elf.read_bytes()}})
    ag = ["-nic", "none"]
    ses = []
    if kip != "yok":
        ses = ["-audiodev", "none,id=ses", "-device", "ich9-intel-hda,id=sesden"]
    if kip == "tum":
        ses += ["-device", "hda-duplex,bus=sesden.0,audiodev=ses"]
        ag = ["-netdev", "user,id=ag1,restrict=on", "-device", "e1000e,id=intel,netdev=ag1",
              "-netdev", "user,id=ag2,restrict=on", "-device", "igb,id=igb,netdev=ag2",
              "-netdev", "user,id=ag3,restrict=on", "-device", "rtl8139,id=realtek,netdev=ag3"]
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=ag, qemu_ek=ses,
              gop_coz=(1280, 800)) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        rapor = komut(c, "donanim rapor")
        aygitlar = {a["qdev_id"]: a for a in qmp_aygitlari(
            [a for b in q.call("query-pci") for a in b["devices"]]) if a["qdev_id"]}
        baglar = {int(n): durum.decode() for n, durum in re.findall(rb"^PCI_BAG (\d+) (.+)$", rapor, re.M)}

        def bag(ad):
            a = aygitlar[ad]
            return baglar[a["bus"] * 256 + a["slot"] * 8 + a["function"]]

        if kip == "yok":
            assert "sesden" not in aygitlar and b"HDA aygit bulunamadi" in rapor
            assert b"Ethernet e1000e" not in rapor
        elif kip == "tek":
            assert bag("sesden") == "başlatılamadı HDA codec cikis yolu yok"
        else:
            assert bag("sesden") == bag("intel") == bag("x") == "bağlı"
            assert bag("igb") == "başka ağ kartı seçildi"
            assert bag("realtek") == "başka ağ kartı seçildi"
            assert b"HDA_CIKIS 3 2" in rapor
            assert b"NVMe nvme" in rapor and b"AHCI ahci" in rapor
        baslat(c)
        renk = gorunum139.BASARI if kip == "tum" else gorunum139.ALT
        piksel_kontrol(c, [(1190 + i * 2, 791, renk) for i in range(5)])
    print(f"DALGA44 PCI {kip}: QMP PCI kimliği, bağlama nedeni ve masaüstü")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("kip", choices=("yok", "tek", "tum"))
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.kip)
