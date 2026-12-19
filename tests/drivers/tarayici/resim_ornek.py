"""PNG sıkıştırma ve boyut sınırlarını ayrı ayrı hedefleyen girdiler."""
from binascii import crc32
from struct import pack
from zlib import compress


def parca(tur, b):
    return pack(">I", len(b)) + tur + b + pack(">I", crc32(tur+b))


def png(en, boy, veri):
    return (bytes([137, 80, 78, 71, 13, 10, 26, 10]) +
            parca(b"IHDR", pack(">IIBBBBB", en, boy, 8, 2, 0, 0, 0)) +
            parca(b"IDAT", veri) + parca(b"IEND", b""))


def dizi(b):
    return "[" + ",".join(map(str, b)) + "]"


print("// python3 tests/drivers/tarayici/resim_ornek.py")
for ad, veri in (("iyi", png(1, 1, compress(bytes([0, 22, 41, 99])))),
                 ("dev", png(129, 128, compress(bytes(128*(129*3+1))))),
                 ("bozuk", png(1, 1, b"bozukluk")),
                 ("uzun", png(1, 1, b"12345678")[:33] + pack(">I", 2**32-1) + b"IDAT"*2)):
    print(f"işlev {ad}() -> Dizi<dtam8> {{ ver {dizi(veri)}; }}")
