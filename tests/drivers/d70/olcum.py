"""Geçici kabuk derlemesinde çağrı süreleri. Ürün kabuğuna komut eklemez."""
from pathlib import Path
import re
import sys

from iki import HAZIR, CEKIRDEK, x86, kabuk, calisma_dizini, cekirdek_derle, derle, usb_hazirla
from arm_blok_kahin import disk_yap
from qemu_arm import komut, hizlandirici


def ekle(w, kaynak, sayac):
    s = kaynak.read_text(encoding="utf-8")
    kod = Path(__file__).with_name("olcum.kem.in").read_text(encoding="utf-8")
    yer = 'eğer bm_esit(cmd,"gizli") ve bm_esit(arg,"rastgele rapor")'
    assert s.count(yer) == 1
    t = w/kaynak.name
    t.write_text(s.replace(yer, 'eğer bm_esit(cmd,"olc70") { ver d70_olc(); }\n    '+yer)
                 + "\n" + kod.replace("@SAYAC@", sayac), encoding="utf-8")
    return t


def oku(w, ad, q, istem):
    with kabuk(w, ad, q+["-nic", "none"], istem) as calistir:
        s = calistir("olc70", "DSA70", 90)
        for tur in ("KEM70", "DSA70"):
            olcu = re.findall(tur.encode()+rb" (\d+) (\d+) (\d+)", s)
            assert len(olcu) == 1 and min(map(int, olcu[0]))>0, (tur, olcu)
            print(ad, tur, *map(int, olcu[0]), "us", flush=True)


def kos(w, der):
    cekirdek_derle(w, der, ekle(w, CEKIRDEK, "ver ag_us();"))
    esp, _ = usb_hazirla(w, {})
    oku(w, "x86-tcg", x86(w, esp.disk, "max"), HAZIR)
    t = ekle(w, Path("build/kem_os_comb.kem"),
             "değişken t: tam64=arm_ag_sayac(); değişken f: tam64=kz_cntfrq(); "
             "ver (t/f)*1000000+(t%f)*1000000/f;")
    img = derle(w/"arm", Path(der), t)
    disk = disk_yap(w, "gpt")
    for hiz in ["tcg"]+(["kvm"] if hizlandirici()=="kvm" else []):
        q = komut(["-display", "none", "-kernel", img, "-global", "virtio-mmio.force-legacy=false",
                   "-drive", f"file={disk},format=raw,if=none,id=d0", "-device",
                   "virtio-blk-device,drive=d0"], hiz=hiz)
        oku(w, "arm-"+hiz, q, b"kemgu> ")


if __name__ == "__main__":
    with calisma_dizini(prefix="olc70-") as tmp:
        kos(Path(tmp), sys.argv[1])
