"""Turun kendisini yeni bir FAT imajında KEMGU-OS ile aç."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from sayfa import BASLIK, HTML, dogrula
sys.path.insert(0, "tests/masa261")
from masa import KAYNAK, ENTER, END, bekle, ctrl, kaynak, m, oku


def dene(w):
    d = dogrula()
    yol = "/ev/is/tur.html"
    # İlk bağlantıyı izle, geri dön, son çözüme kadar ilerle.
    dizi = [
        ("ac", [f'yol135="{yol}"; ac135=masa_belge_tur(yol135);'],
         f't.tur==MENU_TARAYICI ve t.pid==0 ve kag_esit(t.web.belge.baslik,"{BASLIK}") ve '
         f'dizi_boyut(t.web.belge.harfler)=={len(d.harf)} ve '
         f'dizi_boyut(t.web.belge.baglar)=={len(d.bag)}'),
        ("sec", [15], 't.web.bag_odak==0 ve kag_esit(t.web.ileti,"#01")'),
        ("git", [ENTER], f'kag_esit(web_adres(&t.web),"{yol}#01") ve t.web.kaydir>0'),
        ("geri", [(331, 4)], f't.web.konum==0 ve kag_esit(web_adres(&t.web),"{yol}")'),
        ("son", [END], 't.web.kaydir==web_son_satir(&t) ve t.web.kaydir>0'),
        ("ara", [ctrl("f"), "hata", ENTER], 't.web.eslesme_bas>0'),
    ]
    p = w / "masaustu.kem"
    p.write_text(kaynak(oku(KAYNAK), dizi, False), encoding="utf-8", newline="")
    elf = w / "masaustu.elf"
    m.derle("build/codegen", p, elf, arm=True)
    veri = {"is": {HTML.name: HTML.read_bytes()}, "bin": {elf.name: elf.read_bytes()},
            "ayarlar": {"sistem.cfg": b"ekran=1280x800\nklavye=tr-q\nsaat_dilimi=+03:00\n"}}
    disk = m.disk_kur(w, veri, yonetici=True)
    imaj = Path("build/kem_os.img").resolve()
    with m.kabuk_ac(w / "ac", imaj, True, disk=disk, ek=(*m.EK, "-no-reboot")) as (k, q, _):
        m.yonetici_giris(k)
        try:
            b = bekle("tur", k.seri.read_bytes, lambda x: b"BITTI261\n" in x,
                      sure=20, surec=k.surec)
        finally:
            print(k.seri.read_bytes()[-600:].decode(errors="replace"))
    durum = re.findall(r"(OK|RET)261 (\w+)\n", b.decode(errors="replace"))
    if b.count(b"GIRIS HAZIR") != 1 or b.count(b"BITTI261\n") != 1 or b"PANIK" in b:
        raise ValueError("Açılış veya kapanış eksik")
    if durum != [("OK", ad) for ad, _, _ in dizi]:
        raise ValueError(durum)
    print("TUR291 ARM64 OK", len(durum))


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="t291-") as td:
        dene(Path(td).resolve())
