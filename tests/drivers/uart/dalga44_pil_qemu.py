"""ACPI SSDT pil paketi ve pil olmayan q35 görev çubuğu."""

import gorunum139
import argparse
from pathlib import Path
import socket
import struct

from bekle import bekle
from dalga12_kahin import boot
from dalga42_masaustu_kahin import seri_komut, uygulama_hucre
from psf_kahin import screendump
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def uzunluk(n):
    if n + 1 <= 63:
        return bytes((n + 1,))
    n += 2
    assert n <= 4095
    return bytes((0x40 | n & 0xF, n >> 4))


def paket(degerler):
    veri = bytes((len(degerler),))
    for v in degerler:
        veri += b"\x0d" + v + b"\0" if isinstance(v, bytes) else b"\x0c" + struct.pack("<I", v)
    return b"\x12" + uzunluk(len(veri)) + veri


def tablo(dosya, kapasite):
    nesneler = (b"BAT0\x08_HID\x0dPNP0C0A\0\x08_BIF" +
                paket([0, 10000, 10000, 1, 12000, 750, 250, 100, 100, b"QEMU", b"44", b"LION", b"KEMGU"]) +
                b"\x08_BST" + paket([2, 3000, kapasite, 12000]))
    aml = b"\x5b\x82" + uzunluk(len(nesneler)) + nesneler
    bas = bytearray(struct.pack("<4sIBB6s8sI4sI",
                               b"SSDT", 36+len(aml), 2, 0, b"KEMGU ", b"DALGA44 ", 1, b"PY44", 1))
    bas[9] = (-(sum(bas) + sum(aml))) & 255
    dosya.write_bytes(bas + aml)
    return dosya


def deney(w, elf, var):
    usb, nvme, sata = imajlar(w, {}, masaustu=elf.read_bytes())
    eki = ("-acpitable", f"file={tablo(w / 'pil.aml', 6500)}") if var else ()
    with boot(w, usb[0], nvme, sata, klavye="ps2", qemu_ek=eki, gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none"), seri_baglanti=True) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        uygulama_hucre(c, 1280-168, gorunum139.cubuk(), "TR-Q", on=gorunum139.IPUCU, arka=gorunum139.ALT)

        def pil_goruntusu():
            gen, yuk, b = screendump(q.f, w / "ornek.ppm", q.response)
            assert (gen, yuk) == (1280, 800)
            for sat in range(11):
                for sut in range(13):
                    x, y = gen - 120 + sut, yuk - 17 + sat
                    renk = "223249"
                    if var and ((sut < 12 and (sat in (0, 10) or sut in (0, 11)))
                                or (sut == 12 and 3 <= sat <= 7)):
                        renk = "8ba1bb"
                    elif var and 1 <= sut <= 6 and 1 <= sat <= 9:
                        renk = "68ce96"
                    i = (y * gen + x) * 3
                    if b[i:i + 3] != bytes.fromhex(renk):
                        return x, y, b[i:i + 3].hex(), renk
            return None

        bekle("Pil simgesi pikselleri", pil_goruntusu, lambda fark: fark is None, surec=p)
        if var:
            assert b"ACPI_PIL 65 2 0\n" in ser.read_bytes()
        else:
            assert b"ACPI_PIL " not in ser.read_bytes()
        with socket.socket(socket.AF_UNIX) as moni:
            moni.connect(str(w / "dalga12-uart.sock"))
            rapor = seri_komut(c, moni, "donanim rapor", b"CPU ")
            assert (b"PIL yuzde durum 65 2\n" in rapor) == var
    print(f"DALGA44 ACPI pil {'%65, şarj' if var else 'yok, gösterge gizli'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("--pil", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.pil)
