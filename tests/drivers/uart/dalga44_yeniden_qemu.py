"""Masaüstü güç menüsünden FADT veya CF9 ile yeniden başlatmayı ölç."""

import argparse
from pathlib import Path

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import ACILIS, baslat, tikla
from surec_imaj import usb_hazirla


def deney(w, elf, ornek, reset):
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    with boot(w, usb, nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"KUR TAMAM\n" in komut(c, "kur nvme0 --evet")
    *_, veri = bolumler(nvme.disk)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes()}})
    aygit = {**ACILIS, "ag_aygitlari": ("-nic", "none")}
    with boot(w, nvme, nvme, sata, **aygit, yeniden_ac=True,
              qemu_ek=("-global", "ICH9-LPC.disable_s3=1")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        baslat(c)
        tikla(c, 1180, 788)
        tus_vur(c, "down")
        _, ekran = uygulama_hucre(c, 1120, 752, " Yeniden başlat   ", arka=0x326fb2)
        ornek.write_bytes(ekran.read_bytes())
        once = ser.stat().st_size
        ilk = len(q.olaylar)
        tus_vur(c, "ret")
        dizi = bekle("İkinci KEMGU kabuğu",
                     lambda: ser.read_bytes()[once:],
                     lambda s: s.count(b"KEMGU-OS UEFI\n") == 1 and s.endswith(b"KABUK_HAZIR\n"),
                     sure=55, surec=p)
        assert f"GUC YENIDENBASLAT {reset}\n".encode() in dizi, dizi[:700]
        q.call("query-status")
        olay = [o["data"]["reason"] for o in q.olaylar[ilk:]
                if o["event"] in ("RESET", "SHUTDOWN") and o["data"].get("guest")]
        assert olay == ["guest-reset"], olay
    print(f"DALGA44 GÜÇ MENÜSÜ {reset}: QMP RESET ve ikinci KEMGU kabuğu")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("ornek", type=Path)
    ap.add_argument("--reset", choices=("FADT", "CF9"), default="FADT")
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.ornek.resolve(), a.reset)
