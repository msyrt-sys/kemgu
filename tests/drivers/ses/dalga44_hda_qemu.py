"""Intel HDA keşfini QEMU PCI/MMIO ve DMA dökümünden doğrula."""

import argparse
from collections import deque
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "uart"))
from dalga36_pty_qemu import qemu_pty, uefi_komutu
from seri_kosucu import SeriKosucu
from surec_imaj import usb_hazirla


def fiziksel_oku(qmp, adres, boyut, dosya):
    qmp.call("pmemsave", {"val": adres, "size": boyut, "filename": str(dosya)})
    b = dosya.read_bytes()
    assert len(b) == boyut
    return b


def hda_bar(qmp):
    aygitlar = [d for bus in qmp.call("query-pci") for d in bus["devices"]]
    kayitlar = [d for d in aygitlar if d.get("qdev_id") == "hda44"]
    if not kayitlar:
        return None
    assert len(kayitlar) == 1
    aygit = kayitlar[0]
    assert (aygit["id"]["vendor"], aygit["id"]["device"]) == (0x8086, 0x293E), aygit
    return next(b["address"] for b in aygit["regions"] if b["bar"] == 0)


def mmio(qmp, adres, boy):
    cevap = qmp.call("human-monitor-command", {"command-line": f"xp /1{boy}x {adres:#x}"})
    assert ":" in cevap, cevap
    return int(cevap.rsplit(":", 1)[1].strip(), 16)


def cevaplar(qmp, bar, kok):
    fiziksel_oku(qmp, bar, 0x60, kok / "hda-mmio.bin")
    corb = mmio(qmp, bar + 0x40, "w") | mmio(qmp, bar + 0x44, "w") << 32
    rirb = mmio(qmp, bar + 0x50, "w") | mmio(qmp, bar + 0x54, "w") << 32
    corbwp = mmio(qmp, bar + 0x48, "h")
    corbrp = mmio(qmp, bar + 0x4A, "h")
    rirbwp = mmio(qmp, bar + 0x58, "h") & 0xFF
    assert corb and rirb == corb + 1024 and corb % 4096 == 0
    assert 0 < corbwp == (corbrp & 0xFF) == rirbwp, (corbwp, corbrp, rirbwp)
    assert not (mmio(qmp, bar + 0x4C, "b") & 2 or mmio(qmp, bar + 0x5C, "b") & 2)
    assert mmio(qmp, bar + 0x4E, "b") & 3 == mmio(qmp, bar + 0x5E, "b") & 3 == 2
    komutlar = fiziksel_oku(qmp, corb, 1024, kok / "hda-corb.bin")
    yanitlar = fiziksel_oku(qmp, rirb, 2048, kok / "hda-rirb.bin")
    eslesme = {}
    for i in range(1, rirbwp + 1):
        komut, = struct.unpack_from("<I", komutlar, i * 4)
        yanit, codec = struct.unpack_from("<II", yanitlar, i * 8)
        assert codec & 31 == komut >> 28
        eslesme[codec, (komut >> 20) & 127, komut & 0xFFFFF] = yanit
    return eslesme


def yol_bul(yanit, codec, fg):
    def param(node, reg):
        return yanit[codec, node, 0xF0000 | reg]

    def baglar(node):
        bilgi = param(node, 14)
        bit = 16 if bilgi & 0x80 else 8
        sonuc = []
        for i in range(0, bilgi & 127, 32 // bit):
            deger = yanit[codec, node, 0xF0200 | i]
            for j in range(min(32 // bit, (bilgi & 127) - i)):
                entry = (deger >> (bit * j)) & ((1 << bit) - 1)
                aralik = 1 << (bit - 1)
                if entry & aralik:
                    sonuc.extend(range(sonuc[-1] + 1, (entry & (aralik - 1)) + 1))
                else:
                    sonuc.append(entry)
        return sonuc

    aralik = param(fg, 4)
    dugumler = {n: param(n, 9) for n in range(aralik >> 16, (aralik >> 16) + (aralik & 255))}
    for n, caps in dugumler.items():
        if caps >> 20 & 15 != 4 or caps & 512 or not param(n, 12) & 16:
            continue
        kuyruk = deque([(n,)])
        goruldu = {n}
        while kuyruk:
            yol = kuyruk.popleft()
            u = yol[-1]
            a = dugumler[u]
            tur = a >> 20 & 15
            if tur == 0 and a & 513 == 1:
                return yol
            if a & 256 and (u == n or tur in (2, 3)):
                for v in baglar(u):
                    if v in dugumler and v not in goruldu:
                        kuyruk.append((*yol, v))
                        goruldu.add(v)
    raise AssertionError("QEMU codec dökümünde analog stereo çıkış yok")


def deney(kok, kip):
    esp, _ = usb_hazirla(kok, {})
    komut = uefi_komutu(kok) + [
        "-no-reboot", "-nic", "none", "-device", "qemu-xhci,id=x",
        "-drive", f"file={esp.disk},if=none,id=boot,format=raw",
        "-device", "usb-storage,bus=x.0,drive=boot,bootindex=1",
    ]
    if kip != "yok":
        komut += ["-device", "ich9-intel-hda,id=hda44"]
    if kip in ("output", "duplex"):
        komut += ["-audiodev", "none,id=ses", "-device", f"hda-{kip},audiodev=ses"]
    with qemu_pty(kok, komut) as (surec, qmp, hedef):
        with (kok / "hda.jsonl").open("w", encoding="utf-8") as gunluk, SeriKosucu(hedef, gunluk) as seri:
            qmp.call("cont")
            seri.bekle()
            rapor = seri.komut("donanim rapor")
            bar = hda_bar(qmp)
            if kip == "yok":
                assert bar is None
                assert b"\nHDA aygit bulunamadi\n" in rapor, rapor
            elif kip == "codec-yok":
                assert bar is not None
                assert b"\nHDA codec cikis yolu yok\n" in rapor, rapor
                assert not mmio(qmp, bar + 0x0E, "h")
            else:
                assert bar is not None
                yanit = cevaplar(qmp, bar, kok)
                es = re.search(rb"\nHDA_CODEC (\d+) (\d+) (\d+)\n", rapor)
                assert es, rapor
                adres, kimlik, fg = map(int, es.groups())
                assert kimlik == yanit[adres, 0, 0xF0000] and kimlik >> 16 == 0x1AF4
                assert yanit[adres, fg, 0xF0005] & 255 == 1
                yol = yol_bul(yanit, adres, fg)
                es = re.search(rb"\nHDA_CIKIS ([\d ]+)\n", rapor)
                assert es and tuple(map(int, es[1].split())) == yol, (es, yol)
                print(f"HDA {kip}: codec={kimlik:08x}, grup={fg}, yol={yol}, {len(yanit)} DMA yanıtı")
            assert b"\n44-yasiyor\n" in seri.komut("echo 44-yasiyor")
    print(f"HDA {kip}: kabuk çalışıyor", flush=True)


if __name__ == "__main__":
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument("kok", type=Path)
    secenek.add_argument("kip", choices=("output", "duplex", "codec-yok", "yok"))
    args = secenek.parse_args()
    deney(args.kok.resolve(), args.kip)
