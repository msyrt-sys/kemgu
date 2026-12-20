"""A ve B kopyalarını, imajdaki rolleri ve başlık CRC'sini denetle."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import zlib

sys.path[:0] = ['tools/g6', 'tests/qemu']
from gizli_ramdisk import hazirla
from ramdisk import oku
from dalga12_fat import Fat


def dene(hedef):
    a, b = hazirla(hedef, 1)
    assert {p.name for p in a.iterdir()} == {'A.kgd', 'hat.psk'}
    assert {p.name for p in b.iterdir()} == {'B.kgd', 'hat.psk'}
    sol = (a/'A.kgd').read_bytes()
    sag = (b/'B.kgd').read_bytes()
    for i, veri in enumerate((sol, sag)):
        assert len(veri) == 512 + 2**20
        assert veri[:12] == b'KGDEFTER1\1'+bytes([i, 0])
        assert veri[40:57] == bytes(8)+b'KGRAM73!\0'
        assert int.from_bytes(veri[508:512], 'little') == zlib.crc32(veri[:508])
    assert sol[12:508] == sag[12:508] and sol[512:] == sag[512:]
    yeni = (a/'hat.psk').read_bytes()
    assert len(yeni) == 48 and (b/'hat.psk').read_bytes() == yeni
    for dosya in (*a.iterdir(), *b.iterdir()):
        assert dosya.stat().st_mode & 0o077 == 0
    fat = Fat(oku(a.parent))
    assert fat.get('/GIZLI/A.KGD') == sol and fat.get('/GIZLI/HAT.PSK') == yeni
    try:
        hazirla(hedef)
    except FileExistsError:
        assert sol == (a/'A.kgd').read_bytes()
    else:
        raise AssertionError('Önceki çift ezildi')
    print('Tek kullanımlık çift, CRC ve FAT ayrımı OK')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build') as yer:
        dene(Path(yer)/'cift')
