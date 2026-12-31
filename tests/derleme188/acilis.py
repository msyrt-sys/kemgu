"""İki x86 çekirdeğini tek tek aç. Firmware dışındaki TCG komutlarını say."""
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = ["tests/qemu", "tests/drivers/uart", "tools"]
from bekle import bekle, seri_oku
from uefi_imaj import hazirla_uefi
from yas115 import Sayac


def ac(w, elf):
    sayac = Sayac(w, elf)
    # Ana makine seri yazıyı geç okuyabilir. Her iki sayacı da konuğun
    # aynı iki program sayacında örnekle. Aradaki fark firmware'i dışlar.
    bas = struct.unpack_from("<Q", elf.read_bytes(), 24)[0]
    son, = [int(s.split()[0], 16) for s in subprocess.check_output(["nm", elf], text=True).splitlines()
            if s.endswith(" ke_kabuk_hazir")]
    iz = w / "iz"
    subprocess.run(["cc", "-O2", "-Wall", "-Werror", "-shared", "-fPIC",
                    "tests/hizos173/iz.c", "-o", w / "iz.so"], check=True)
    sayac.ek += ["-plugin", f"{w}/iz.so,yol={sayac.yol},iz={iz},pc={bas:x},pc={son:x}"]
    seri = w / "seri"
    hazirla_uefi(w / "disk.img", w / "efi", elf)
    shutil.copyfile("/usr/share/OVMF/OVMF_VARS_4M.fd", w / "vars.fd")
    komut = ["qemu-system-x86_64", "-machine", "q35", "-accel", "tcg", "-smp", "1",
             "-icount", "shift=3,sleep=off",
             "-m", "256M", "-display", "none", "-vga", "std", "-nic", "none", "-no-reboot",
             "-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
             "-drive", f"if=pflash,format=raw,file={w}/vars.fd",
             "-drive", f"file={w}/disk.img,if=none,id=d0,format=raw",
             "-device", "qemu-xhci,id=x", "-device", "usb-kbd,bus=x.0",
             "-device", "nvme,drive=d0,serial=kemgu10", "-serial", f"file:{seri}", *sayac.ek]
    with subprocess.Popen(komut) as q:
        try:
            veri = bekle("kabuk", lambda: seri_oku(seri), lambda s: b"KABUK_HAZIR" in s,
                         sure=90, surec=q, bildirim=seri)
            if veri.count(b"KEMGU-OS UEFI") != 1:
                raise RuntimeError("UEFI açılış sayısı yanlış")
            (ilk, n), (sonuc, m) = struct.iter_unpack("=QQ", iz.read_bytes())
            if (ilk, sonuc) != (bas, son):
                raise RuntimeError("Açılış izleri eksik veya sırasız")
            adet = m - n
            if adet <= 0:
                raise RuntimeError("ELF sayacı boş")
            print(elf, adet, flush=True)
        finally:
            q.terminate()
            try:
                q.wait(5)
            except subprocess.TimeoutExpired:
                q.kill()


def ana():
    if len(sys.argv) < 3:
        raise SystemExit("Kullanım: acilis.py TABAN ADAY ...")
    for yol in sys.argv[1:]:
        with TemporaryDirectory(dir="build", prefix="ac188-") as tmp:
            w = Path(tmp)
            subprocess.run(["clang", "--target=x86_64-unknown-windows", "-ffreestanding",
                            "-fno-stack-protector", "-fno-builtin", "-mno-red-zone", "-O2",
                            "-c", "boot/efi/stub.c", "-o", w / "stub.obj"], check=True)
            subprocess.run(["lld-link", "-timestamp:0", "-subsystem:efi_application", "-entry:efi_main",
                            "-nodefaultlib", f"-out:{w}/efi", w / "stub.obj"], check=True)
            ac(w, Path(yol))


if __name__ == "__main__":
    ana()
