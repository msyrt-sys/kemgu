"""Ekran PNG'sini panodan Dosyalar'a yapıştır ve imajdan doğrula."""

import gorunum139
import argparse
from io import BytesIO
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, screendump
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga41_yedek_qemu import fat_oku
from dalga42_masaustu_kahin import bildirim_goster, tus_vur, uygulama_hucre
from dalga43_masaustu import baslat, kapat, tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga52_arama import MASAUSTU
from surec_elf import derle
from surec_imaj import kurulu_imaj

KORU = "Mevcut dosyanın içeriği".encode()
SONUC = "Ekran görüntüsü yapıştırıldı"


def kos(w, derleyici, kaynak, ornek):
    from PIL import Image

    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa = w / "masaustu.elf"
    derle(derleyici, kaynak, masa)
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri_yukle(w, veri, {
        "ayarlar": {"sistem.cfg": b"ekran=1280x800\n", "menu": b"dosyalar\nterminal\nkapat\n"},
        "hedef": {"ekran_001.png": KORU},
        "": {"masaustu.elf": masa.read_bytes()},
    })
    with boot(w, nvme, nvme, sata, acilis="nvme", xhci=False,
              klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, "f1", "alt")
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.baslik(2), "Dosyalar", arka=gorunum139.ODAK)
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), "HEDEF/", on=gorunum139.DIZIN, satirlar=7)
        tikla(c, gorunum139.dosya()[0]+16, y + 6)
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.dosya(), "ekran_001.png", satirlar=7)
        tus_vur(c, "v", "ctrl")
        gen, _, pikseller = screendump(q.f, w / "qmp-kaynak.ppm", q.response)
        tus_vur(c, "print", "alt")
        bildirim_goster(c, "Ekran görüntüsü kaydedildi")
        tus_vur(c, "v", "ctrl")
        uygulama_hucre(c, *gorunum139.durum(), SONUC, arka=gorunum139.ALT)
        tus_vur(c, "v", "ctrl")
        _, ppm = uygulama_hucre(c, *gorunum139.dosya(), "ekran_003.png", satirlar=7)
        if ornek:
            with Image.open(ppm) as goruntu:
                goruntu.save(ornek)
        c.vurus("esc", "ctrl", "shift")
        kapat(c, konum, esc=False)
        c.shutdown()
    _, x, y, en, boy = gorunum139.pencere(gen, 800, 2)
    beklenen = b"".join(pikseller[(j*gen+x)*3:(j*gen+x+en)*3] for j in range(y, y+boy))
    asil = fat_oku(veri, ("Resimler", "ekran_001.png"))
    with Image.open(BytesIO(asil)) as goruntu:
        assert goruntu.size == (en, boy) and goruntu.convert("RGB").tobytes() == beklenen
    assert fat_oku(veri, ("hedef", "ekran_001.png")) == KORU
    for no in (2, 3):
        assert fat_oku(veri, ("hedef", f"ekran_{no:03}.png")) == asil
    print(f"DALGA52 PNG PANO OK {derleyici}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--kaynak", type=Path, default=MASAUSTU)
    p.add_argument("--ornek", type=Path)
    args = p.parse_args()
    with calisma_dizini(prefix="d52-png-") as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.ornek)
