"""QEMU firmware'ine SSDT ver ve sonuçları donanım raporundan doğrula."""

import argparse
from pathlib import Path
import re
import struct

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from surec_imaj import imajlar


def kapsam(op, veri):
    boy = len(veri) + 1
    if boy > 63:
        boy += 1
        assert boy < 4096
        return bytes((op, 64 | (boy & 15), boy >> 4)) + veri
    return bytes((op, boy)) + veri


def paket(*degerler):
    return kapsam(18, bytes((len(degerler),)) + b"".join(degerler))


def sayi(n):
    return b"\x0c" + struct.pack("<I", n)


def c_durumu(alan, genislik, ofset, erisim, adres, tur, sure, guc):
    gas = struct.pack("<BHBBBBQBB", 130, 12, alan, genislik, ofset, erisim, adres, 121, 0)
    kaynak = kapsam(17, sayi(len(gas)) + gas)
    return paket(kaynak, sayi(tur), sayi(sure), sayi(guc))


def tablo(bozuk):
    cst = paket(sayi(3 if bozuk else 2), c_durumu(127, 1, 2, 1, 0, 1, 1, 1000),
                c_durumu(1, 8, 0, 1, 0x414, 2, 80, 500))
    pss = paket(paket(*(sayi(n) for n in (2500, 35000, 12, 12, 3, 3))),
                paket(*(sayi(n) for n in (800, 8000, 12, 12, 1, 1))))
    if bozuk:
        pss = paket(paket(*(sayi(n) for n in (2500, 35000, 12, 12, 3))))
    aml = b"\x08_CST" + cst + b"\x08_PSS" + pss
    baslik = struct.pack("<4sIBB6s8sI4sI", b"SSDT", 36 + len(aml), 2, 0, b"KEMGU ",
                         b"DALGA051", 1, b"TEST", 1)
    veri = bytearray(baslik + aml)
    veri[9] = -sum(veri) & 255
    return veri


def dene(w, cekirdek, kip, cpu):
    w.mkdir()
    (w / "k.elf").symlink_to(cekirdek / "k.elf")
    (w / "esp").symlink_to(cekirdek / "esp", target_is_directory=True)
    usb, nvme, sata = imajlar(w, {})
    ek = ()
    if kip != "yok":
        yol = w / "ssdt.aml"
        yol.write_bytes(tablo(kip == "bozuk"))
        ek = ("-acpitable", f"file={yol}")
    with boot(w, usb[0], nvme, sata, klavye="ps2", smp=4, cpu_modeli=cpu,
              ag_aygitlari=("-nic", "none"), qemu_ek=ek) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        ilk = c.output()
        c.input("donanim rapor")
        rapor = bekle("ACPI donanım raporu", lambda: c.output()[len(ilk):],
                      lambda s: b"AP MWAIT" in s and s.endswith(b"KABUK_HAZIR\n"), surec=p)
        satirlar = rapor.splitlines()
        if kip == "yok":
            assert b"ACPI _CST yok" in satirlar and b"ACPI _PSS yok" in satirlar, rapor
        elif kip == "bozuk":
            assert b"ACPI _CST gecersiz" in satirlar and b"ACPI _PSS gecersiz" in satirlar, rapor
        else:
            assert b"ACPI _CST durum 2" in satirlar and b"ACPI _PSS durum MHz 2 800 2500" in satirlar, rapor
        bekleme = next(s for s in satirlar if s.startswith(b"AP MWAIT "))
        if cpu.endswith("monitor=off"):
            assert bekleme == b"AP MWAIT yok HLT", rapor
        if re.fullmatch(rb"AP MWAIT C1 bekleme \d+", bekleme):
            ilk_adet = int(bekleme.split()[-1])
            assert ilk_adet > 0, rapor
            son = bekle("MWAIT bekleme artışı", lambda: c.sayi("smp_mwait_adet"),
                        lambda n: n >= ilk_adet + 6, sure=3, surec=p)
            print(f"MWAIT sayacı {ilk_adet} → {son}", flush=True)
        else:
            assert bekleme.endswith(b" HLT") and c.sayi("smp_mwait_adet") == 0, rapor
            # Kesmeyle uyanan AP yeniden HLT'ye girebilir. Önyükleme
            # çekirdeğini sayma ve tanıya yalnız bekleme bitlerini taşı.
            def bekleyenler():
                ham = q.call("human-monitor-command", {"command-line": "info registers -a"})
                return {int(no): int(bit) for no, bit in
                        re.findall(r"CPU#(\d+)\b.*?\bHLT=([01])", ham, re.S) if no != "0"}

            bekle("Üç AP aynı anda HLT", bekleyenler,
                  lambda durum: durum == {1: 1, 2: 1, 3: 1}, sure=3, surec=p)
        secilen = [s.decode() for s in satirlar if s.startswith((b"ACPI _CST", b"ACPI _PSS", b"AP MWAIT"))]
        print(kip, cpu, *secilen, sep=" / ", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("--yalniz-olumlu", action="store_true")
    args = p.parse_args()
    cekirdek = args.dizin.resolve()
    if not args.yalniz_olumlu:
        dene(cekirdek / "yok", cekirdek, "yok", "qemu64,monitor=off")
        dene(cekirdek / "bozuk", cekirdek, "bozuk", "qemu64,monitor=off")
    dene(cekirdek / "var", cekirdek, "var", "max,monitor=on")
