"""Adayı tabana karşı sınar. Depo kökünde, 64 MiB yığın ve 2 GiB kapsam ile."""
from collections import Counter
import os
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory

from olcum130 import bellek
from olcum import AILE, yaz
from kapi import grafik
from modul126 import ornekler

TABAN = Path("build/codegen")


def calistir(x, *arg):
    bellek()
    r = subprocess.run([x, *arg], capture_output=True, timeout=90)
    if r.returncode not in (0, 1) or (not r.returncode and not r.stdout and arg[0] != "--bagimliliklar"):
        raise ValueError((x, arg, r.returncode, r.stderr[:300]))
    return r.returncode, r.stdout, r.stderr


def esle(x, *arg):
    a = calistir(TABAN, *arg)
    b = calistir(x, *arg)
    if a != b:
        raise ValueError((arg, [(r, s[:150], e[:250]) for r, s, e in (a, b)]))
    return a


def korpus(d, x):
    yollar = subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).split(b"\0")[:-1]
    if not yollar:
        raise ValueError("boş korpus")
    ay = d / "arayuz"
    ay.mkdir()
    for p in sorted(Path("test/moduller").rglob("*.kem")):
        rc, icerik, _ = esle(x, "--arayuz", p)
        if not rc:
            yol = ay / p.relative_to("test/moduller").with_suffix(".kemi")
            yol.parent.mkdir(exist_ok=True, parents=True)
            yol.write_bytes(icerik)
    print("Arayüz", len(list(ay.rglob("*.kemi"))), flush=True)
    etkin = esle(x, "--bagimliliklar", "--arayuz-dizini", ay, "test/moduller/zincir.kem")
    if b"\tarayuz" not in etkin[1]:
        raise ValueError(etkin)
    hatalar = 0
    for kip in (["--checkdump"], ["--llvm"], ["--checkdump", "--arayuz-dizini", ay]):
        say = Counter()
        for i, b in enumerate(yollar, 1):
            try:
                rc, s, _ = esle(x, *kip, os.fsdecode(b))
                if kip[0] == "--checkdump" and (rc or not s):
                    raise ValueError((kip, b, rc))
                say[rc] += 1
            except (ValueError, subprocess.TimeoutExpired) as e:
                print("FARK", e, flush=True)
                hatalar += 1
            if not i % 500:
                print(kip[0], i, flush=True)
        print(kip, len(yollar), dict(say), flush=True)
    if hatalar:
        raise ValueError(f"{hatalar} fark")


def ayirt_et(d, x):
    # Aynı başlangıç kovasına düşebilen uzun adlar, nitelikli kullanım.
    adlar = [f"m{i:03d}_ortak_modul" for i in range(16)]
    program = {}
    for i, ad in enumerate(adlar):
        tip = "tam32" if i % 2 else "mantıksal"
        deger = str(i) if i % 2 else "doğru"
        program[ad] = f"genel işlev f{i:03d}_ortak_ad() -> {tip} {{ ver {deger}; }}\n"
    al = "".join(f"kullan {ad};\n" for ad in adlar)
    for i in (0, 1, 8, 15):
        program["ana"] = al + f"işlev main() -> tam32 {{ ver {adlar[i]}::f{i:03d}_ortak_ad(); }}\n"
        yol = yaz(d / "kovalar", program)
        tani = esle(x, "--checkdump", yol)[1]
        if (tani != b"OK\n" if i % 2 else not tani.startswith(b"T020\t")):
            raise ValueError((i, tani))
        esle(x, "--llvm", yol)
    print("Çakışan adlar, 16 modül ve 4 çağrı OK", flush=True)


def artimli(d, x):
    ayirt_et(d, x)
    for ad, dosyalar in ornekler():
        yol = yaz(d / ad, dosyalar)
        for kip in ("--checkdump", "--check", "--llvm"):
            esle(x, kip, yol)
    p = d / "tek"
    yol = yaz(p, {"ana": "kullan yaprak;\nişlev main() -> tam32 { ver yaprak::f(); }\n"})
    once = []
    for tip, ifade in (("tam32", "1"), ("tam32", "2"), ("mantıksal", "doğru"), ("tam32", "1")):
        yaz(p, {"yaprak": f"genel işlev f() -> {tip} {{ ver {ifade}; }}\n"})
        rc, ay, _ = esle(x, "--arayuz", p / "yaprak.kem")
        if rc:
            raise ValueError("arayüz üretilemedi")
        (p / "yaprak.kemi").write_bytes(ay)
        ir = esle(x, "--llvm", yol)
        tani = esle(x, "--checkdump", "--arayuz-dizini", p, yol)[1]
        birim = esle(x, "--llvm", "--birim", "--arayuz-dizini", p, yol)
        once.append((ay, ir, tani, birim))
    a, b, c, geri = once
    if not (a == geri and a[0] == b[0] != c[0] and a[1] != b[1] and a[1][0] == b[1][0] == 0
            and a[2] == b[2] == b"OK\n" and c[2] == b"T020\t2\t26\n" and a[3] == b[3]
            and not a[3][0] and c[3][0] == c[1][0] == 1):
        raise ValueError([(r[0], r[1][0], r[2], r[3][0]) for r in once])
    print("Artımlı gövde, imza, geri dönüş ve modül örnekleri OK", flush=True)


def yigin(d, x):
    # Taban derin grafikte varsayılan yığına sığmıyor. Beklenen çıktıyı
    # 64 MiB ile üret. Yalnız adayı 8 MiB ile çalıştır.
    sinir = resource.getrlimit(resource.RLIMIT_STACK)
    if sinir[0] != 64 * 1024**2:
        raise ValueError("yığın karşılaştırması için ulimit -s 65536 gerekli")
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    for ad in (*AILE, "çağrı"):
        yol = yaz(d / ad, grafik(ad, 400))
        for kip in ("--checkdump", "--llvm"):
            a = calistir(TABAN, kip, yol)
            if a[0] or (kip == "--checkdump" and a[1] != b"OK\n"):
                raise ValueError((ad, kip, a[0], a[2][:100]))
            try:
                resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, sinir[1]))
                b = calistir(x, kip, yol)
            finally:
                resource.setrlimit(resource.RLIMIT_STACK, sinir)
            if a != b:
                raise ValueError((ad, kip, "çıktı farkı"))
            print(ad, kip, "400, 8 MiB OK", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build/oneri") as td:
        {"korpus": korpus, "artımlı": artimli, "yığın": yigin}[sys.argv[1]](Path(td), Path(sys.argv[2]))
