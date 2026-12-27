"""Telefon paketi: çekirdek, ilk disk, baslat.sh, OKU.md, SURUM ve SHA256SUMS. Aynı kaynaktan aynı baytlar çıkar."""
import gzip
from hashlib import sha256
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from kurulum77 import arm_disk

KAYNAK = Path(__file__).resolve().parent
KOK = "kemgu-telefon"


def git(*ek):
    return subprocess.run(["git", *ek], check=True, capture_output=True, text=True).stdout.strip()


def sikistir(veri):
    # Dosya adı ve saat başlığa girmez.
    b = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=b, mode="wb", compresslevel=9, mtime=0) as g:
        g.write(veri)
    return b.getvalue()


def ilk_disk():
    with TemporaryDirectory(dir="build", prefix="tp-") as td:
        w = Path(td).resolve()
        hedef = w / "ilk.qcow2"
        subprocess.run(["qemu-img", "convert", "-c", "-O", "qcow2", arm_disk(w), hedef], check=True)
        return hedef.read_bytes()


def paketle(hedef):
    if not shutil.which("qemu-img"):
        raise SystemExit("qemu-img yok: telefon paketi üretilemedi")
    # Derlenen ağaç commit'ten farklıysa damga bunu saklamaz.
    surum = git("rev-parse", "HEAD") + ("+degisik" if git("status", "--porcelain", "--untracked-files=no") else "")
    saat = int(git("log", "-1", "--format=%ct"))
    icerik = {
        "OKU.md": (KAYNAK / "OKU.md").read_bytes(),
        "SURUM": surum.encode() + b"\n",
        "baslat.sh": (KAYNAK / "baslat.sh").read_bytes(),
        "ilk-disk.qcow2": ilk_disk(),
        "kem_os.img.gz": sikistir(Path("build/kem_os.img").read_bytes()),
    }
    icerik["SHA256SUMS"] = "".join(f"{sha256(v).hexdigest()}  {ad}\n" for ad, v in icerik.items()).encode()
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w", format=tarfile.USTAR_FORMAT) as t:
        for ad, veri in icerik.items():
            k = tarfile.TarInfo(f"{KOK}/{ad}")
            k.size, k.mtime, k.mode = len(veri), saat, 0o755 if ad == "baslat.sh" else 0o644
            t.addfile(k, io.BytesIO(veri))
    paket = sikistir(b.getvalue())
    hedef.parent.mkdir(parents=True, exist_ok=True)
    ara = hedef.with_name(hedef.name + ".yeni")
    ara.write_bytes(paket)
    ara.replace(hedef)
    print(f"{hedef}: {len(paket)} bayt, sürüm {surum}", flush=True)
    for ad, veri in icerik.items():
        print(f"  {ad} {len(veri)}")
    print(f"SHA256 {sha256(paket).hexdigest()}", flush=True)
    return paket


if __name__ == "__main__":
    paketle(Path(sys.argv[1]))
