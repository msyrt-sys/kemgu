"""İki eş kapasiteli emüle edilmiş diskte kurulum hedefini yazılan baytlardan kanıtla."""

import argparse
from pathlib import Path

from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, ozet
from surec_imaj import usb_hazirla


def deney(w):
    usb, _ = usb_hazirla(w, {})
    bios = (w / "esp/EFI/BOOT/BOOTX64.EFI").read_bytes()
    elf = (w / "k.elf").read_bytes()
    nvme = imaj(w, "nvme.img", HEDEF_SEKTOR)
    sata = imaj(w, "sata.img", HEDEF_SEKTOR)
    nic = ("-nic", "none")
    for ad, hedef, diger in (("sata0", sata, nvme), ("nvme0", nvme, sata)):
        once = ozet(diger.disk)
        with boot(w, usb, nvme, sata, klavye="ps2", ag_aygitlari=nic) as (q, p, ser):
            c = acilis_konsolu(w,q,p,ser)
            blok = {d["device"] for d in q.call("query-block")}
            assert {"dsata", "dnvme"} <= blok, blok
            donanim = komut(c, "donanim")
            assert b"DISK ahci0\n" in donanim and b"DISK nvme0\n" in donanim
            hedef_once = ozet(hedef.disk)
            assert b"acilis diskine kurulum reddedildi" in komut(c, "kur usb0")
            assert ozet(diger.disk) == once and ozet(hedef.disk) == hedef_once
            assert b"onay gerekli" in komut(c, f"kur {ad}")
            assert ozet(diger.disk) == once and ozet(hedef.disk) == hedef_once
            sonuc = komut(c, f"kur {ad} --evet")
            assert b"KUR TAMAM\n" in sonuc, sonuc
        assert ozet(diger.disk) == once, f"{ad} kurulumunda diğer disk değişti"
        esp, sistem, _, veri = bolumler(hedef.disk)
        assert Fat(esp.read()).get("/EFI/BOOT/BOOTX64.EFI") == bios
        assert sistem.read()[:len(elf)] == elf
        Fat(veri.read()).verify_info()

    for tur, hedef, bek in (("nvme", nvme, b"NVMe"), ("sata", sata, b"AHCI")):
        with boot(w, hedef, nvme, sata, klavye="ps2", xhci=False, acilis=tur, ag_aygitlari=nic) as (q, p, ser):
            c = acilis_konsolu(w,q,p,ser)
            assert b"DISK " + bek + b"\n" in ser.read_bytes()
            assert b"44-cift\n" in komut(c, "echo 44-cift")
    print("DALGA44 iki disk: kurulum yalıtımı, ESP/FAT ve bağımsız NVMe/AHCI açılışları")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kok", type=Path)
    a = p.parse_args()
    deney(a.kok.resolve())
