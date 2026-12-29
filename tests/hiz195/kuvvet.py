"""Üs tablosunu tam tamsayılarla üret. python3 -B tests/hiz195/kuvvet.py"""
from pathlib import Path


def tablo():
    for taban, adet in ((2, 7), (5, 8)):
        for i in range(1, adet+1):
            n = taban**(128*i)
            k = len(str(n))-36
            a, b, c, d = (n // 10**(k+9*j) % 10**9 for j in range(4))
            yield (f"    eğer grup == {i if taban == 2 else -i} {{ ver KsKuvvet {{ "
                   f"a: {a}, b: {b}, c: {c}, d: {d}, kayma: {k} }}; }}")


if __name__ == "__main__":
    s = Path("stdlib/json.kem").read_text(encoding="utf-8")
    if s.count("\n".join(tablo())) != 1:
        raise ValueError("Üs tablosu farklı")
