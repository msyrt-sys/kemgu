"""Super aramasında uygulama, ayar ve belge sonuçlarının piksel kâhini."""

import gorunum139
import argparse
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import imajlar

BASLIK = "Uygulama, ayar ve dosya ara"
BELGE = "Klavye notu"
MASAUSTU = Path("test/kullanici/masaustu.kem")


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa = w / "masaustu.elf"
    derle(derleyici, kaynak, masa)
    usb, nvme, sata = imajlar(w, {}, masaustu=masa.read_bytes(),
                              ek_dizinler={"notlar": {"klavye-notu.txt": (BELGE + "\n").encode()}})
    with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        uygulama_hucre(c, 72, 92, "> ")
        tus_vur(c, "v", "meta_l")
        uygulama_hucre(c, 32, 32, "Pano geçmişi", arka=gorunum139.PASIF)
        tus_vur(c, "esc")

        def ara(sorgu):
            tus_vur(c, "meta_l")
            uygulama_hucre(c, 88, 100, BASLIK, arka=gorunum139.PANEL)
            c.input(sorgu)

        ara("hicbirsonuc52")
        uygulama_hucre(c, 88, 132, "0 sonuç  hicbirsonuc52")
        ara("hesap")
        uygulama_hucre(c, 88, 148, "Hesap makinesi", arka=gorunum139.PANEL)
        tus_vur(c, "ret")
        uygulama_hucre(c, 104, 84, "Hesap makinesi", arka=gorunum139.PNC_ODAK)
        tus_vur(c, "f4", "alt")

        ara("klavye")
        uygulama_hucre(c, 88, 148, "Ayarlar · Klavye", arka=gorunum139.PANEL)
        _, ppm = uygulama_hucre(c, 88, 164, "/ev/NOTLAR/klavye-notu.txt")
        if ornek:
            from PIL import Image

            with Image.open(ppm) as goruntu:
                goruntu.save(ornek)
        tus_vur(c, "ret")
        uygulama_hucre(c, 104, 84, "Ayarlar", arka=gorunum139.PNC_ODAK)
        tus_vur(c, "f4", "alt")

        ara("klavye")
        tus_vur(c, "down")
        uygulama_hucre(c, 88, 164, "/ev/NOTLAR/klavye-notu.txt", arka=gorunum139.PANEL)
        tus_vur(c, "ret")
        uygulama_hucre(c, 112, 108, BELGE[1:])
        q.call("quit")
        assert p.wait(timeout=5) == 0
    print(f"DALGA52 ARAMA OK {derleyici}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--kaynak", type=Path, default=MASAUSTU)
    p.add_argument("--ornek", type=Path)
    args = p.parse_args()
    with calisma_dizini(prefix="d52-arama-") as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ornek)
