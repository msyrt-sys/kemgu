"""Kurulum kılavuzundaki imajları üret ve yalnız QEMU içinde aç."""
import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile

from dalga12_imaj import DATA, gpt
from surec_imaj import dosyali_fat
from arm_kabuk_parite import ArmKabuk, ISTEM
from dalga73_pxe import derle, uret, pxe
from ovmf_gop_kipi import gop_kipi
from dalga36_pty_qemu import qemu_pty, uefi_komutu, SeriKosucu
from qemu_arm import komut, qemu_ac
from surec_elf import derle as elf
from surec_imaj import usb_hazirla
from kisa_yardim import kisa_yardim


def tarif(w, ad, beklenen):
    # Belgeden keyfi bir disk ya da ağ seçeneği çalıştırma.
    kaynak = Path("belgeler/KEMGU_Kurulum.md").read_text(encoding="utf-8")
    blok, = re.findall(rf"^<!-- qemu {ad} -->\n```sh\n(.*?)\n```$", kaynak, re.M | re.S)
    argv = [a.replace("$D", str(w)) for a in shlex.split(blok.replace("\\\n", " "))]
    if argv != beklenen:
        raise ValueError(f"{ad} QEMU tarifi farklı: {argv!r} != {beklenen!r}")
    # Etkileşimli konsol yerine denetleyicinin seri kanalı kullanılır.
    i = argv.index("-nographic")
    argv[i:i+1] = ["-display", "none"]
    return argv


def arm_disk(w):
    masa = w / "masaustu-arm.elf"
    elf("build/kemgu", Path("test/kullanici/masaustu.kem"), masa, arm=True)
    disk = w / "gpt.img"
    veri = w / "arm.fat"
    dosyali_fat(veri, {"bin": {"masaustu.elf": masa.read_bytes()},
                      "ayarlar": {"sistem.cfg": b"ekran=1280x800\n"}})
    gpt(disk, [(veri, 0, DATA)])
    return disk


def arm(w):
    disk = arm_disk(w)
    seri = w / "arm.log"
    cmd = komut(["-nographic", "-kernel", "build/kem_os.img", "-no-reboot",
                 "-m", "512M", "-nic", "none", "-global", "virtio-mmio.force-legacy=false",
                 "-drive", f"file={disk},format=raw,if=none,id=d0,snapshot=on", "-device", "virtio-blk-device,drive=d0"], hiz="tcg")
    cmd = tarif(w, "arm", cmd) + ["-serial", "stdio", "-monitor", "none"]
    with seri.open("wb") as f, qemu_ac(cmd, stdin=subprocess.PIPE, stdout=f) as p:
        kabuk = ArmKabuk(seri, p)
        acilis = kabuk.bekle(ISTEM, sure=60)
        if acilis.count(ISTEM) != 1:
            raise ValueError("ARM64 açılışı yinelendi")
        kabuk.komut("echo merhaba", b"merhaba\n")
    print("ARM64 kemgu> merhaba", flush=True)


def x86(w):
    derle(w, "kemgu")
    masa = w / "masaustu.elf"
    elf("build/kemgu", Path("test/kullanici/masaustu.kem"), masa)
    usb = usb_hazirla(w, {"masaustu.elf": masa.read_bytes()}, masaustu=masa.read_bytes(),
                      dosyalar={"yardim.txt": kisa_yardim()})
    agac = w / "pxe"
    rd = w / "rd"
    (rd / "KEMGU").mkdir(parents=True)
    shutil.copyfile(masa, rd / "KEMGU/MASAUSTU.ELF")
    (rd / "KEMGU/YARDIM.TXT").write_bytes(kisa_yardim())
    # Tek koşumluk imzalama malzemesi TFTP kökünün dışında kalır.
    with tempfile.TemporaryDirectory(dir=w) as td:
        anahtar = Path(td) / "deneme.key"
        anahtar.write_bytes(os.urandom(32))
        uret(w / "k.elf", agac, anahtar, 3, "10.0.2.2", "kemgu", ramdisk=rd)
    for ad in ("KEMGU.EFI", "KEMGU.KGU", "KEMGU.RD"):
        if not (agac / ad).stat().st_size:
            raise ValueError(f"Boş PXE dosyası {ad}")

    cmd = uefi_komutu(w, "512M") + [
        "-no-reboot", "-nic", "none", "-device", "qemu-xhci,id=x",
        "-drive", f"file={usb[0].disk},format=raw,if=none,id=u,snapshot=on",
        "-device", "usb-storage,bus=x.0,drive=u,bootindex=1"]
    i = cmd.index("-display")
    cmd[i:i+2] = ["-nographic"]
    cmd[cmd.index(f"if=pflash,format=raw,file={w / 'vars.fd'}")] += ",snapshot=on"
    cmd = tarif(w, "x86", ["qemu-system-x86_64", *cmd])[1:]
    with qemu_pty(w, cmd) as (_, qmp, hedef), (w / "x86.jsonl").open("w", encoding="utf-8") as f:
        with SeriKosucu(hedef, f) as kabuk:
            qmp.call("cont")
            acilis = kabuk.bekle(sure=90)
            if acilis.count(b"KEMGU EFI GIRIS") != 1 or b"KABUK_HAZIR\n" not in acilis:
                raise ValueError(f"x86 açılış hatası {acilis[-250:]!r}")
            if b"\nmerhaba\n" not in kabuk.komut("echo merhaba").replace(b"\r\n", b"\n"):
                raise ValueError("x86 kabuk yanıtı eksik")
            # C92-001'in kurulum USB'sinde listeyi ve doğrudan çağrıyı karşılaştır.
            liste = kabuk.komut("yardim").split()
            if not {b"echo", b"masaustu", b"yardim", b"cat"} <= set(liste) or {b"wc", b"bas", b"head", b"kedi"} & set(liste):
                raise ValueError(f"USB yardım listesi {liste}")
            # Kedi ELF'i olmadan da yerleşik cat dosya okur ve yardımını gösterir.
            for satir, beklenen in (("yardim cat", "cat <dosya> içeriği ekrana yazar."),
                                    ("yaz /ram/kur.txt merhaba", ""),
                                    ("cat /ram/kur.txt", "merhaba")):
                veri = kabuk.komut(satir).replace(b"\r\n", b"\n")
                yanit = veri.rpartition(b"> " + satir.encode() + b"\n")[2]
                if yanit != (beklenen + ("\n" if beklenen else "") + "KABUK_HAZIR\n").encode():
                    raise ValueError(f"{satir} yanıtı {veri!r}")
            for satir in ("yardim kedi", "yardim wc", "wc -l /veri/yardim.txt"):
                yanit = kabuk.komut(satir).replace(b"\r\n", b"\n")
                if yanit.count(b"HATA bu imajda yok\n") != 1:
                    raise ValueError(f"USB {satir} {yanit}")
            print("C92-001 USB yardim OK", flush=True)
    print("x86_64 USB KABUK_HAZIR merhaba", flush=True)
    masaustu(w, agac)


def masaustu(w, agac):
    cmd = pxe(w, agac) + ["-no-reboot"]
    cmd[cmd.index("-vga") + 1] = "std"
    gop_kipi(w / "vars.fd", (1024, 768))
    with qemu_pty(w, cmd) as (_, qmp, hedef), (w / "pxe.jsonl").open("w", encoding="utf-8") as f:
        with SeriKosucu(hedef, f) as kabuk:
            qmp.call("cont")
            acilis = kabuk.bekle(sure=150)
            if (acilis.count(b"KEMGU EFI GIRIS") != 1 or b"KEMGU EFI AG IMZA OK" not in acilis
                    or b"RAMDISK ag 67108864 imzali" not in acilis):
                raise ValueError(f"PXE açılış hatası {acilis[-250:]!r}")
            if b"HATA" in kabuk.komut("masaustu ac"):
                raise ValueError("Masaüstü açılamadı")
            kabuk.bekle(b"MASAUSTU HAZIR 1024x768\n", sure=45)
    print("PXE KABUK_HAZIR, MASAUSTU HAZIR 1024x768", flush=True)



if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sakla", action="store_true")
    a = p.parse_args()
    if a.sakla:
        dizin = Path(tempfile.mkdtemp(prefix="kurulum-", dir="build"))
        print(dizin, flush=True)
        from parca208 import birlikte
        # ARM gpt.img, x86 USB ve PXE üretir. Her iki disk snapshot ile açılır.
        birlikte('kurulum_imaj', {'x86': lambda: x86(dizin), 'arm': lambda: arm(dizin)})
    else:
        with tempfile.TemporaryDirectory(prefix="kurulum-", dir="build") as td:
            from goruntu97 import kos as pencere_kesitleri
            pencere_kesitleri(Path(td))
            arm(Path(td))
            x86(Path(td))
            from sorun109 import dene
            dene(Path(td).resolve())
