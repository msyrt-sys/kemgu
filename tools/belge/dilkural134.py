"""Okurun programlarını doğrudan soru dosyasından al. Ölçülen satırı kâhin değildir."""
from pathlib import Path
import os
import re
import signal
import subprocess
import tempfile

from ornek129 import DER, RT

SORULAR = Path("otomasyon/chatgpt/dalga134_sorular.md")
KIPLER = ("O0", "O2", "asan")
SAN = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-g"]


def okur():
    metin = SORULAR.read_text(encoding="utf-8")
    for m in re.finditer(r"^## (S\d+[a-z]?) .*?\n(.*?)(?=^## |\Z)", metin, re.M | re.S):
        dosya = {}
        for kod in re.findall(r"^```kemgu\n(.*?)^```$", m[2], re.M | re.S):
            bas = re.match(r"// ([a-z]+\.kem)\n", kod)
            ad = bas[1] if bas else "ana.kem"
            if ad in dosya:
                raise ValueError(f"{m[1]} yinelenen modül {ad}")
            dosya[ad] = kod
        if "ana.kem" not in dosya:
            raise ValueError(f"{m[1]} giriş yok")
        yield m[1], dosya


def derle(*args):
    subprocess.run(["clang", *args], timeout=60, check=True)


def hazirla(kok):
    derle(*SAN, "-O1", "-c", "runtime/kdl_runtime.c", "-o", kok / "san.o")
    derle("-c", "test/dilkural129/panik.c", "-o", kok / "panik.o")


def olc(kok, ad, dosya):
    dizin = kok / ad
    dizin.mkdir()
    for isim, metin in dosya.items():
        (dizin / isim).write_bytes(metin.encode())
    ana = dizin / "ana.kem"
    ir = subprocess.run([DER, "--llvm", ana], capture_output=True, timeout=15)
    if ir.returncode == 1:
        d = subprocess.run([DER, "--checkdump", ana], capture_output=True, check=True, timeout=15)
        c = subprocess.run([DER, "--check", ana], capture_output=True, timeout=15)
        kodlar = re.findall(rb"^hata\[(\w+)\]:", c.stdout + c.stderr, re.M)
        if (c.returncode != 1 or not kodlar or
                kodlar != [s.split(b"\t")[0] for s in d.stdout.splitlines()]):
            raise ValueError(f"{ad} tanı uyuşmuyor {d.stdout!r} {c.stdout!r} {c.stderr!r}")
        yield "ret", d.stdout.decode().strip().replace("\t", ":").replace("\n", ",")
        return
    ir.check_returncode()
    for kip in KIPLER:
        calisma = dizin / kip
        calisma.mkdir()
        ll = calisma / "ana.ll"
        ikili = calisma / "ana"
        kod = ir.stdout
        bayrak, nesne = ["-" + kip], RT
        if kip == "asan":
            # Ham LLVM girdisinde Clang ön ucu çalışmaz. ASan özniteliğini ayrıca koy.
            kod, n = re.subn(rb"^(define [^\n]+) \{$", rb"\1 sanitize_address {", kod, flags=re.M)
            if not n or n != len(re.findall(rb"^define ", kod, re.M)):
                raise ValueError(f"{ad} ASan işlev sayısı")
            bayrak, nesne = [*SAN, "-O1"], kok / "san.o"
        ll.write_bytes(kod)
        derle(*bayrak, ll, nesne, kok / "panik.o", "-lm", "-o", ikili)
        try:
            p = subprocess.run([ikili], cwd=calisma, capture_output=True, input=b"",
                               timeout=1 if ad == "S36" else 30)
        except subprocess.TimeoutExpired as hata:
            if ad != "S36" or hata.stdout or hata.stderr:
                raise
            yield kip, "bekliyor"
            continue
        if p.returncode == -signal.SIGABRT and p.stderr.startswith(b"PANIK: "):
            sonuc = "panik " + p.stderr.decode().removesuffix("\n")[7:] + "|" + p.stdout.decode()
        elif not p.returncode and not p.stderr:
            sonuc = p.stdout.decode()
        else:
            raise ValueError(f"{ad} {kip} {p.returncode} {p.stdout!r} {p.stderr!r}")
        if ad in {"B49", "B50"}:
            sonuc += "dosya=" + (calisma / "iz").read_bytes().hex()
        yield kip, sonuc.replace("\n", r"\n")
