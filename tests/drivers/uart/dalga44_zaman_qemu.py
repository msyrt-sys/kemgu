"""QEMU HPET/PIT referanslarını ve HLT'den dönen kullanıcı uykusunu ölç."""

import argparse
from pathlib import Path
import re

from dalga36_pty_qemu import SeriKosucu, qemu_pty, uefi_komutu, usb_hazirla


def kayit(qmp, adres, boy):
    cikti = qmp.call("human-monitor-command", {"command-line": f"xp /1{boy}x {adres:#x}"})
    return int(cikti.rsplit(":", 1)[1].strip(), 16)


def deney(w, hpet):
    esp, _ = usb_hazirla(w, {"zaman44.elf": (w / "zaman44.elf").read_bytes()})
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
                once = kayit(qmp, a + 0xF0, "g")
            else:
                assert secim is None, acilis[-1800:]
            cikti = seri.komut("zaman44")
            tik = re.search(rb"\nUYKU_TIK (\d+)\n", cikti)
            assert tik and 24 <= int(tik[1]) <= 27, cikti[-1800:]
            if hpet:
                ms = (kayit(qmp, a + 0xF0, "g") - once) * fs / 10**12
                assert 220 <= ms <= 480, (ms, tik[1])
            assert b"\n44-zaman-son\n" in seri.komut("echo 44-zaman-son")
    print(f"DALGA44 {'HPET' if hpet else 'PIT'}: TSC ve {int(tik[1]) * 10} ms konuk uykusu", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("--pit", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), not a.pit)
