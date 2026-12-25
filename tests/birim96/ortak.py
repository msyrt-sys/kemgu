"""Tüm derleyici ve araç çağrıları çalıştıkları özel proje dizinine göre yapılır."""
import os
from pathlib import Path
import shlex
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
BUILD = KOK / "build"
CC = BUILD / ("codegen.exe" if os.name == "nt" else "codegen")
RT = BUILD / "kdl_runtime.o"
ARAC = KOK / "tools/kemgu_artimli.py"


def kos(d, *komut, denetle=True, env=None):
    r = subprocess.run(komut, cwd=d, capture_output=True, timeout=45, env=env)
    if denetle and r.returncode:
        raise ValueError(f"{shlex.join(list(map(str, komut)))} ({r.returncode}): "
                         + (r.stderr or r.stdout).decode("utf-8", "replace")[:1600])
    return r


def esle(d, yol, beklenen):
    r = kos(d, yol, denetle=False,
            env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0:halt_on_error=1",
                     KEMGU_TAHLIYE_ESIK="0"))
    if (r.returncode, r.stdout) != beklenen or r.stderr:
        raise ValueError(f"{yol.name}: beklenen {beklenen}, alınan "
                         f"{r.returncode}, {r.stdout!r} {r.stderr[:800]!r}")


def arayuz(d, ad):
    veri = kos(d, CC, "--arayuz", ad + ".kem").stdout
    if not veri.startswith(b"KEMGU-ARAYUZ\t"):
        raise ValueError(f"{ad}: arayüz başlığı yok")
    return veri


def hazirla(d, p, bozuk=False):
    p.yaz(d, bozuk)
    ay = d / "ay"
    ay.mkdir()
    for ad in p.kaynak.keys() - {"ana"}:
        veri = arayuz(d, ad)
        if not bozuk and veri != arayuz(d, ad):
            raise ValueError(f"{ad}: ikinci arayüz farklı")
        (ay / (ad + ".kemi")).write_bytes(veri)
    return ay


def okuma(d, ay, p):
    kipler = {}
    for satir in kos(d, CC, "--bagimliliklar", "--arayuz-dizini", ay,
                     "ana.kem").stdout.decode("utf-8").splitlines():
        ad, _, kip = satir.split("\t")
        if ad in kipler:
            raise ValueError(f"Yinelenen bağımlılık: {ad}")
        kipler[ad] = kip
    # V1'de jenerik gövdeler yalnız kaynaktan okunur (D7e2).
    bek = {ad: "kaynak" if ad == "tur" else "arayuz"
           for ad in p.kaynak if ad != "ana"}
    if kipler != bek or kipler.get("kok") != "arayuz":
        raise ValueError(f"Okuma: {kipler} ≠ {bek}")
    return kipler


def komut(d, ob="ob", cikti="prog", cc=CC, rt=RT, clang="clang", arac=ARAC):
    return [sys.executable, "-B", arac, "--derleyici", cc, "--kemgu", CC,
            "--runtime", rt, "--onbellek", d / ob, "--cikti", d / cikti,
            "--clang", clang, "ana.kem"]


def artimli(d, beklenen, **ayar):
    yol = d / ayar.get("cikti", "prog")
    yol.unlink(missing_ok=True)
    r = kos(d, *komut(d, **ayar))
    satirlar = r.stdout.decode("utf-8").splitlines()
    if not satirlar or satirlar[-1] != f"BAGLANDI {yol}":
        raise ValueError(f"Bağlama kaydı: {satirlar}")
    derlenen, atlanan = set(), set()
    for satir in satirlar[:-1]:
        islem, birim = satir.split()
        if birim in derlenen | atlanan:
            raise ValueError(f"Tekrarlı birim: {birim}")
        {"DERLENDI": derlenen, "ATLANDI": atlanan}[islem].add(birim)
    esle(d, yol, beklenen)
    return derlenen, atlanan
