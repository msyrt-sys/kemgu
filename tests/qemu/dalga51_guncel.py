"""İmzalı HTTP paketini QEMU'da indir, disk üzerinde yuvayı doğrula."""

import gorunum139
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import subprocess
import sys
import threading

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import RTC, boot, fsck, screendump, wait_for
from dalga41_kur_qemu import acilis_konsolu, komut
from dalga47_rapor import imaj_hazirla
from dalga51_yuva import kayit
from surec_elf import derle
from surec_imaj import kurulu_esp


class Sunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.istekler.append(self.path)
        paket = self.server.paket
        if self.path == "/yanlis":
            paket = paket[:-1] + bytes([paket[-1] ^ 1])
        self.send_response(200)
        self.send_header("Content-Length", str(len(paket)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(paket[:4096] if self.path == "/kesik" else paket)


def arayuzden_guncelle(c, ip):
    from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
    from dalga43_masaustu import ayarlar_ac, tikla
    from PIL import Image

    uygulama_hucre(c, *gorunum139.hucre(), "> ")
    ayarlar_ac(c)
    tus_vur(c, "f1")
    uygulama_hucre(c, *gorunum139.hucre(2, satir=12), "Güncelleme geçmişi")
    tikla(c, *gorunum139.hucre(2, 2, 12))
    # Güncelleme geçmişi 560×336 yalın belge, ileti son satırda.
    son = (336-32)//16-1
    uygulama_hucre(c, *gorunum139.yalin(3, satir=son), "Henüz güncelleme kaydı yok", arka=gorunum139.ALT)
    tus_vur(c, "f4", "alt")
    uygulama_hucre(c, *gorunum139.hucre(2, satir=11), "Güncelle")
    tikla(c, *gorunum139.hucre(2, 2, 11))
    uygulama_hucre(c, *gorunum139.hucre(2, satir=7), "İmzalı paket adresi")
    c.input(f"http://{ip}/iyi")
    wait_for(c.p, lambda: b"GUNCELLE ESP HAZIR 2" in c.ser.read_bytes(), seconds=65)
    uygulama_hucre(c, *gorunum139.hucre(2, satir=8), "Hazır. Yeniden başlatın")
    ppm = c.w / "guncelle.ppm"
    screendump(c.q.f, ppm, c.q.response)
    with Image.open(ppm) as resim:
        resim.save(c.w / "guncelle.png")
    tikla(c, *gorunum139.hucre(2, 2, 12))
    uygulama_hucre(c, *gorunum139.yalin(3), f"{RTC:%Y-%m-%d %H:%M} UTC  Sürüm 2  Hazır")
    screendump(c.q.f, ppm, c.q.response)
    with Image.open(ppm) as resim:
        resim.save(c.w / "guncel-gecmis.png")
    tus_vur(c, "f4", "alt")
    tikla(c, *gorunum139.kapat(2))
    ilk = len(c.output())
    c.vurus("esc")
    wait_for(c.p, lambda: c.output()[ilk:].endswith(b"KABUK_HAZIR\n"), seconds=15)
    print("DALGA51 AYARLAR GOP, adres alanı ve yeniden başlatma mesajı OK", flush=True)


def guncel_gecmis(fat):
    satirlar = icerik(fat, "efi/kemgu/guncel.txt").decode().splitlines()
    for satir in satirlar:
        assert re.fullmatch(rf"{RTC:%Y-%m-%d %H}:[0-5]\d UTC  Sürüm \d+  (Hazır|İyi|Geri dönüş)", satir), satir
    return [satir.split("  ", 1)[1] for satir in satirlar]


def dene(kok, derleyici, grafik=False):
    e = kok / "k.elf"
    elfb = e.read_bytes()
    aday = kok / "aday.elf"
    aday.write_bytes(elfb + b"KEMGU DALGA51 v2")
    ozel, acik = kok / "paket.key", kok / "paket.pub"
    subprocess.run([sys.executable, "-B", "tools/codex/dalga41_paket.py", "anahtar", ozel, acik], check=True)
    indir, ornek = kok / "indir.elf", kok / "merhaba.elf"
    derle(derleyici, Path("test/kullanici/indir.kem"), indir)
    derle(derleyici, Path("test/kullanici/merhaba.kem"), ornek)
    masa = None
    if grafik:
        masaustu = kok / "masaustu.elf"
        derle(derleyici, Path("test/kullanici/masaustu.kem"), masaustu)
        masa = masaustu.read_bytes()
    paket = kok / "paket.kgu"
    subprocess.run([sys.executable, "-B", "tools/guncelleme/paketle.py", "--anahtar", ozel,
                    "--mimari", "x86_64", "--surum", "2", "--cekirdek", aday,
                    "--uygulama", ornek, paket], check=True)
    ayar = b"cekirdek_yuvasi=otomatik\n"
    if grafik:
        ayar += b"ag_ipv4=10.0.2.15/24 10.0.2.2 0.0.0.0\n"
    ayarlar = dict(masaustu=masa, yayinci_anahtari=acik.read_bytes(), guncel_indir=indir.read_bytes(),
        tani_ayar=ayar,
        esp_yuvalar=((elfb, kayit(1, len(elfb), 0, 2)),
                     (elfb.ljust(((len(elfb)+8191)//512)*512, b"\0"), kayit(1, len(elfb), 0, 3))))
    w, esp, nvme, sata = imaj_hazirla(kok, "ag", **ayarlar)
    # Güncelleme ölçümü yazılabilir, çift yuvalı bir ESP gerektirir.
    kurulu_esp(esp)
    with ThreadingHTTPServer(("127.0.0.1", 0), Sunucu) as web:
        web.paket = paket.read_bytes()
        web.istekler = []
        isci = threading.Thread(target=web.serve_forever)
        isci.start()
        try:
            ip = "10.0.2.100"
            ag = ("-netdev", f"user,id=n0,restrict=on,guestfwd=tcp:{ip}:80-cmd:nc -N 127.0.0.1 {web.server_port}",
                  "-device", "e1000,netdev=n0")
            with boot(w, esp, nvme, sata, acilis="usb", klavye="ps2", ag_aygitlari=ag,
                      gop_coz=(1280, 800) if grafik else None) as (q, p, seri):
                c = acilis_konsolu(w, q, p, seri)
                assert b"KEMGU EFI ESP A IMI" in seri.read_bytes()
                if grafik:
                    from dalga53_ilk_acilis import sihirbazi_gec

                    sihirbazi_gec(c)
                    arayuzden_guncelle(c, ip)
                else:
                    assert b"AG AYAR OK" in komut(c, "ag ayarla 10.0.2.15/24 10.0.2.2")
                    once = sha256(esp.read()).digest()
                    for yol, hata in (("kesik", b"indirme basarisiz"), ("yanlis", b"SHA-256 ozeti gecersiz")):
                        sonuc = komut(c, f"guncelle http://{ip}/{yol}")
                        assert hata in sonuc, sonuc
                        assert sha256(esp.read()).digest() == once, "Başarısız paket ESP'yi değiştirdi"
                    sonuc = komut(c, f"guncelle http://{ip}/iyi")
                    assert b"GUNCELLE ESP HAZIR 2" in sonuc, sonuc
                c.expected = c.output()
                c.shutdown()
            beklenen = ["/iyi"]
            if not grafik:
                dw, dolu, dn, ds = imaj_hazirla(kok, "dolu", esp_doldur=True, **ayarlar)
                kurulu_esp(dolu)
                with boot(dw, dolu, dn, ds, acilis="usb", klavye="ps2", ag_aygitlari=ag) as (q, p, seri):
                    c = acilis_konsolu(dw, q, p, seri)
                    assert b"AG AYAR OK" in komut(c, "ag ayarla 10.0.2.15/24 10.0.2.2")
                    once = sha256(dolu.read()).digest()
                    sonuc = komut(c, f"guncelle http://{ip}/dolu")
                    assert b"disk dolu" in sonuc, sonuc
                    assert sha256(dolu.read()).digest() == once
                    c.expected = c.output()
                    c.shutdown()
                beklenen = ["/kesik", "/yanlis", "/iyi", "/dolu"]
            assert web.istekler == beklenen, web.istekler
        finally:
            web.shutdown()
            isci.join()

    fat = Fat(esp.read())
    assert guncel_gecmis(fat) == ["Sürüm 2  Hazır"]
    assert icerik(fat, "efi/kemgu/yuva-a.dat") == kayit(1, len(elfb), 0, 2)
    assert icerik(fat, "efi/kemgu/kern-a.elf") == elfb
    yeni = aday.read_bytes()
    depolanan = icerik(fat, "efi/kemgu/kern-b.elf")
    assert depolanan == yeni.ljust(len(depolanan), b"\0")
    assert icerik(fat, "efi/kemgu/b/merhaba.elf") == ornek.read_bytes()
    assert icerik(fat, "efi/kemgu/yuva-b.dat") == kayit(2, aday.stat().st_size, 2, 1)
    if grafik:
        print("DALGA51 GRAFIK etkin A ve deneme B disk kaydı OK", flush=True)
        return
    with boot(w, esp, nvme, sata, acilis="usb", klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        assert b"KEMGU EFI ESP B DENEME" in seri.read_bytes()
        assert b"GUNCELLE ESP SAGLIKLI 2" in seri.read_bytes()
        sonuc = komut(c, "merhaba guncel-yuva")
        assert b"\nguncel-yuva\n" in sonuc and b"cikis=2" in sonuc, sonuc
        c.expected = c.output()
        c.shutdown()
    fat = Fat(esp.read())
    assert guncel_gecmis(fat) == ["Sürüm 2  Hazır", "Sürüm 2  İyi"]
    assert icerik(fat, "efi/kemgu/yuva-b.dat") == kayit(2, aday.stat().st_size, 0, 2)
    fsck(w, esp, "guncel")
    print("DALGA51 HTTP kesik, hatalı özet, A korundu, B ve kullanıcı ELF'i çalıştı", flush=True)


if __name__ == "__main__":
    dene(Path(sys.argv[1]).resolve(), Path(sys.argv[2]), grafik="--grafik" in sys.argv[3:])
