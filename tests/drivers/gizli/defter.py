"""Python ve konuk defterlerini bağımsız olarak okuyup biçimi denetler."""
from pathlib import Path
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools/gizli'))
from defter_uret import uret


def dogrula(a, b, mib):
    n = mib << 20
    for rol, veri in enumerate((a, b)):
        assert len(veri) == 512 + n and veri[:10] == b'KGDEFTER1\x01'
        assert veri[10:12] == bytes([rol, 0])
        oku = lambda i: int.from_bytes(veri[i:i+4], 'little')
        assert (oku(28), oku(32), oku(36)) == (n, 512, 512 + n//2)
        assert not any(veri[40:508]) and oku(508) == zlib.crc32(veri[:508])
    assert a[12:28] == b[12:28] and a[512:] == b[512:]
    assert a[512:512+n//2] != a[512+n//2:]


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build') as w:
        p = Path(w) / 'gizli'
        uret(p, 1)
        a, b = (p / 'A.kgd').read_bytes(), (p / 'B.kgd').read_bytes()
        dogrula(a, b, 1)
        try:
            uret(p, 1)
        except FileExistsError:
            assert a == (p / 'A.kgd').read_bytes()
        else:
            raise AssertionError("Eski defter ezildi")
        print("KGDEFTER1 1 MiB, iki yön ve tekrar üretim reddi OK")
