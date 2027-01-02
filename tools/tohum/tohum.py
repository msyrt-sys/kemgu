"""Temiz ağaçta hedefe özgü başlangıç IR'ı ve sabit nokta provası."""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import time

HEDEFLER = ("aarch64-unknown-linux-gnu", "x86_64-pc-linux-gnu", "x86_64-pc-windows-gnu")
GIRDILER = ("selfhost/codegen.kem", "selfhost/konak.kem.in", "runtime/kdl_runtime.c",
            "runtime/kdl_bolge.h", "runtime/kdl_bolge.c", "runtime/kdl_dizi.inc")


def konak():
    arm = platform.machine().lower() in ("aarch64", "arm64")
    if os.name == "nt":
        return "aarch64-pc-windows-gnu" if arm else HEDEFLER[2]
    if platform.system() == "Darwin":
        return "arm64-apple-darwin" if arm else "x86_64-apple-darwin"
    return HEDEFLER[0] if arm else HEDEFLER[1]


def temiz_agac(kok, hedef):
    # Yalnız indeksin izlediği altı girdi. Çalışma kopyasındaki üretilmiş
    # konak modülü, nesneler ve src dizini bu ağaçta hiç bulunmaz.
    for ad in GIRDILER:
        p = kok / ad
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(subprocess.check_output(["git", "show", ":" + ad]))
    mimari = "x86_64" if hedef.startswith("x86_64-") else "arm64"
    metin = (kok / "selfhost/konak.kem.in").read_text(encoding="utf-8")
    metin = metin.replace("@ARCH@", mimari).replace("@TRIPLE@", hedef)
    (kok / "selfhost/konak.kem").write_bytes(metin.encode("utf-8"))
    if (kok / "src").exists():
        raise ValueError("temiz ağaçta src var")


def uclu(ir, hedef):
    satirlar = [s for s in ir.splitlines() if s.startswith(b"target triple")]
    if satirlar != [f'target triple = "{hedef}"'.encode()]:
        raise ValueError(f"üçlü uyuşmuyor: {hedef}, {satirlar!r}")


def bagla(kok, ir):
    exe = ir.with_suffix(".exe")
    subprocess.run(["clang", "-std=c11", "-O0", ir.name, "runtime/kdl_runtime.c",
                    "-o", exe.name], cwd=kok, check=True, timeout=90)
    return exe.resolve()


def derle(kok, ikili, ad):
    p = kok / (ad + ".ll")
    with p.open("wb") as cikti:
        subprocess.run([ikili, "--llvm", "--tahliye", "selfhost/codegen.kem"],
                       cwd=kok, stdout=cikti, check=True, timeout=90)
    return p


def karma(veri):
    return hashlib.sha256(veri).hexdigest()


def uret(kok, ikili, hedef, cikti):
    temiz_agac(kok, hedef)
    # Yabancı hedefte önce o konak sabitlerini taşıyan yerli bir derleyici
    # kurulur. Böylece hem üçlü hem gömülü varsayılan aynı hedeften gelir.
    if hedef != konak():
        ara = derle(kok, ikili, "ara")
        uclu(ara.read_bytes(), konak())
        ikili = bagla(kok, ara)
    ir = derle(kok, ikili, "tohum")
    veri = ir.read_bytes()
    uclu(veri, hedef)
    if hedef != konak():
        if shutil.which("opt"):
            subprocess.run(["opt", "-passes=verify", "-disable-output", ir], check=True)
            print("opt doğruladı", hedef)
        else:
            print("ATLANDI (opt yok): tohum IR doğrulaması", hedef)
    cikti.mkdir(parents=True, exist_ok=True)
    yol = cikti / f"codegen.{hedef}.ll"
    yol.write_bytes(veri)
    print(f'{yol} {karma(veri)} ham={len(veri)} gzip={len(gzip.compress(veri, mtime=0))}')
    return yol, karma(veri)


def dogrula(kok, yol, beklenen, eski=False):
    """`eski`: tohum güncel kaynaktan önce üretilmiş olabilir; üretim kuralı değiştiyse aşama 1 (eski üretici) aşama 2'den
    doğal olarak ayrılır, sabit nokta aşama 2 = aşama 3'tür. Güncel kaynağın kendi tohumunda aşama 1 = 2 aranır."""
    veri = yol.read_bytes()
    if karma(veri) != beklenen:
        raise ValueError("tohum karması farklı")
    uclu(veri, konak())
    temiz_agac(kok, konak())
    kopya = kok / "tohum.ll"
    kopya.write_bytes(veri)
    bir = derle(kok, bagla(kok, kopya), "asama1")
    iki = derle(kok, bagla(kok, bir), "asama2")
    ilk = bir.read_bytes()
    if eski and ilk != iki.read_bytes():
        print("aşama 1 ≠ 2: tohum eski üretim kuralıyla; aşama 3 aranıyor")
        ilk = iki.read_bytes()
        iki = derle(kok, bagla(kok, iki), "asama3")
    if ilk != iki.read_bytes():
        raise ValueError("son iki aşamanın IR'ı farklı")
    uclu(ilk, konak())
    print(f"Sabit nokta GEÇTİ: src yok, {len(ilk)} bayt, {karma(ilk)}")


def depo():
    """Depodaki üç tohum: karma + üçlü; konağınki için `src` olmadan güncel kaynağı derleyip sabit noktaya ulaşma."""
    kayit = dict(reversed(s.split()) for s in Path("tohum/SHA256").read_text(encoding="utf-8").splitlines()
                 if s.strip() and not s.startswith("#"))
    if set(kayit) != {f"codegen.{h}.ll" for h in HEDEFLER}:
        raise ValueError(f"tohum listesi eksik/fazla: {sorted(kayit)}")
    for hedef in HEDEFLER:
        veri = gzip.decompress(Path(f"tohum/codegen.{hedef}.ll.gz").read_bytes())
        if karma(veri) != kayit[f"codegen.{hedef}.ll"]:
            raise ValueError(f"tohum karması farklı: {hedef}")
        uclu(veri, hedef)
        if hedef == konak():
            with gecici() as td, gecici() as temiz:
                yol = Path(td) / "tohum.ll"
                yol.write_bytes(veri)
                dogrula(Path(temiz), yol, karma(veri), eski=True)
    print("Depo tohumları GEÇTİ:", ", ".join(HEDEFLER))


def gecici():
    return tempfile.TemporaryDirectory(dir="build", prefix="tohum79-")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    kip = p.add_subparsers(dest="kip", required=True)
    u = kip.add_parser("uret")
    u.add_argument("--konak", action="store_true")
    u.add_argument("--cikti", type=Path, default=Path("build/tohum"))
    u.add_argument("--derleyici", type=Path, default=Path("build/codegen" + (".exe" if os.name == "nt" else "")))
    d = kip.add_parser("dogrula")
    d.add_argument("tohum", type=Path)
    d.add_argument("karma")
    kip.add_parser("prova")
    kip.add_parser("depo")
    a = p.parse_args()
    Path("build").mkdir(exist_ok=True)
    basla = time.monotonic()
    if a.kip == "dogrula":
        with gecici() as td:
            dogrula(Path(td), a.tohum, a.karma)
    elif a.kip == "depo":
        depo()
    elif a.kip == "uret":
        for hedef in ((konak(),) if a.konak else HEDEFLER):
            with gecici() as td:
                uret(Path(td), a.derleyici.resolve(), hedef, a.cikti)
    else:
        if not shutil.which("clang") or not shutil.which("git"):
            print("ATLANDI (clang veya git yok): tohum provası")
            return
        with gecici() as td, gecici() as temiz:
            ikili = Path("build/codegen" + (".exe" if os.name == "nt" else ""))
            yol, beklenen = uret(Path(td), ikili.resolve(), konak(), Path(td))
            dogrula(Path(temiz), yol, beklenen)
    print(f"Süre {time.monotonic()-basla:.2f} sn")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as hata:
        raise SystemExit(str(hata))
