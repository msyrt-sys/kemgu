"""QEMU HPET/PIT referanslarını ve HLT'den dönen kullanıcı uykusunu ölç."""

import argparse
from pathlib import Path
import re
import subprocess

from dalga36_pty_qemu import SeriKosucu, qemu_pty, uefi_komutu, usb_hazirla


def kayit(qmp, adres, boy):
    cikti = qmp.call("human-monitor-command", {"command-line": f"xp /1{boy}x {adres:#x}"})
    return int(cikti.rsplit(":", 1)[1].strip(), 16)


def deney(w, hpet):
    esp, _ = usb_hazirla(w, {"saat.elf": (w / "saat.elf").read_bytes()})
    semboller = subprocess.check_output(["nm", "-n", str(w / "k.elf")], text=True)
    tik_adresi, = (int(s.split()[0], 16) for s in semboller.splitlines() if s.endswith(" kem_tik"))
    ram = w / "tik.bin"
    komut = uefi_komutu(w) + [
        "-no-reboot", "-nic", "none", "-device", "qemu-xhci,id=x",
        "-drive", f"file={esp.disk},if=none,id=boot,format=raw",
        "-device", "usb-storage,bus=x.0,drive=boot,bootindex=1",
    ]
    if not hpet:
        komut += ["-no-hpet"]
    with qemu_pty(w, komut) as (p, qmp, hedef), (w / "zaman.jsonl").open("w", encoding="utf-8") as gunluk:
        with SeriKosucu(hedef, gunluk) as seri:
            qmp.call("cont")
            acilis = seri.bekle()
            pit = re.search(rb"\nAPIC_REF \d+ (\d+) \d+", acilis)
            assert pit, acilis[-1800:]
            secim = re.search(rb"\nHPET_TSC (\d+) (\d+) (\d+)\n", acilis)
            if hpet:
                assert secim, acilis[-1800:]
                a, fs, tsc_ms = map(int, secim.groups())
                assert kayit(qmp, a, "g") >> 32 == fs
                assert kayit(qmp, a + 0x10, "g") & 1
                assert abs(int(pit[1]) - tsc_ms) <= tsc_ms * 0.05, (pit[1], tsc_ms)
            else:
                assert secim is None, acilis[-1800:]
            def tik_oku():
                qmp.call("pmemsave", {"val": tik_adresi, "size": 8, "filename": str(ram)})
                return int.from_bytes(ram.read_bytes(), "little")

            seri.gonder(b"baslat saat geri 1\r")
            seri.bekle(b"\nSAAT GERI 1\n")
            ilk = tik_oku()
            if hpet:
                once = kayit(qmp, a + 0xF0, "g")
            seri.bekle(b"SAAT BITTI\n")
            tik = tik_oku() - ilk
            assert 92 <= tik <= 115, tik
            if hpet:
                ms = (kayit(qmp, a + 0xF0, "g") - once) * fs / 10**12
                assert 900 <= ms <= 1250, (ms, tik)
            assert b"cikis=0" in seri.bekle()
            assert b"\n44-zaman-son\n" in seri.komut("echo 44-zaman-son")
    print(f"DALGA44 {'HPET' if hpet else 'PIT'}: TSC ve {tik * 10} ms konuk uykusu", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("--pit", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), not a.pit)
