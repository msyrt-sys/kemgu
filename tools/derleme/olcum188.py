"""Linux ve clang 18 ile kaynaktan ikiliye ölçüm. Depo kökünden çalıştırılır."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import perf_counter

sys.path.insert(0, "tests/qemu")
import surec_elf

X86 = ["-target", "x86_64-unknown-none", "-ffreestanding", "-nostdlib",
       "-mgeneral-regs-only", "-O2", "-Wno-override-module"]
NESNELER = [f"build/bm_x86_{ad}.o" for ad in ("start", "kesme", "gorev", "uart", "yazdir", "panik")]
ADLAR = ("yuz", "masa", "kabuk", "derleyici")


def yuz():
    # 32 işlev × 3 satır + 4 satırlık ana işlev. Her işlev sonrakini besler.
    kod = "".join(f"işlev ekle{i}(x: tam32) -> tam32 {{\n    ver x+{i};\n}}\n" for i in range(32))
    ifade = "0"
    for i in range(32):
        ifade = f"ekle{i}({ifade})"
    return kod + f"işlev main() -> tam32 {{\n    yazdir_tam({ifade});\n    ver 0;\n}}\n"


def hazirla(d, ad):
    if ad == "derleyici":
        return Path("selfhost/codegen.kem"), ["--tahliye"], ["-O2", "-flto"], ["build/kdl_runtime_lto.o"]
    if ad == "yuz":
        p = d / "yuz.kem"
        p.write_text(yuz(), encoding="utf-8", newline="")
        return p, [], ["-O2"], ["build/kdl_runtime.o"]
    mim = ["--mimari", "x86_64-none"]
    if ad == "masa":
        p = d / "masa.kem"
        yollar = [*surec_elf.ORTAK, surec_elf.KEMGU_TUTAMAC_RT,
                  "runtime/kullanici/ortak/kem_dosya_parca.kem",
                  "runtime/kullanici/x86_64/parcalar/masaustu.kem", "test/kullanici/masaustu.kem"]
        p.write_bytes(b"\n".join(Path(y).read_bytes() for y in yollar))
        return p, mim, [*X86[:2], *surec_elf.IR_BAYRAKLARI], [
            *surec_elf.LD_BAYRAKLARI, "-T", surec_elf.BAGLAYICI]
    s = Path("test/bm_x86_uefi_harness.sh").read_text(encoding="utf-8")
    rt = re.search(r'^RT="([^"]+)"', s, re.M)[1].split()
    rt.append("runtime/kem_tahliye.kem")
    rt.extend(re.search(r'kem_os_x86_kabuk.kem\) RT="\$RT (.+?)"', s)[1].split())
    p = d / "comb.kem"
    p.write_bytes(b"".join(Path(y).read_bytes() for y in [*rt, "test/ornekler/kem_os_x86_kabuk.kem"]))
    subprocess.run([sys.executable, "test/x86_heap_bagla.py", p], check=True)
    return p, ["--tahliye", *mim], X86, ["-T", "linker/bare-metal-uefi-x86_64.ld", *NESNELER]


def kaynak_ir(d, kaynak, ek):
    ir = d / "girdi.ll"
    with ir.open("wb") as cikti:
        subprocess.run(["build/kemgu", "--llvm", *ek, kaynak], stdout=cikti, check=True)
    if "--mimari" in ek:
        # Çıplak çalışma zamanı tanımlarıyla çakışan bildirimleri ayıkla.
        veri = ir.read_bytes()
        tanim = set(re.findall(rb"^define .*?(@[\w.]+)\(", veri, re.M))
        ir.write_bytes(re.sub(rb"^declare .*?(@[\w.]+)\(.*\n",
                              lambda m: b"" if m[1] in tanim else m[0], veri, flags=re.M))
    if not ir.stat().st_size:
        raise ValueError("Boş IR")
    return ir


def iz_oku(yol):
    olay = json.loads(yol.read_bytes())["traceEvents"]
    sure = {x["name"]: x["dur"] / 1e6 for x in olay if x["name"].startswith("Total ")}
    # Clang, IR okumasını Backend öncesinde yapıyor. Bu fark kurulumu da içerir.
    return dict(oku=sure["Total ExecuteCompiler"] - sure["Total Backend"],
                eniyile=sure["Total Optimizer"], kod=sure.get("Total CodeGenPasses", 0))


def tek(d, ir, cc, bag):
    nesne = d / "tek.o"
    iz = d / "tek.json"
    with (d / "sure.txt").open("wb") as rapor:
        subprocess.run(["clang", *cc, "-ftime-report", f"-ftime-trace={iz}", "-c", "-x", "ir",
                        ir, "-o", nesne], stderr=rapor, check=True)
    bas = perf_counter()
    ld = ["ld.lld", "-m", "elf_x86_64"] if "-target" in cc else ["clang", *cc]
    subprocess.run([*ld, nesne, *bag, "-o", d / "program"], check=True)
    return dict(bagla=perf_counter() - bas, **iz_oku(iz))


def ana():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ad", choices=ADLAR)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir="build", prefix="olc188-") as tmp:
        d = Path(tmp)
        kaynak, ek, cc, bag = hazirla(d, a.ad)
        bas = perf_counter()
        ir = kaynak_ir(d, kaynak, ek)
        on = perf_counter() - bas
        sonuc = tek(d, ir, cc, bag)
        toplam = perf_counter() - bas
        if a.ad == "masa":
            surec_elf.denetle(d / "program")
        if a.ad == "yuz" and subprocess.check_output([d / "program"]).strip() != str(sum(range(32))).encode():
            raise ValueError("100 satırlık program yanlış sonuç verdi")
        import resource
        print(json.dumps(dict(ad=a.ad, on=on, toplam=toplam, **sonuc,
                              tepe_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)))


if __name__ == "__main__":
    ana()
