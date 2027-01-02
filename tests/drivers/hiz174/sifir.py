"""Çıkan x86 kodunu kirli sayfalarda çalıştır, yazma adımlarını konuktan al."""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def oku(p):
    return Path(p).read_text(encoding="utf-8")


def islev(s, ad):
    i = s.index("çıplak işlev " + ad + "(")
    return s[i:s.index("\n}", i) + 2] + "\n"


def sifir(konuk):
    d = Path(__file__).parent
    x = Path("runtime/mimari/x86_64")
    s = oku(x / "kem_surec_hw.kem")
    assert s.index('ver hata("surec fiziksel adres siniri")') < s.index(
        "kxs_bellek_sifirla(taban+12288,adet-3)") < s.index("eğer değil kxs_yigin(")
    kod = islev(s, "kxs_bellek_sifirla")
    if "memset(" in kod:
        kod = islev(oku("runtime/kem_heap.kem"), "memset") + kod
    else:
        kod = islev(oku(x / "kem_bellek_harita.kem"), "uefi_sayfa_sifirla") + kod
    with tempfile.TemporaryDirectory(dir="build", prefix="s174_") as yer:
        w = Path(yer)
        p = w / "deney.kem"
        p.write_text(kod, encoding="utf-8")
        ir = subprocess.check_output(["build/kemgu", "--llvm", "--mimari", "x86_64-none", p])
        cc = ["clang", "-target", "x86_64-unknown-none"]
        asm = subprocess.check_output(cc + ["-O2", "-ffreestanding", "-mgeneral-regs-only",
                                            "-Wno-override-module", "-S", "-x", "ir", "-", "-o", "-"],
                                      input=ir).decode()
        if not konuk:
            # Konak kapısında derlenmiş komutu ve tekrar sayısının kaynağını denetle.
            assert re.search(r"\brep\s+stosq\b", asm) and "cld" in asm
            assert "sozcuk: tam64=(adet olarak tam64)*512;" in kod
            assert 'girdi("r",sozcuk)' in kod and 'bozulan("~{memory}")' in kod
            print("x86 rep stosq", 3594 * 512)
            return
        # R10 yalnız deney sayacı. Derleyici onu kullanırsa sessizce ezme.
        assert "%r10" not in asm
        asm = re.sub(r"(?m)^(\s*movb\s+%[^,]+,.*\(.*)$", r"\tincq %r10\n\1", asm)
        asm = re.sub(r"(?m)^(\s*rep\s+stosq.*)$", r"\taddq %rcx,%r10\n\1", asm)
        assert "%r10" in asm
        if not all(shutil.which(a) for a in ("qemu-system-x86_64", "ld.lld")):
            print("ATLANDI (x86 QEMU veya ld.lld yok): hiz174 sifir")
            return
        subprocess.run(cc + ["-c", d / "sifir.S", "-o", w / "bas.o"], check=True)
        subprocess.run(cc + ["-c", "-x", "assembler", "-", "-o", w / "sil.o"], input=asm.encode(), check=True)
        subprocess.run(["ld.lld", "-T", d / "sifir.ld", "--oformat=binary", "-o", w / "deney.bin",
                        w / "bas.o", w / "sil.o"], check=True)
        r = subprocess.run(["qemu-system-x86_64", "-accel", "tcg", "-display", "none", "-nodefaults",
                            "-no-reboot", "-m", "32", "-device", "isa-debug-exit,iobase=0xf4,iosize=1",
                            "-debugcon", "stdio", "-bios", w / "deney.bin"], stdout=subprocess.PIPE, timeout=20)
        assert r.returncode == 3 and len(r.stdout) == 4, r
        say = int.from_bytes(r.stdout, "little")
        print("x86 sıfırlama", say, flush=True)
        assert say == 3594 * 512


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--konuk", action="store_true")
    sifir(parser.parse_args().konuk)
