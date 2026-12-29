"""Tabanın ve çalışma ağacının gerçek ikililerini aynı ham baytlarla karşılaştır."""
import json
from pathlib import Path
import random
import subprocess as sp
import tempfile

from ortak import derle


def belgeler(r, n):
    # Sınırlar, kesilmiş UTF-8, vekil çifti ve tam hata iletileri.
    yield from (b'', b'null', b'false', b'-0.0', b'0.1', b'1e309', b'1e-999',
                b'01', b'9223372036854775807', b'-9223372036854775808',
                b'9223372036854775808', b'-9223372036854775809',
                b'1.7976931348623157e308', b'4.9406564584124654e-324',
                b'[' * 128 + b']' * 128, b'[' * 129 + b']' * 129)
    for i in range(33):
        for t in (b'\xed\xa0\x80', b'\xe2\x80', b'\xc0\x80', b'\xf4\x90\x80\x80',
                  b'\xf0\x90\x80\x80', b'\\u0000', b'\\uD800', b'\\uD800\\uDC00'):
            yield b'"' + b'a' * i + t + b'"'
    for j in range(n):
        # Her geçerli JSON'a ek olarak bir kesin bozuk ve bir mutasyon.
        s = ''.join(r.choices('abc .,:[{}]"\\\n\tşü😀', k=r.randrange(48)))
        a = r.randrange(-10**14, 10**14)
        b = r.randrange(-10**9, 10**9) / 10**r.randrange(1, 7)
        x = r.choice([s, a, b, b * 10.0**r.randrange(-308, 289),
                      [s, a, None, b, True], {s: [b, a, s, False]}])
        t = json.dumps(x, ensure_ascii=bool(j % 2), allow_nan=False).encode()
        yield t
        yield t + b'!'
        i = r.randrange(len(t))
        yield t[:i] + bytes([r.choice(b'\\",.[]{}-+e9u\x01\xff')]) + t[i+1:]


def aramalar(r, n):
    for i in range(n):
        s = bytes(r.choices(b'abcZ', k=r.randrange(130)))
        if i % 64 == 0:
            s = b'a' * r.randrange(1024, 8192) + s
        k = r.randrange(len(s) + 1)
        p = r.choice([s[k:k+r.randrange(60)], bytes(r.choices(b'abc', k=r.randrange(30))),
                      b'a', b'a' * r.randrange(1, 100) + b'ba'])
        yield s + b'\t' + p
    yield 'Şğğü😀\tğü'.encode()
    yield 'İıabc\t'.encode() + b'\xb0'


def desenler(r, n):
    atom = ['a', 'b', '[a-b]', '[^a]', '.', 'ş', '[çş]', '(a|b)', '^', '$',
            '[0-9]', r'\d', '(a?)', '(ab)', 'a|', '[', '(', '*', '[z-a]']
    for _ in range(n):
        p = ''.join(r.choice(atom) + r.choice(['', '', '', '*', '?', '+', '{2}'])
                    for _ in range(r.randrange(1, 6)))
        s = ''.join(r.choices('abc012şç😀', k=r.randrange(26)))
        yield (s + '\t' + p).encode()


def eslik(d, ad, ornekler, boz=None):
    girdi = list(ornekler)
    veri = b'\n'.join(girdi) + b'\n'
    def kos(eski):
        exe = derle(d, ad, eski=eski, boz=None if eski else boz)
        return sp.check_output([exe, "tum"], input=veri, timeout=40)
    eski = kos(True)
    yeni = kos(False)
    satirlar = yeni.split(b'\n')
    sinir = sum(1 for _ in belgeler(None, 0))
    i = 0
    for j, s in enumerate(girdi):
        if ad == "arama":
            t, p = s.split(b'\t')
            bekle = f"{t.find(p)},{t.count(p) if len(p) == 1 else 0}".encode()
            if satirlar[i] != bekle:
                raise ValueError((j, s[:120], bekle, satirlar[i]))
        if ad == "json" and j >= sinir:
            tur = (j - sinir) % 3
            if tur < 2 and not satirlar[i].startswith(b'+-'[tur:tur+1]):
                raise ValueError((j, s, satirlar[i]))
        i += 1 + (ad == "json" and bool(s) and s[0] in b'-0123456789')
    if len(satirlar) != i + 1 or satirlar[-1]:
        raise ValueError((ad, i, len(satirlar)))
    if eski != yeni:
        for j, (a, b) in enumerate(zip(eski.split(b'\n'), satirlar, strict=True)):
            if a != b:
                raise ValueError((ad, j, a, b))
    print(ad, len(girdi), "girdi", i, "satır birebir", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td)
        eslik(d, "json", belgeler(random.Random(187), 50000))
        eslik(d, "arama", aramalar(random.Random(187), 30000))
        eslik(d, "regex", desenler(random.Random(187), 20000))
