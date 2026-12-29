"""KEMGU IR'ını LLVM ile işlev kümelerine ayır ve sıra koruyarak bağla."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
from time import perf_counter

from onbellek188 import Onbellek, acik, anahtar, kilit_al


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


def ince_bagla(d, ld, girdiler, cc, depo, konuk):
    # LLD, içe aldığı işlevler ve bağımlılıklar dahil kendi anahtarını
    # hesaplar. Yalnız doğrulanmış kayıtları özel bağlama dizinine koy.
    arka = Onbellek(depo.kok / "lld", sinir=64 << 20, adet=128)
    surum = subprocess.check_output(["ld.lld", "--version"])
    onek = anahtar(surum, [cc, ld], depo.arac) + "-"
    gecici = d / "lld"
    gecici.mkdir()
    with kilit_al(arka.kok / "yayin"):
        for yol in arka.kok.glob(onek + "llvmcache-*.nesne"):
            veri = arka.oku(yol)
            if veri:
                (gecici / yol.stem[len(onek):]).write_bytes(veri)
    once = set(gecici.iterdir())
    ek = ["--thinlto-cache-dir=" + str(gecici)]
    if not konuk:
        ek.insert(0, "-Xlinker")
    subprocess.run([*ld, *ek, *girdiler], check=True)
    yeni = set(gecici.glob("llvmcache-*")) - once
    for yol in sorted(yeni):
        arka.kaydet(arka.kok / (onek + yol.name + ".nesne"), yol.read_bytes())
    return len(yeni)


def derle(d, ir, cc, bag, adet, isci, thin=False, iz=False, depo=None):
    if iz or not acik():
        depo = None
    bas = perf_counter()
    derleyici = "-flto" in cc
    if thin and derleyici:
        # Yalnız derleyicinin çok büyük Ayr değerini alan veya döndüren
        # işlevleri. SCCP bunlarda binlerce alanı tekrar tekrar dolaşıyor.
        veri = re.sub(rb"(?m)^(define .*%Ayr .+?)(?: inlinehint)? \{$",
                      rb"\1 noinline optnone {", ir.read_bytes())
        ir = d / "ayr.ll"
        ir.write_bytes(veri)
    if "-ffreestanding" in cc and (adet > 1 or thin):
        # Parçalar birbirinin malloc gövdesini göremez. LLVM'nin sıfırlı
        # tahsisi çekirdekte bulunmayan libc calloc çağrısına çevirmesini önle.
        veri = re.sub(rb'(?m)^(define .*) \{$', rb'\1 "no-builtin-malloc" "no-builtin-calloc" {', ir.read_bytes())
        ir = d / "ciplak.ll"
        ir.write_bytes(veri)
    parcalar = bol(ir, d, adet)
    bolme = perf_counter() - bas
    tam = derleyici and adet == 1 and not thin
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
            ld += ["-O2", "-flto=thin", "-fuse-ld=lld", f"-Wl,--threads={isci},--thinlto-jobs={isci}"]
            if derleyici:
                # Çalışma zamanı ve küçük yardımcıların içe alınmasını kolaylaştır.
                ld.append("-Wl,--lto-O3,--mllvm=-import-instr-limit=600,--mllvm=-inline-threshold=400")
    girdiler = [*nesneler, *bag, "-o", d / "program"]
    yeni = None
    if thin and depo is not None:
        yeni = ince_bagla(d, ld, girdiler, cc, depo, konuk)
    else:
        subprocess.run([*ld, *girdiler], check=True)
    return dict(bol=bolme, clang=ara - bas - bolme, bagla=perf_counter() - ara,
                isabet=sum(isabet), lld_yeni=yeni, derlenen=len(parcalar) - sum(isabet))
