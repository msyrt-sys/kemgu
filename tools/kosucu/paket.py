"""Git commit'ini ve çalışma ağacı farklarını doğrulanabilir bir pakete koyar."""
import argparse
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import tarfile
from tempfile import TemporaryDirectory


def git(kok, *args):
    komut = ["git", "-c", "core.quotePath=true", "-c", "color.ui=false", *map(str, args)]
    return subprocess.check_output(komut, cwd=kok)


def sha(yol):
    with yol.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def durum(kok):
    commit = git(kok, "rev-parse", "--verify", "HEAD").decode("ascii").strip()
    fark = git(kok, "diff", "--binary", "--full-index", "--no-ext-diff", "--no-renames", "HEAD", "--")
    yeni = sorted(os.fsdecode(s) for s in git(kok, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0") if s)
    ozet = sha256(fark)
    for ad in yeni:
        yol = kok / ad
        kip = yol.lstat().st_mode
        ozet.update(os.fsencode(ad) + b"\0" + oct(stat.S_IMODE(kip) & 0o111).encode() + b"\0")
        if stat.S_ISLNK(kip):
            ozet.update(b"link\0" + os.fsencode(yol.readlink()))
        elif stat.S_ISREG(kip):
            ozet.update(sha(yol).encode())
        else:
            raise ValueError(f"eşitlenemeyen dosya türü: {ad}")
        ozet.update(b"\0")
    return {"commit": commit, "kirli": bool(fark or yeni), "agac": ozet.hexdigest()}, fark, yeni


def yap(kok, arsiv):
    bilgi, fark, yeni = durum(kok)
    with TemporaryDirectory(dir=arsiv.parent) as gecici:
        klasor = Path(gecici)
        git(kok, "bundle", "create", "--quiet", klasor / "agac.bundle", "HEAD")
        (klasor / "fark.patch").write_bytes(fark)
        with tarfile.open(klasor / "yeni.tar", "w") as tar:
            for ad in yeni:
                tar.add(kok / ad, arcname=ad, recursive=False)
        if durum(kok)[0] != bilgi:
            raise ValueError("eşitleme sırasında yerel kaynak ağacı değişti")
        with tarfile.open(arsiv, "w") as tar:
            for ad in ("agac.bundle", "fark.patch", "yeni.tar"):
                tar.add(klasor / ad, arcname=ad)
    return bilgi


def ac(arsiv, hedef, beklenen_sha, bilgi):
    if sha(arsiv) != beklenen_sha:
        raise ValueError("eşitleme paketi SHA-256 uyuşmuyor")
    with TemporaryDirectory(dir=hedef.parent) as gecici:
        parcalar = Path(gecici)
        with tarfile.open(arsiv) as tar:
            if sorted(tar.getnames()) != ["agac.bundle", "fark.patch", "yeni.tar"]:
                raise ValueError("eşitleme paketi üye kümesi bozuk")
            tar.extractall(parcalar, filter="data")
        hedef.mkdir()
        git(hedef, "init", "--quiet")
        git(hedef, "fetch", "--quiet", parcalar / "agac.bundle", "HEAD")
        git(hedef, "-c", "core.autocrlf=false", "checkout", "--quiet", "--detach", "FETCH_HEAD")
        git(hedef, "config", "core.autocrlf", "false")
        if (parcalar / "fark.patch").stat().st_size:
            git(hedef, "apply", "--binary", "--whitespace=nowarn", parcalar / "fark.patch")
        with tarfile.open(parcalar / "yeni.tar") as tar:
            tar.extractall(hedef, filter="data")
    dogrula(hedef, bilgi)


def dogrula(hedef, bilgi):
    gercek = durum(hedef)[0]
    if gercek["commit"] != bilgi["commit"]:
        raise ValueError(f"farklı commit: beklenen {bilgi['commit']}, alınan {gercek['commit']}")
    if gercek != bilgi:
        raise ValueError("eşitlenen çalışma ağacı beklenen Git farkıyla uyuşmuyor")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arsiv", type=Path)
    p.add_argument("hedef", type=Path)
    p.add_argument("sha")
    p.add_argument("bilgi", type=json.loads)
    a = p.parse_args()
    try:
        ac(a.arsiv, a.hedef, a.sha, a.bilgi)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as hata:
        p.exit(1, f"Eşitleme kırmızı: {hata}\n")


if __name__ == "__main__":
    main()
