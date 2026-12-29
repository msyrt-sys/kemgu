"""Dosyalar ile Düzenle'de ortak son kullanılan dosya listesini sınar."""

import gorunum139
import argparse
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga52_arama import BASLIK, MASAUSTU
from surec_elf import derle
from surec_imaj import imajlar

BELGELER = {"a-notu.txt": b"A belgesi\n", "b-notu.txt": b"B belgesi\n"}


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa = w / "masaustu.elf"
    derle(derleyici, kaynak, masa)
    usb, nvme, sata = imajlar(w, {}, masaustu=masa.read_bytes(), ek_dizinler={"notlar": BELGELER})
    with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")

        ax, ay = gorunum139.yalin(2)

        def ac(sorgu, sonuc):
            tus_vur(c, "meta_l")
            uygulama_hucre(c, ax, ay, BASLIK, arka=gorunum139.PANEL)
            c.input(sorgu)
            uygulama_hucre(c, ax, ay+48, sonuc, arka=gorunum139.PANEL)
            tus_vur(c, "ret")

        def son():
            tus_vur(c, "o", "ctrl", "shift")
            uygulama_hucre(c, 32, 32, "Son kullanılan dosyalar", arka=gorunum139.PASIF)

        ac("dosyalar", "Dosyalar")
        uygulama_hucre(c, *gorunum139.baslik(3), "Dosyalar", arka=gorunum139.ODAK)
        son()
        uygulama_hucre(c, 32, 48, "Henüz dosya açılmadı", arka=gorunum139.PASIF)
        tus_vur(c, "esc")
        tus_vur(c, "f4", "alt")

        for harf in ("a", "b"):
            ac(f"{harf}-notu", f"/ev/NOTLAR/{harf}-notu.txt")
            uygulama_hucre(c, *gorunum139.belge(3, 1), " belgesi")
            if harf == "b":
                son()
                uygulama_hucre(c, 32, 48, "/ev/NOTLAR/b-notu.txt", arka=gorunum139.PNC_ODAK)
                uygulama_hucre(c, 32, 64, "/ev/NOTLAR/a-notu.txt", arka=gorunum139.PASIF)
                tus_vur(c, "esc")
            tus_vur(c, "f4", "alt")

        ac("dosyalar", "Dosyalar")
        son()
        uygulama_hucre(c, 32, 48, "/ev/NOTLAR/b-notu.txt", arka=gorunum139.PNC_ODAK)
        tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.belge(4, 1), " belgesi")
        son()
        uygulama_hucre(c, 32, 48, "/ev/NOTLAR/a-notu.txt", arka=gorunum139.PNC_ODAK)
        _, ppm = uygulama_hucre(c, 32, 64, "/ev/NOTLAR/b-notu.txt", arka=gorunum139.PASIF)
        if ornek:
            from PIL import Image

            with Image.open(ppm) as goruntu:
                goruntu.save(ornek)
        uygulama_hucre(c, 32, 80, "     ", arka=gorunum139.PASIF)
        q.call("quit")
        assert p.wait(timeout=5) == 0
    print(f"DALGA52 SON DOSYALAR OK {derleyici}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--kaynak", type=Path, default=MASAUSTU)
    p.add_argument("--ornek", type=Path)
    args = p.parse_args()
    with calisma_dizini(prefix="d52-son-") as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ornek)
