"""Boştayken ve üç AP yükteyken masaüstü sürükleme karelerini ölç."""

import gorunum139
import argparse
import json
from pathlib import Path
import re
import socket
from statistics import median
from time import monotonic

from bekle import bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import fare_olayi, git
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import dugme_bekle, seri_komut, uygulama_hucre
from dalga43_profil import kare_profili
from smp_kahin import sayac
from surec_imaj import imajlar


def kareler(c, elf, kip):
    profil = kare_profili(elf, True)
    cevrim_ms = c.sayi("kap_tsc_ms")
    assert cevrim_ms > 0
    x, y = gorunum139.hucre()
    bx, by = gorunum139.baslik()
    git(c, bx+24, by+3)
    dugme_bekle(c, True)
    # Hareketsiz basışın çizimsiz kaydını sürükleme süresine katma.
    profil(c, 0, basma=True)
    konuk, gorunen = [], []
    ofset = 0
    for i in range(6):
        fark = 12 if i % 2 == 0 else -12
        ofset += fark
        bas = monotonic()
        fare_olayi(c, "rel", axis="x", value=fark)
        _, yol = uygulama_hucre(c, x + ofset, y, "> ")
        gorunen.append(round((monotonic() - bas) * 1000, 3))
        sureler = profil(c, i + 1)
        konuk.append(round(sum(sureler) / cevrim_ms, 3))
    dugme_bekle(c, False)
    if kip == "yuk":
        (c.w / "kare-yuk.ppm").write_bytes(yol.read_bytes())
    return dict(kip=kip, konuk=konuk, gorunen=gorunen, konuk_medyan=median(konuk),
                konuk_en_uzun=max(konuk), gorunen_medyan=median(gorunen))


def dene(w, yalniz_bos):
    elf = w / "masaustu.elf"
    usb, nvme, sata = imajlar(w, {"yuk.elf": (w / "yuk.elf").read_bytes()}, masaustu=elf.read_bytes())
    with boot(w, usb[0], nvme, sata, klavye="ps2", smp=4, gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none"), seri_baglanti=True) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        print(json.dumps(kareler(c, elf, "bos")), flush=True)
        if yalniz_bos:
            return
        with socket.socket(socket.AF_UNIX) as soket:
            soket.connect(str(w / "dalga12-uart.sock"))
            kayit = c.sayi("smp_ap_kayitlari")
            isler = []
            for no in (1, 2, 3):
                sonuc = seri_komut(c, soket, f"baslat /diskler/usb0p2/bin/yuk.elf {no} &", b"pid=")
                pid, = re.findall(rb"^pid=(\d+)$", sonuc, re.M)
                isler.append((sayac(q, w, kayit + no * 64 + 48) + 24, int(pid)))

            def canli():
                return all(sayac(q, w, adres) == pid for adres, pid in isler)

            bekle("Üç arka plan PID'si farklı AP'lerde", canli, sure=12, surec=p)
            print(json.dumps(kareler(c, elf, "yuk")), flush=True)
            bekle("Karelerden sonra üç arka plan işi", canli, sure=12, surec=p)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("--yalniz-bos", action="store_true")
    args = p.parse_args()
    dene(args.dizin.resolve(), args.yalniz_bos)
