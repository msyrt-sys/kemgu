"""Süre bağımsız kapı. Yalnız geçici IR'de gerçek yürütme sayıları."""
import subprocess as sp
import tempfile
from pathlib import Path

from ortak import derle


def aracla(ir):
    satirlar = []
    izler = ["load <16 x i8>", "call ptr @kdl_metin_baytlardan",
             "call i32 @kdl_metin_kesirli_gecerli", "call void @kdl.ekle.i8",
             "call i32 @ja_genislik"]
    for s in ir.splitlines():
        for i, iz in enumerate(izler):
            if iz in s and (i != 0 or s.endswith(", align 1")):
                satirlar.append(f"  call void @say187(i32 {i})")
        satirlar.append(s)
    return "\n".join(satirlar) + "\ndeclare void @say187(i32)\n"


def olc(exe, girdi, bekle):
    p = sp.run([exe, "say"], input=girdi + b"\n", capture_output=True, check=True, timeout=8)
    if p.stdout != bekle + b"\n":
        raise ValueError((girdi[:80], p.stdout[:100], bekle[:100]))
    return list(map(int, p.stderr.split()))


def json(d, boz=None):
    exe = derle(d, "json", say=aracla, boz=boz)
    s = b'"' + b'abc,:{}[]xyz0123' * 256 + b'"'
    a = olc(exe, s, b'+' + s)
    t = b'[' + b'123,2.75,' * 256 + b'0]'
    b = olc(exe, t, b'+' + t)
    print("JSON", a, b)
    if not (a[0] == 512 and a[1] == 2 and 0 < a[3] <= len(s) + 300 and
            b[0] >= 144 and 0 < b[1] < 85 and b[2] == 0):
        raise ValueError("JSON blokları, ara kopya veya sayı dönüşümü")
    for i in range(33):
        bas = b'"' + b'a' * i
        olc(exe, bas + b'\\n"', b'+' + bas + b'\\n"')
        olc(exe, bas + b'\x01"', "-geçersiz UTF-8 veya denetim baytı".encode())
    olc(exe, b'[' * 129, "-JSON derinlik sınırı".encode())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as yol:
        json(Path(yol))
    print("HIZ187 OK")
