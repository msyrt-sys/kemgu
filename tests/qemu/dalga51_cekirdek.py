"""Görev yöneticisindeki per-core yüzdeleri PSF piksellerinden oku."""

import gorunum139
import argparse
from itertools import product
import re
import socket
from pathlib import Path

from PIL import Image

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import seri_komut, tus_vur, uygulama_hucre
from psf_kahin import font_yukle, glif_ciz, screendump
from smp_kahin import sayac
from surec_imaj import imajlar


def kalip(font, metin):
    gen = 8 * 9
    tampon = [gorunum139.IC] * (gen * 16)
    for i, harf in enumerate(metin):
        glif_ciz(tampon, gen, 16, font, i * 8, 0, ord(harf), gorunum139.ON, gorunum139.IC)
    return b"".join(p.to_bytes(3, "big") for p in tampon)


def cubuk_denetle(c):
    yol = c.w / "cpu-cubuk.ppm"
    ko = bytes.fromhex("223249")
    acik = bytes.fromhex("e6eef5")

    def kalip(seviyeler):
        return b"".join((acik if 10 - satir <= seviye else ko) * 2
                        for satir in range(10) for seviye in seviyeler)

    def goruntu():
        gen, yuk, rgb = screendump(c.q.f, yol, c.q.response)
        x = gen - 400
        return b"".join(rgb[3 * (y * gen + x):3 * (y * gen + x + 22)]
                        for y in range(yuk - 24 + 7, yuk - 24 + 17))

    def tum_sutunlar(ad, hedef):
        # Her 50 tikte bir sütun eklenir. Sürekli tam ekran kopyalamak
        # ölçülen yükü değiştirir. On bir sütun yenilenince kare al.
        sonraki = c.tik() + 11 * 50

        def ornek():
            nonlocal sonraki
            simdi = c.tik()
            if simdi < sonraki:
                return None
            kare = goruntu()
            # Soldaki eski değerlerin tümü çıkınca yeniden bak. Sağdaki
            # doğru sütunların da silinmesini beklemek geçişi kaçırır.
            kalan = max((i // 6 % 11 + 1 for i, (a, b) in enumerate(zip(kare, hedef, strict=True))
                         if a != b), default=0)
            sonraki = simdi + kalan * 50
            return kare

        bekle(ad, ornek, lambda p: p == hedef, sure=24, aralik=.2, surec=c.p)

    bos = kalip([0] * 11)
    bekle("İlk boşta CPU grafiği", goruntu, lambda p: p == bos, sure=16, surec=c.p)
    with socket.socket(socket.AF_UNIX) as soket:
        soket.connect(str(c.w / "dalga12-uart.sock"))
        pidler = []
        kayit = c.sayi("smp_ap_kayitlari")
        for no in (1, 2):
            yanit = seri_komut(c, soket, f"baslat /diskler/usb0p2/bin/yuk.elf {no} &", b"pid=")
            pid, = re.findall(rb"^pid=(\d+)$", yanit, re.M)
            ap = sayac(c.q, c.w, kayit + no * 64 + 48)
            bekle(f"AP{no} yükü", lambda: sayac(c.q, c.w, ap + 24),
                  lambda aday: aday == int(pid), sure=15, surec=c.p)
            pidler.append(pid.decode())
        yarim = kalip([5] * 11)
        tum_sutunlar("Dört çekirdekte iki yük, %50 grafiği", yarim)
        with Image.open(yol) as resim:
            resim.save(c.w / "cpu-cubuk.png")
        seri_komut(c, soket, f"sonlandir {pidler.pop()}", b"\n")
        karisik = {kalip([5] * (10 - n) + [gecis] + list(son))
                   for n in range(1, 5) for gecis in range(2, 6)
                   for son in product((2, 3), repeat=n)}
        bekle("Sağ sütunda yeni düşük yük, solda önceki yüksek yük", goruntu,
              lambda p: p in karisik, sure=12, aralik=.25, surec=c.p)
        seri_komut(c, soket, f"sonlandir {pidler.pop()}", b"\n")
        tum_sutunlar("Eski yük grafikten çıktı", bos)
    print("DALGA51 CPU GRAFİK boş, %50, zaman sırası ve tekrar boş piksel piksel OK", flush=True)


def dene(cekirdek, adet, grafik=False):
    w = cekirdek / ("cpu-cubuk" if grafik else f"cpu{adet}")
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
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        if grafik:
            cubuk_denetle(c)
            return
        tus_vur(c, "f1", "alt")
        for _ in range(6):
            tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.hucre(2, satir=2), "PID   Durum  Dilim Surec", alt_cizgi=True)

        def goruntu():
            gen, _, piksel = screendump(q.f, yol, q.response)
            sonuc = []
            for no, esleme in enumerate(tablo):
                x, ust = gorunum139.hucre(2, 12+no*9)
                ham = b"".join(piksel[3 * (y * gen + x):3 * (y * gen + x + 72)]
                               for y in range(ust, ust+16))
                sonuc.append(esleme.get(ham, -1))
            return sonuc

        # Aralıksız GOP kopyası boşta ölçümünü yük altında bırakmasın.
        bos = bekle("Her çekirdeğin boşta ölçümü", goruntu,
                    lambda a: a[0] >= 0 and all(0 <= n <= 4 for n in a[1:]), sure=12, aralik=.4, surec=p)
        print(f"Görev yöneticisi {adet} CPU boşta {bos}", flush=True)
        if adet == 1:
            uygulama_hucre(c, *gorunum139.hucre(2, 21), " " * 9)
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
    p.add_argument("--grafik", action="store_true")
    args = p.parse_args()
    if not (args.yalniz_dort or args.grafik):
        dene(args.dizin.resolve(), 1)
    dene(args.dizin.resolve(), 4, grafik=args.grafik)
