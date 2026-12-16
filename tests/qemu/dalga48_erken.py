"""İlk istisnayı GOP ve RAM'de, güvenli açılışı aynı ESP üzerinde doğrula."""

import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

from PIL import Image

from acilis_kaydi import icerik
from bekle import bekle, seri_oku
from dalga12_fat import Fat
from dalga12_kahin import Console, boot, screendump
from dalga47_rapor import imaj_hazirla
from psf_kahin import font_yukle, glif_ciz, karsilastir


ASAMALAR = b"ERKEN_ASAMA IDT\nERKEN_ASAMA BSS\nERKEN_ASAMA GOP ESLEME\nERKEN_ASAMA SAYFALAMA\n"
ISTISNA = re.compile(rb"KEMGU ERKEN ISTISNA\nVEKTOR 0000000000000006\n"
                     rb"HATA 0000000000000000\nRIP [0-9A-F]{16}\n"
                     rb"CR2 0000000000000000\nADIM 0000000000000003\n")
MENU = b"KEMGU ACILIS MENUSU"


def tus(q, kod):
    q.call("send-key", {"keys": [{"type": "qcode", "data": kod}]})


def istisna_ekrani(q, w, satirlar):
    ppm = w / "istisna.ppm"
    gen, yuk, piksel = screendump(q.f, ppm, q.response)
    font = font_yukle()
    for i, satir in enumerate(satirlar):
        hucreler = [0x402040] * (len(satir) * 8 * 16)
        genislik = len(satir) * 8
        for j, harf in enumerate(satir):
            glif_ciz(hucreler, genislik, 16, font, j * 8, 0, harf, 0xffffff, 0x402040)
        assert genislik * 2 <= gen and (i + 1) * 32 <= yuk
        beklenen = [renk for y in range(32)
                   for renk in hucreler[(y // 2)*genislik:(y // 2 + 1)*genislik]
                   for _ in range(2)]
        okunan = b"".join(piksel[y*gen*3:(y*gen + 2*genislik)*3] for y in range(i*32, i*32 + 32))
        assert karsilastir(okunan, beklenen, 2*genislik)[0] == 0, ("GOP", i, satir)
    with Image.open(ppm) as kare:
        kare.save(w / "istisna.png")


def dene(kok):
    w, esp, nvme, sata = imaj_hazirla(
        kok, "erken", tani=True, tani_ayar=b"acilis_menu=1\ntani=1\ntani_istisna=3\n")
    ilk_disk = sha256(esp.read()).digest()
    with boot(w, esp, nvme, sata, yeniden_ac=True, ag_aygitlari=("-nic", "none")) as (q, p, seri):
        bekle("İlk EFI menüsü", lambda: seri_oku(seri), lambda s: MENU in s, sure=35, surec=p)
        tus(q, "1")
        cikti = bekle("Üçüncü erken aşamada gerçek #UD", lambda: seri_oku(seri),
                      ISTISNA.search, sure=20, surec=p)
        istisna = ISTISNA.search(cikti).group()
        assert b"KABUK_HAZIR" not in cikti
        istisna_ekrani(q, w, istisna.splitlines())
        halka = w / "halka.bin"
        simgeler = subprocess.check_output(["nm", "-S", str(w / "k.elf")], text=True)
        adres, boy = next(s.split()[:2] for s in simgeler.splitlines() if s.endswith(" D erken_gunluk"))
        q.call("pmemsave", {"val": int(adres, 16), "size": int(boy, 16), "filename": str(halka)})
        veri = halka.read_bytes()
        n = int.from_bytes(veri[:8], "little")
        assert veri[8:8+n] == ASAMALAR.rsplit(b"ERKEN_ASAMA", 1)[0] + istisna
        assert sha256(esp.read()).digest() == ilk_disk, "ESP bağlanmadan önce yazıldı"

        q.call("system_reset")
        bekle("Aynı VM'de ikinci EFI menüsü", lambda: seri_oku(seri),
              lambda s: s.count(MENU) == 2, sure=35, surec=p)
        tus(q, "2")
        c = Console(w, q, p, seri)
        assert b"KEMGU EFI KIP GUVENLI" in seri_oku(seri)[len(cikti):]
        c.shutdown()

    gunluk = icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
    baslik, govde = gunluk.split(b"\n", 1)
    _, sira, _, boy = baslik.split()
    assert sira == b"1" and int(boy) == len(govde)
    assert ASAMALAR in govde, "ESP'de erken halka yok"
    assert govde.count(b"ERKEN_ASAMA") == 4 and b"KEMGU ERKEN ISTISNA" not in govde
    assert b"ACILIS_KIP GUVENLI\n" in govde and govde.endswith(b"KAPANIS TEMIZ\n")
    print(f"DALGA48 ERKEN GOP, RAM {n} bayt, aynı ESP'de güvenli açılış ve temiz kayıt", flush=True)


if __name__ == "__main__":
    dene(Path(sys.argv[1]).resolve())
