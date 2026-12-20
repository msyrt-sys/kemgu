"""Hedef ABI'de aynı LLVM ürününden Clang sabit çerçeve raporu."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ISLEVLER = ("ml_kem_uret", "ml_kem_kapsulle", "ml_kem_ac",
            "ml_dsa_uret", "ml_dsa_imzala", "ml_dsa_dogrula")


def olc(w, der, mimari):
    with (w/"girdi.ll").open("wb") as f:
        subprocess.run(["build/"+der, "--llvm", "--mimari",
                        "arm64" if mimari == "aarch64" else "x86_64-none", "tests/drivers/ag/pq_hibrit_test.kem"],
                       stdout=f, check=True)
    bayrak = ["clang", "-target", mimari+"-unknown-none", "-ffreestanding", "-nostdlib",
              "-Wno-override-module", "-O2", "-x", "ir", "girdi.ll"]
    if mimari == "x86_64":
        bayrak.append("-mgeneral-regs-only")
    subprocess.run([*bayrak, "-fstack-usage", "-c", "-o", "deney.o"], cwd=w, check=True)
    subprocess.run([*bayrak, "-S", "-emit-llvm", "-o", "eniyili.ll"], cwd=w, check=True)
    boy = {}
    turler = {}
    for satir in (w/"deney.su").read_text(encoding="utf-8").splitlines():
        ad, n, tur = satir.split("\t")
        boy[ad.split(":")[-1]] = int(n)
        turler[ad.split(":")[-1]] = tur
    # Çalışma zamanı, dolaylı çağrı ve kesmeler dışarıda. Yalnız doğrudan
    # görülen kripto çağrılarının eşzamanlı çerçeve toplamını hesapla.
    ag = {}
    for satir in (w/"eniyili.ll").read_text(encoding="utf-8").splitlines():
        if satir.startswith("define "):
            ad = satir.split("@",1)[1].split("(")[0]
            ag[ad] = set()
        if " call " in satir:
            for es in re.findall(r"@((?:drivers|stdlib)\.kripto\.[\w.]+)\(",satir):
                ag[ad].add(es)

    def toplam(ad):
        return boy[ad] + max((toplam(x) for x in ag[ad] if x in boy), default=0)

    for f in ISLEVLER:
        ad, = [x for x in boy if x.endswith("."+f)]
        print(der, mimari, f, boy[ad], toplam(ad), turler[ad])


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        for der in ("kemgu", "codegen"):
            for mimari in ("x86_64", "aarch64"):
                olc(Path(td), der, mimari)
