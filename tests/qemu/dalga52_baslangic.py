"""Kimliği doğrulanan hesabın başlangıç betiği ve masaüstü bildirimi."""

import gorunum139
import argparse
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, wait_for
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga50_oturum import hesap
from surec_elf import derle
from surec_imaj import imajlar

ILETI = "Hoş geldin Ada"
ISARET = b"DALGA52-ACILIS"
BETIK = f"""echo {ISARET.decode()}
kimlik
bildir {ILETI}
""".encode()


def gir(c, ad, parola, sonuc):
    uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=gorunum139.BEYAZ, arka=gorunum139.PNC_ODAK)
    bas = len(c.output())
    c.input(ad)
    uygulama_hucre(c, 64, 68, 'Parola (gizli)', on=gorunum139.BEYAZ)
    c.input(parola)
    wait_for(c.p, lambda: sonuc in c.output()[bas:])


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, kaynak)
    masa = w / "masaustu.elf"
    derle(derleyici, Path("test/kullanici/masaustu.kem"), masa)
    veri = hesap("ada", 1000, "ada52giris") + hesap("bora", 1001, "bora52giris")
    usb, nvme, sata = imajlar(w, {}, masaustu=masa.read_bytes(),
                              ek_dizinler={"sistem": {"kullanicilar": veri},
                                           "ada": {".baslangic": BETIK}, "bora": {}})
    with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none")) as (q, p, ser):
        from dalga41_kur_qemu import acilis_konsolu

        c = acilis_konsolu(w, q, p, ser)
        gir(c, "ada", "yanlis52", b"giris basarisiz")
        assert ISARET not in c.output()
        assert c.sayi("kb_bildiri_boy") == 0

        gir(c, "ada", "ada52giris", b"GIRIS ada\n")
        assert ISARET + b"\nada 1000 100\n" in c.output(), c.output()[-400:]
        _, ppm = uygulama_hucre(c, 1032, 744, ILETI, arka=gorunum139.ALT)
        if ornek:
            from PIL import Image

            with Image.open(ppm) as goruntu:
                goruntu.save(ornek)
        tus_vur(c, "l", "meta_l")
        uygulama_hucre(c, 32, 32, "Masaüstü kilitli", arka=gorunum139.PASIF)
        tus_vur(c, "f2")
        konum = len(c.output())
        gir(c, "bora", "bora52giris", b"GIRIS bora\n")
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        assert ISARET not in c.output()[konum:] and c.sayi("kb_bildiri_boy") == 0
        q.call("quit")
        assert p.wait(timeout=5) == 0
    print(f"DALGA52 BASLANGIC OK {derleyici}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--kaynak", type=Path, default=CEKIRDEK)
    p.add_argument("--ornek", type=Path)
    args = p.parse_args()
    with calisma_dizini(prefix="d52-login-") as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ornek)
