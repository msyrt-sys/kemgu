"""Donanım raporunu QMP PCI, UEFI RAM tanımları, FAT ve PSF ile karşılaştır."""

import argparse
from pathlib import Path
import re
import struct

from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga36_donanim_qemu import qmp_aygitlari
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre
from dalga43_masaustu import KOMUT, baslat, kapat, tikla
from surec_imaj import usb_hazirla


MARKALAR = (b"CPU KEMGUQEMUCPU ", b"CPUID aile model", b"GOP_KIP ", b"ACPI_TABLO FACP ",
           b"USB_AYGIT ", b"USB_ARAYUZ ", b"PCI_BAR ", b"SAAT HPET ", b"s\xc3\xbcr\xc3\xbcc\xc3\xbc yok")


def esle(c, rapor):
    for parca in MARKALAR:
        assert parca in rapor, parca
    pci = list(qmp_aygitlari([a for b in c.q.call("query-pci") for a in b["devices"]]))
    beklenen = {(a["bus"], a["slot"], a["function"], a["id"]["vendor"], a["id"]["device"]) for a in pci}
    es = re.findall(rb"^PCI_AYGIT 0000:([0-9a-f]+):([0-9a-f]+)\.([0-9a-f]) ([0-9a-f]+):([0-9a-f]+) ",
                    rapor, re.M)
    assert {tuple(int(k, 16) for k in p) for p in es} == beklenen
    konum = int(re.search(rb"^BILGI_ADRES (\d+)", c.ser.read_bytes(), re.M)[1])
    bas, boy, adim = struct.unpack_from("<QQQ", c.mem(konum, 104), 72)
    tablo = c.mem(bas, boy)
    ram = [struct.unpack_from("<I4xQ8xQ", tablo, i) for i in range(0, boy, adim)]
    es = re.findall(rb"^BELLEK_BOLGE (\d+) 0x([0-9a-f]+) (\d+)$", rapor, re.M)
    assert [(int(t), int(a, 16), int(n)) for t, a, n in es] == ram


def deney(w, elf, negatif):
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    no_nic = ("-nic", "none")
    with boot(w, usb, nvme, sata, klavye="ps2", ag_aygitlari=no_nic) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"KUR TAMAM\n" in komut(c, "kur nvme0 --evet")
    *_, veri = bolumler(nvme.disk)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes()}})
    aygit = no_nic if negatif else (
        "-netdev", "user,id=ag,restrict=on", "-device", "e1000e,id=intel,netdev=ag",
        "-audiodev", "none,id=ses", "-device", "ich9-intel-hda,id=hda",
        "-device", "hda-output,bus=hda.0,audiodev=ses")
    with boot(w, nvme, usb, sata, klavye="ps2", acilis="nvme", ag_aygitlari=aygit, gop_coz=(1280, 800),
              cpu_modeli="qemu64,vendor=KEMGUQEMUCPU") as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        cikti = komut(c, "donanim rapor")
        esle(c, cikti)
        if negatif:
            assert b"Ethernet e1000e" not in cikti and b"HDA aygit bulunamadi" in cikti
        else:
            assert b"Ethernet e1000e" in cikti and b"HDA_CIKIS 3 2" in cikti
        bas = cikti[cikti.index(b"CPU KEMGUQEMUCPU "):cikti.index(b"KABUK_HAZIR\n")]
        assert b"UYARI /ev/donanim.txt" not in bas
        assert b"CPU KEMGUQEMUCPU " in komut(c, "cat /ev/donanim.txt")
        c.expected = c.output()
        konum = baslat(c)
        # İkinci güç menüsü satırına başka bir aygıt eklenmesi Sistem Bilgisi'nin ilk sıradaki yerini değiştirmez.
        tikla(c, 1180, 788)
        y = uygulama_hucre(c, 1120, 720, " Sistem Bilgisi   ", arka=0x326fb2, satirlar=2)[0]
        tikla(c, 1160, y + 8)
        uygulama_hucre(c, 88, 76, "Sistem Bilgisi", arka=0x326fb2)
        uygulama_hucre(c, 88, 100, "CPU KEMGUQEMUCPU")
        seri = c.ser.read_bytes()
        cevrim_ms = int(re.search(rb"^ACILIS_CEVRIM_MS (\d+)$", seri, re.M)[1])
        kabuk_cevrimi = int(re.search(rb"^ACILIS_TSC kabuk (\d+)$", seri, re.M)[1])
        sure = c.sayi("ks_acilis_ms")
        assert 0 < kabuk_cevrimi // cevrim_ms <= sure < 60_000
        _, ekran = uygulama_hucre(c, 88, 116, f"Son açılış süresi (çekirdek, ms) {sure}")
        (w / "ornek.ppm").write_bytes(ekran.read_bytes())
        if not negatif:
            kapat(c, konum)
            c.input(KOMUT)
            uygulama_hucre(c, 88, 76, "Sistem Bilgisi", arka=0x326fb2)
            uygulama_hucre(c, 88, 100, "CPU KEMGUQEMUCPU")
        q.call("quit")
        assert p.wait(timeout=5) == 0
    fat = Fat(veri.read())
    assert fat.get("/donanim.txt") == bas
    fat.verify_info()
    print(f"DALGA44 donanım {'aygıtsız' if negatif else 'HDA/e1000e'}: QMP, EFI haritası, FAT ve Sistem Bilgisi")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("--negatif", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.negatif)
