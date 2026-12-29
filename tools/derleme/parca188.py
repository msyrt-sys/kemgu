"""KEMGU IR'ını LLVM ile işlev kümelerine ayır ve sıra koruyarak bağla."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
from time import perf_counter

from onbellek188 import acik


def bol(ir, d, adet):
    if adet == 1:
        return [ir]
    # Modül adı geçici dizinden ve çağıranın dosya adından bağımsız olsun.
    with ir.open("rb") as girdi:
        subprocess.run(["llvm-split", "-j", str(adet), "-o", d / "p", "-"],
                       stdin=girdi, check=True)
    return [d / f"p{i}" for i in range(adet)]


def nesne(veri, cc, yol, iz=False):
    ek = ["-ftime-report", f"-ftime-trace={yol}.json"] if iz else []
    with Path(str(yol) + ".log").open("wb") as rapor:
        p = subprocess.run(["clang", *cc, *ek, "-c", "-x", "ir", "-", "-o", yol],
                           input=veri, stderr=rapor)
    if p.returncode:
        raise RuntimeError(Path(str(yol) + ".log").read_text(encoding="utf-8", errors="replace"))


def derle(d, ir, cc, bag, adet, isci, thin=False, iz=False, depo=None):
    if iz or not acik():
        depo = None
    bas = perf_counter()
    if thin and "-flto" in cc:
        # Yalnız derleyicinin çok büyük Ayr değerini alan veya döndüren
        # işlevleri. SCCP bunlarda binlerce alanı tekrar tekrar dolaşıyor.
        veri = re.sub(rb"(?m)^(define .*%Ayr .+?)(?: inlinehint)? \{$",
                      rb"\1 noinline optnone {", ir.read_bytes())
        ir = d / "ayr.ll"
        ir.write_bytes(veri)
    if "-ffreestanding" in cc and adet > 1:
        # Parçalar birbirinin malloc gövdesini göremez. LLVM'nin sıfırlı
        # tahsisi çekirdekte bulunmayan libc calloc çağrısına çevirmesini önle.
        veri = re.sub(rb'(?m)^(define .*) \{$', rb'\1 "no-builtin-malloc" "no-builtin-calloc" {', ir.read_bytes())
        ir = d / "ciplak.ll"
        ir.write_bytes(veri)
    parcalar = bol(ir, d, adet)
    bolme = perf_counter() - bas
    tam = "-flto" in cc and adet == 1 and not thin
    if not tam:
        cc = [f for f in cc if f != "-flto"]
    konuk = "-target" in cc
    if thin:
        cc.append("-flto=thin")
    if not tam and "build/kdl_runtime_lto.o" in bag:
        # Tam LTO bit kodu tek arka uçta kalmasın. Hedef niteliği ayıklanmış
        # aynı çalışma zamanını da istenen kipte ayrı nesne olarak derle.
        parcalar.append(Path("build/kdl_runtime_lto.ll"))
        bag = []

    def gorev(i):
        yol = d / f"n{i}.o"
        veri = parcalar[i].read_bytes()

        def uret():
            nesne(veri, cc, yol, iz)

        if depo is None:
            uret()
            return yol, False
        return yol, depo.al(veri, cc, yol, uret)

    with ThreadPoolExecutor(max_workers=isci) as havuz:
        nesneler, isabet = zip(*havuz.map(gorev, range(len(parcalar))))
    ara = perf_counter()
    if konuk:
        ld = ["ld.lld", "-m", "elf_x86_64", f"--threads={isci}"]
        if thin:
            ld += [f"--thinlto-jobs={isci}", "--mllvm=-mattr=-sse,-sse2,-mmx,-x87"]
            if "-ffunction-sections" not in cc:
                ld.append("--export-dynamic")
    else:
        ld = ["clang", "-O2", "-flto"] if tam else ["clang"]
        if thin:
            ld += ["-O2", "-flto=thin", "-fuse-ld=lld", f"-Wl,--threads={isci},--thinlto-jobs={isci}",
                   "-Wl,--lto-O3,--mllvm=-import-instr-limit=300"]
    subprocess.run([*ld, *nesneler, *bag, "-o", d / "program"], check=True)
    return dict(bol=bolme, clang=ara - bas - bolme, bagla=perf_counter() - ara,
                isabet=sum(isabet), derlenen=len(parcalar) - sum(isabet))
