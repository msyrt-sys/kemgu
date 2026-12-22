"""ARM64 RAMFB masaüstünde WFI ve zamanlayıcı ilerlemesini gözle."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from time import monotonic

from ag_arm_derle import derle, efi_elf
from dalga12_imaj import DATA, ESP, gpt
from dalga51_yuva import kayit
from arm_kabuk_parite import ISTEM
from masa_ozet import arm_hazir
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, gozle
from dalga43_arm import EK, piksel_kahini, tus
from dalga51_bos import cpu_saniye
from fat_yazici import bolum, bolumden_oku
from qemu_arm import kos as qemu_kos
from smp_kahin import sayac, semboller
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi


AYARLAR = {"ayarlar": {"sistem.cfg": b"ekran=1024x768\n"}}
FIRMWARE = Path("/usr/share/qemu-efi-aarch64/QEMU_EFI.fd")


def wfi_adresleri(elf):
    asm = subprocess.check_output(["llvm-objdump", "--disassemble-symbols=av_masa_yurut", elf], text=True)
    adresler = [int(a, 16) for a in re.findall(r"^\s*([0-9a-f]+):.*\bwfi\b", asm, re.M)]
    return {an for a in adresler for an in (a, a+4)}


def dene(w, imaj, sure, bekle_wfi):
    elf = imaj.with_suffix(".elf")
    wfi = wfi_adresleri(elf)
    sim = semboller(elf)
    with kabuk_ac(w, imaj, True, ek=EK, dosyalar=AYARLAR) as (c, q, _):
        c.yaz(b"baslat masaustu ayarlar\n")
        arm_hazir(c)
        _, hucre = piksel_kahini(w, c, q)
        hucre(104, 92, "Yazı 1", arka=0x285482)
        uyku, ornekler = 0, 0

        def ornekle():
            nonlocal uyku, ornekler
            r = q.call("human-monitor-command", {"command-line": "info registers"})
            pc, = re.findall(r"\bPC\s*=\s*([0-9a-fA-F]+)", r)
            uyku += int(int(pc, 16) in wfi)
            ornekler += 1

        bas = monotonic()
        cpu = cpu_saniye(c.surec.pid)
        tik = sayac(q, w, sim["kem_tik"])
        gozle("ARM64 masaüstü boşta", sure, ornekle, surec=c.surec, aralik=0.317)
        gecen = monotonic() - bas
        hz = (sayac(q, w, sim["kem_tik"])-tik) / gecen
        olcum = dict(wfi=uyku, ornek=ornekler, konak=round(100*(cpu_saniye(c.surec.pid)-cpu)/gecen, 2),
                     tik_hz=round(hz, 2))
        print(json.dumps(olcum), flush=True)
        assert 60 <= hz <= 130, olcum
        if bekle_wfi:
            assert uyku * 2 >= ornekler, olcum
        tus(q, "esc")
        c.bekle(ISTEM)
        c.komut("echo arm-uyandi", b"arm-uyandi\n")


def efi_cakisma_dene(w, disk):
    kopya = w / "128m.img"
    shutil.copyfile(disk, kopya)
    seri = w / "128m.seri"
    qemu_kos(["-display", "none", "-nic", "none", "-bios", str(FIRMWARE),
              "-machine", "acpi=off", "-m", "128M", "-device", "ramfb",
              "-global", "virtio-mmio.force-legacy=false",
              "-drive", f"file={kopya},format=raw,if=none,id=d0",
              "-device", "virtio-blk-device,drive=d0", *EK],
             seri, "EFI HATA ARM AllocateAddress", 30)
    kayit = seri.read_bytes()
    assert b"KEMGU EFI ESP B IMI" in kayit and ISTEM not in kayit, kayit[-1600:]
    desen = rb"MAP tur ([\da-f]+)\r?\nMAP bas ([\da-f]+)\r?\nMAP son ([\da-f]+)"
    alanlar = [tuple(int(x, 16) for x in m) for m in re.findall(desen, kayit)]
    firmware = [(tur, bas, son) for tur, bas, son in alanlar if tur in (5, 6)]
    assert firmware, alanlar
    assert bolum(kopya) == bolum(disk), "Başarısız tahsis sağlam B yuvasını değiştirdi"
    araliklar = [(tur, hex(bas), hex(son)) for tur, bas, son in firmware]
    print("ARM EFI 128 MiB Runtime Services", araliklar, flush=True)


def yuva_dene(w, elf, efi, saglam, *, bellek="128M", eski_yerlesim=False):
    w.mkdir()
    cekirdek = elf.read_bytes()
    aday = cekirdek if saglam else b"\x00" + cekirdek[1:]
    a = kayit(1, len(cekirdek), 0, 2)
    esp_gpt = w / "esp-gpt.img"
    hazirla_uefi(esp_gpt, efi, elf, tani=True, tani_ayar=b"cekirdek_yuvasi=otomatik\n",
                 esp_yuvalar=((cekirdek, a), (aday, kayit(2, len(aday), 2, 1))))
    esp, veri, disk = (w / ad for ad in ("esp.fat", "veri.fat", "disk.img"))
    esp.write_bytes(bolum(esp_gpt))
    dosyali_fat(veri, AYARLAR)
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])

    def ac(no, izler, masaustu, kalan, durum):
        with kabuk_ac(w / f"acilis{no}", elf, True, disk=disk, ek=(*EK, "-m", bellek),
                      firmware=FIRMWARE) as (c, q, _):
            acilis = c.seri.read_bytes()
            assert all(s in acilis for s in izler), acilis[-1800:]
            if masaustu:
                c.yaz(b"baslat masaustu ayarlar\n")
                bekle("ARM yuva sağlığı", c.seri.read_bytes,
                      lambda b: b"ARM EFI ESP SAGLIKLI 2\n" in b, surec=c.surec)
                _, hucre = piksel_kahini(c.seri.parent, c, q)
                hucre(104, 92, "Yazı 1", arka=0x285482)
            else:
                c.komut("echo arm-yuva", b"arm-yuva\n")
                assert b"ARM EFI ESP SAGLIKLI" not in c.seri.read_bytes()
        ham = bolum(disk)
        assert bolumden_oku(ham, "/EFI/KEMGU/YUVA-A.DAT") == a
        assert bolumden_oku(ham, "/EFI/KEMGU/YUVA-B.DAT") == kayit(2, len(aday), kalan, durum)
        assert bolumden_oku(ham, "/EFI/KEMGU/KERN-A.ELF") == cekirdek
        assert bolumden_oku(ham, "/EFI/KEMGU/KERN-B.ELF") == aday
        esp.write_bytes(ham)
        subprocess.run(["fsck.fat", "-n", esp], check=True, stdout=subprocess.DEVNULL)

    b_iz = b"KEMGU EFI ESP B IMI"
    a_iz = b"KEMGU EFI ESP A IMI"
    deneme = b"KEMGU EFI ESP B DENEME"
    if saglam:
        ac(1, (deneme, b_iz), True, 0, 2)
        ac(2, (b_iz,), False, 0, 2)
        assert deneme not in (w / "acilis2/seri").read_bytes()
        if eski_yerlesim:
            efi_cakisma_dene(w, disk)
    else:
        ac(1, (deneme, b"KEMGU EFI ESP ELF HATA", a_iz), False, 1, 1)
        ac(2, (deneme, b"KEMGU EFI ESP ELF HATA", a_iz), False, 0, 1)
        ac(3, (b"KEMGU EFI ESP GERI DONUS", a_iz), False, 0, 3)
    print("ARM EFI", "kalıcı B" if saglam else "iki deneme ve A'ya geri dönüş", flush=True)


def efi_stub_derle(kok):
    efi = kok / "BOOTAA64.EFI"
    obj = kok / "stub.obj"
    subprocess.run(["clang", "--target=aarch64-unknown-windows", "-ffreestanding",
                    "-fno-stack-protector", "-fno-builtin", "-Wall", "-Wextra", "-Werror",
                    "-Wno-unused-function", "-O2", "-c",
                    "boot/efi/stub.c", "-o", obj], check=True)
    subprocess.run(["lld-link", "-subsystem:efi_application", "-entry:efi_main", "-nodefaultlib",
                    f"-out:{efi}", obj], check=True)
    return efi


def takim(kok, efi_128=False):
    assert FIRMWARE.is_file(), FIRMWARE
    efi = efi_stub_derle(kok)
    for ad in ("kemgu", "codegen"):
        w = kok / ad
        imaj = derle(w, Path("build") / ad, Path("build/kem_os_comb.kem"))
        print("ARM derleyici", ad, flush=True)
        dene(w / "wfi", imaj, 8, True)
        elf = efi_elf(w)
        yuva_dene(w / "bozuk", elf, efi, False)
        yuva_dene(w / "saglam", elf, efi, True)
        if efi_128:
            yuva_dene(w / "eski", imaj.with_suffix(".elf"), efi, True,
                      bellek="256M", eski_yerlesim=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("imaj", type=Path, nargs="?")
    p.add_argument("--sure", type=float, default=8)
    p.add_argument("--taban", action="store_true")
    p.add_argument("--efi-128", action="store_true",
                   help="128 MiB EDK2'de eski ELF yerleşiminin çakışmasını da denetle")
    a = p.parse_args()
    if a.imaj and a.efi_128:
        p.error("--efi-128 iki derleyicili EFI takımında kullanılır")
    if a.imaj:
        dene(a.dizin.resolve(), a.imaj.resolve(), a.sure, not a.taban)
    else:
        a.dizin.mkdir(parents=True, exist_ok=True)
        takim(Path(tempfile.mkdtemp(prefix="arm-", dir=a.dizin)).resolve(), efi_128=a.efi_128)
