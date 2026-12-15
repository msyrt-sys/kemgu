"""M900 Q35 masaüstünde uzun yük ve bağımsız QMP bellek ölçümü."""

import argparse
import re
import csv
from io import BytesIO
from math import sin, tau
import struct
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import linear_regression
from threading import Thread
from time import monotonic, sleep

from bekle import bekle
from dalga12_fat import Fat
from dalga12_kahin import boot, screendump
from dalga41_kur_qemu import acilis_konsolu, komut
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
from dalga42_saglam_kahin import semboller
from dalga43_masaustu import ayarlar_ac, tikla
from dalga43_profil import surec_sayfalari
from dalga43_yuk import kopyalama_yuku, ornekle, pencere_yuku
from dalga36_terminal_kahin import satiri_bul
from surec_elf import derle
from surec_imaj import imajlar


VERI = b"M900 yerel indirme\n" * 1024
KONSOL = (64, 64)
ALANLAR = ("saniye", "cekirdek_heap", "bos_cerceve", "masa_ayrilan", "masa_canli",
           "masa_bolge", "cekirdek_bolge", "cekirdek_canli", "kabuk_blok", "kabuk_bayt", "surec")


def siyah(c):
    gen, yuk, piksel = screendump(c.q.f, c.w / "son-kare.ppm", c.q.response)
    return len(piksel) == gen * yuk * 3 and piksel == bytes(len(piksel))


def wav_ornek():
    akim = BytesIO()
    with wave.open(akim, "wb") as wav:
        wav.setparams((2, 2, 48000, 0, "NONE", "PCM"))
        wav.writeframes(b"".join(struct.pack("<hh", *([round(5000 * sin(tau * 500 * n / 48000))] * 2))
                                  for n in range(4 * 48000)))
    return akim.getvalue()


def muzik(c):
    tus_vur(c, "m", "ctrl", "alt")
    uygulama_hucre(c, 88, 76, "Müzik", arka=0x326fb2)
    tus_vur(c, "l", "ctrl")
    c.input("/diskler/nvme0p1/album")
    uygulama_hucre(c, 88, 132, "yuk.wav", arka=0x326fb2)
    tus_vur(c, "ret")
    uygulama_hucre(c, 88, 116, "Oynatılıyor")
    uygulama_hucre(c, 88, 308, "Liste bitti", satirlar=4)
    tikla(c, 471, 82)
    uygulama_hucre(c, 72, 68, "Terminal 1", arka=0x326fb2)


def yurut(c, elf, sure, durak, dosya, sunucu):
    for emir in ("bagla --yazilabilir nvme0p1", "cd /diskler/nvme0p1/veri"):
        assert b"HATA" not in komut(c, emir)
    c.expected = c.output()
    c.input("baslat masaustu oturum")
    uygulama_hucre(c, 72, 92, "> ")
    ayarlar_ac(c)
    c.vurus("f6")
    c.vurus("f6")
    tikla(c, 630, 83)
    uygulama_hucre(c, 72, 92, "> ")
    adresler = semboller(elf)
    bas = monotonic()
    olcumler = []
    with dosya.open("w", newline="", encoding="utf-8") as f:
        yaz = csv.writer(f)
        yaz.writerow(ALANLAR)
        while not olcumler or monotonic() - bas < sure:
            pencere_yuku(c, len(olcumler))
            kopyalama_yuku(c, len(olcumler))
            onceki = sunucu.istekler
            c.input(f"indir http://10.0.2.100/yuk{onceki+1}.txt /ram/indir.txt")
            try:
                bekle("Her turda yeni yerel HTTP isteği", lambda: sunucu.istekler,
                      lambda n: n == onceki + 1, sure=15, surec=c.p)
            except AssertionError:
                screendump(c.q.f, c.w / "indir-hata.ppm", c.q.response)
                raise
            satiri_bul(c, f"indir tamam {len(VERI) + onceki + 1}", pencere=KONSOL)
            bekle("İndirme süreci bitti", lambda: len(list(surec_sayfalari(c))),
                  lambda n: n == 1, surec=c.p)
            c.input("calistir /diskler/nvme0p1/bin/temizle.elf")
            satiri_bul(c, "Indirme dogrulandi", pencere=KONSOL)
            muzik(c)
            bekle("Masaüstü GOP karardı", lambda: siyah(c), sure=30, aralik=.25, surec=c.p)
            c.vurus("spc")
            satiri_bul(c, "> ", pencere=KONSOL)
            ornek = (round(monotonic() - bas, 3), *ornekle(c, adresler, True))
            assert len(ornek) == len(ALANLAR)
            yaz.writerow(ornek)
            f.flush()
            olcumler.append(ornek)
            print(f"DALGA47 DAYANIK {len(olcumler)} tur, {ornek[0]} sn", flush=True)
            sleep(min(durak, max(0, sure-(monotonic()-bas))))
            if siyah(c):
                c.vurus("spc")
                satiri_bul(c, "> ", pencere=KONSOL)
        son = (round(monotonic() - bas, 3), *ornekle(c, adresler, True))
        olcumler.append(son)
        yaz.writerow(son)
    if sure >= 3600:
        # İlk iki tur önbellekleri ısıtır. Süre ve yığın ölçümü host saatindedir.
        olgun = olcumler[2:]
        assert len(olgun) >= 3
        for ad in ("masa_canli", "cekirdek_canli", "kabuk_bayt"):
            sutun = ALANLAR.index(ad)
            egim = 3600 * linear_regression([o[0] for o in olgun], [o[sutun] for o in olgun]).slope
            print(f"DALGA47 EĞİM {ad} {egim:.1f} B/saat", flush=True)
            assert abs(egim) <= 50_000, (ad, egim)
    assert len(olcumler) > 0
    ilk = c.ser.stat().st_size
    c.vurus("esc")
    bekle("Masaüstü geri döndü", lambda: c.ser.read_bytes()[ilk:],
          lambda b: b.endswith(b"KABUK_HAZIR\n"), surec=c.p)
    c.expected = c.output()
    c.shutdown()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("derleyici")
    p.add_argument("--sure", type=int, default=21600)
    p.add_argument("--durak", type=int, default=60)
    a = p.parse_args()
    if a.sure < 1 or a.durak < 0:
        p.error("geçersiz süre")
    w = a.dizin.resolve()
    programlar = {}
    masa = w / "masaustu.elf"
    for hedef, kaynak in ((masa, Path("test/kullanici/masaustu.kem")),
                          (w / "indir.elf", Path("test/kullanici/indir.kem")),
                          (w / "temizle.elf", Path("tests/drivers/ag/dalga47_indirme.kem"))):
        derle(a.derleyici, kaynak, hedef)
        programlar[hedef.name] = hedef.read_bytes()
    usb, nvme, sata = imajlar(w, programlar, dosyalar={"alpha.txt": b"M900 dosya\n"},
                             ek_dizinler={"album": {"yuk.wav": wav_ornek()}})
    kayit = w / "yuk-ses.wav"
    kayit.unlink(missing_ok=True)

    class YukIstek(BaseHTTPRequestHandler):
        def do_GET(self):
            if not re.fullmatch(r"/yuk[1-9][0-9]*\.txt", self.path):
                self.send_error(404)
                return
            assert self.path == f"/yuk{self.server.istekler + 1}.txt"
            self.server.istekler += 1
            veri = VERI + b"!" * self.server.istekler
            self.send_response(200)
            self.send_header("Content-Length", str(len(veri)))
            self.end_headers()
            self.wfile.write(veri)

    with ThreadingHTTPServer(("127.0.0.1", 0), YukIstek) as sunucu:
        sunucu.istekler = 0
        t = Thread(target=sunucu.serve_forever)
        t.start()
        try:
            yon = f"guestfwd=tcp:10.0.2.100:80-cmd:nc -N 127.0.0.1 {sunucu.server_port}"
            ek = ("-netdev", f"user,id=lan,restrict=on,{yon}", "-device", "e1000e,netdev=lan",
                  "-audiodev", f"wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16",
                  "-device", "intel-hda", "-device", "hda-output,audiodev=ses")
            with boot(w, usb[0], nvme, sata, klavye="ps2", fare="ps2", gop_coz=(1280, 800),
                      pci_topolojisi="kok", ag_aygitlari=ek) as (q, p, seri):
                c = acilis_konsolu(w, q, p, seri)
                yurut(c, masa, a.sure, a.durak, w / "dayanik.csv", sunucu)
        finally:
            sunucu.shutdown()
            t.join()
    assert Fat(nvme.read()).get("/VERI/alpha.txt") == b"M900 dosya\n"
    with wave.open(str(kayit), "rb") as ses:
        while veri := ses.readframes(48000):
            if any(veri):
                break
        else:
            raise AssertionError("QEMU PCM kaydında ses yok")


if __name__ == "__main__":
    main()
