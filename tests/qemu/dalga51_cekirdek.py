"""Görev yöneticisindeki per-core yüzdeleri PSF piksellerinden oku."""

import argparse
import re
import socket
from pathlib import Path

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import seri_komut, tus_vur, uygulama_hucre
from psf_kahin import font_yukle, glif_ciz, screendump
from smp_kahin import sayac
from surec_imaj import imajlar


def kalip(font, metin):
    gen = 8 * 9
    tampon = [0x17283B] * (gen * 16)
    for i, harf in enumerate(metin):
        glif_ciz(tampon, gen, 16, font, i * 8, 0, ord(harf), 0xE6EEF5, 0x17283B)
    return b"".join(p.to_bytes(3, "big") for p in tampon)


def dene(cekirdek, adet):
    w = cekirdek / f"cpu{adet}"
    w.mkdir()
    (w / "k.elf").symlink_to(cekirdek / "k.elf")
    (w / "esp").symlink_to(cekirdek / "esp", target_is_directory=True)
    usb, nvme, sata = imajlar(w, {"yuk.elf": (cekirdek / "yuk.elf").read_bytes()},
                              masaustu=(cekirdek / "masaustu.elf").read_bytes())
    font = font_yukle()
    tablo = [{kalip(font, f"C{no} {n}%"): n for n in range(101)} for no in range(adet)]
    yol = w / "gorev.ppm"
    with boot(w, usb[0], nvme, sata, klavye="ps2", smp=adet, gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none"), seri_baglanti=True) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        uygulama_hucre(c, 72, 92, "> ")
        tus_vur(c, "f1", "alt")
        for _ in range(6):
            tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, 88, 132, "PID   Durum Dilim  Surec")

        def goruntu():
            gen, _, piksel = screendump(q.f, yol, q.response)
            sonuc = []
            for no, esleme in enumerate(tablo):
                x = 88 + 12 * 8 + no * 9 * 8
                ham = b"".join(piksel[3 * (y * gen + x):3 * (y * gen + x + 72)]
                               for y in range(100, 116))
                sonuc.append(esleme.get(ham, -1))
            return sonuc

        bos = bekle("Her çekirdeğin boşta ölçümü", goruntu,
                    lambda a: a[0] >= 0 and all(0 <= n <= 4 for n in a[1:]), sure=12, surec=p)
        print(f"Görev yöneticisi {adet} CPU boşta {bos}", flush=True)
        if adet == 1:
            uygulama_hucre(c, 256, 100, " " * 9)
            return
        with socket.socket(socket.AF_UNIX) as soket:
            soket.connect(str(w / "dalga12-uart.sock"))
            yanit = seri_komut(c, soket, "baslat /diskler/usb0p2/bin/yuk.elf 2 &", b"pid=")
            pid, = re.findall(rb"^pid=(\d+)$", yanit, re.M)
            kayit = c.sayi("smp_ap_kayitlari")
            ap2 = sayac(q, w, kayit + 2 * 64 + 48)
            bekle("AP2 üzerindeki yük PID'si", lambda: sayac(q, w, ap2 + 24),
                  lambda no: no == int(pid), sure=15, surec=p)
            yuk = bekle("Yalnız AP2 yükte", goruntu,
                         lambda a: 70 <= a[2] <= 100 and all(0 <= a[i] <= 10 for i in (1, 3)),
                         sure=15, surec=p)
            (w / "yuk.ppm").write_bytes(yol.read_bytes())
            print(f"Görev yöneticisi {adet} CPU yükte {yuk}", flush=True)
            seri_komut(c, soket, f"sonlandir {pid.decode()}", b"\n")
            bekle("AP2 yeniden boşta", goruntu, lambda a: 0 <= a[2] <= 4, sure=12, surec=p)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("--yalniz-dort", action="store_true")
    args = p.parse_args()
    if not args.yalniz_dort:
        dene(args.dizin.resolve(), 1)
    dene(args.dizin.resolve(), 4)
