"""Ekran PNG'sini panodan Dosyalar'a yapıştır ve imajdan doğrula."""

import argparse
from io import BytesIO
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, screendump
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, imaj, veri_yukle
from dalga41_yedek_qemu import fat_oku, kur
from dalga42_masaustu_kahin import bildirim_goster, tus_vur, uygulama_hucre
from dalga43_masaustu import baslat, kapat, tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga52_arama import MASAUSTU
from surec_elf import derle
from surec_imaj import usb_hazirla

KORU = "Mevcut dosyanın içeriği".encode()
SONUC = "Ekran görüntüsü yapıştırıldı"


def kos(w, derleyici, kaynak, ornek):
    from PIL import Image

    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa = w / "masaustu.elf"
    derle(derleyici, kaynak, masa)
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri = kur(w, usb, nvme, sata)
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
        uygulama_hucre(c, 88, 76, "Dosyalar", arka=0x326fb2)
        y, _ = uygulama_hucre(c, 168, 116, "HEDEF/", on=0x55ffff, satirlar=7)
        tikla(c, 184, y + 6)
        tus_vur(c, "ret")
        uygulama_hucre(c, 168, 116, "ekran_001.png", satirlar=7)
        tus_vur(c, "v", "ctrl")
        gen, _, pikseller = screendump(q.f, w / "qmp-kaynak.ppm", q.response)
        tus_vur(c, "print", "alt")
        bildirim_goster(c, "Ekran görüntüsü kaydedildi")
        tus_vur(c, "v", "ctrl")
        uygulama_hucre(c, 88, 212, SONUC, arka=0x223249)
        tus_vur(c, "v", "ctrl")
        _, ppm = uygulama_hucre(c, 168, 116, "ekran_003.png", satirlar=7)
        if ornek:
            with Image.open(ppm) as goruntu:
                goruntu.save(ornek)
        c.vurus("esc", "ctrl", "shift")
        kapat(c, konum, esc=False)
        c.shutdown()
    beklenen = b"".join(pikseller[(j * gen + 80) * 3:(j * gen + 80 + 272) * 3]
                       for j in range(72, 72 + 160))
    asil = fat_oku(veri, ("Resimler", "ekran_001.png"))
    with Image.open(BytesIO(asil)) as goruntu:
        assert goruntu.size == (272, 160) and goruntu.convert("RGB").tobytes() == beklenen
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
