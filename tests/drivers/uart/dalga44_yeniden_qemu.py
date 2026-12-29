"""Masaüstü güç menüsünden FADT veya CF9 ile yeniden başlatmayı ölç."""

import gorunum139
import argparse
from pathlib import Path

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import ACILIS, baslat, tikla
from surec_imaj import kurulu_imaj


def deney(w, elf, ornek, reset):
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes()}})
    aygit = {**ACILIS, "ag_aygitlari": ("-nic", "none")}
    with boot(w, nvme, nvme, sata, **aygit, yeniden_ac=True,
              qemu_ek=("-global", "ICH9-LPC.disable_s3=1")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        baslat(c)
        tikla(c, 1180, 788)
        tus_vur(c, "down")
        _, ekran = uygulama_hucre(c, *gorunum139.menu_satiri(1, 3, guc=True), "Yeniden başlat", on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        ornek.write_bytes(ekran.read_bytes())
        once = ser.stat().st_size
        ilk = len(q.olaylar)
        # RESET, PS/2 bırakma kesmesinden önce gelebilir. Onay, ikinci kabuk ve QMP olayıdır.
        q.call("send-key", {"keys": [{"type": "qcode", "data": "ret"}], "hold-time": 12})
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
