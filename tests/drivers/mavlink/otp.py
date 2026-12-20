"""Küçük test defteriyle gerçek FAT imleçleri ve güvenli duruş."""
import os
import select
import struct
import zlib
from cryptography.hazmat.primitives.poly1305 import Poly1305

from kahin import yardimci, bekle, oku, sar, paket, al
from yer import istasyon, HAZIR
from qemu66 import Fat
from defter_uret import baslik


def kayit(defter, yon, tur, sira, konum, b):
    h = struct.pack('<2sBBBBxx16sQII', b'KG', 1, 1, yon, tur, defter[12:28], sira, konum, len(b))
    i = 512 + yon*((len(defter)-512)//2) + konum
    c = bytes(x ^ y for x, y in zip(b, defter[i+32:]))
    assert len(c) == len(b)
    return h+c+Poly1305.generate_tag(defter[i:i+32], h+c)


def kontrol(once, sonra, ab, ba):
    assert sonra[:40] == once[:40]
    assert struct.unpack_from('<II', sonra, 40) == (ab, ba)
    assert struct.unpack_from('<I', sonra, 508)[0] == zlib.crc32(sonra[:508])
    bekle = bytearray(once[512:])
    yarim = len(bekle)//2
    bekle[:ab] = bytes(ab)
    bekle[yarim:yarim+ba] = bytes(ba)
    assert sonra[512:] == bekle


def tuket(w, imaj):
    # İki yönde birer canlılık kaydına tam yetecek 32+5 bayt.
    d = baslik(os.urandom(16), 1, 74) + os.urandom(74)
    k = os.urandom(32)
    with yardimci(w, imaj, {'B.kgd': d, 'mav.key': k}, 'otp') as (f, r, c, log, hedef):
        r.sendall(sar(kayit(d, 0, 1, 0, 0, b'MVCAN')))
        assert oku(r) == kayit(d, 1, 1, 0, 0, b'MVCAN')
        f.sendall(paket(0, struct.pack('<IBBBBB', 0, 2, 3, 0, 3, 3)))
        rapor = bekle(c, log, b'kemgu> ', 12)
        assert b'GIZLI defter tukendi' in rapor and b'MAV iletim ret 0 0' in rapor
        assert not select.select([r, f], [], [], .2)[0]
        kontrol(d, Fat(hedef.read()).get('/GIZLI/B.kgd'), 37, 37)
        print('OTP iki yön tükendi, kalıcı imleç ve silme OK', flush=True)


def cift(w, imaj):
    kimlik, pad, k = os.urandom(16), os.urandom(8192), os.urandom(32)
    da, db = [baslik(kimlik, rol, len(pad)) + pad for rol in (0, 1)]
    with istasyon(w, {'A.kgd': da, 'mav.key': k}) as (x, sol, xl, disk), yardimci(
            w, imaj, {'B.kgd': db, 'mav.key': k}, 'otp') as (f, sag, a, log, hedef):
        x.sendall(b'mavlink komut param --kip otp\r')
        bekle(x, xl, b'MAV UART HAZIR', 15)
        for yon, kaynak, alici in [(0, sol, sag), (1, sag, sol)]:
            t = oku(kaynak)
            assert t == kayit(da, yon, 1, 0, 0, b'MVCAN')
            alici.sendall(sar(t))
        t = oku(sol)
        sag.sendall(sar(t))
        b = al(f, 27)
        an = int.from_bytes(b[-12:-6], 'little')
        assert b == paket(21, b'\1\1', 0, 255, 190, k, an)
        assert t == kayit(da, 0, 3, 1, 37, b)
        yanit = paket(22, struct.pack('<fHH16sB', 1., 1, 0, b'DENEY', 9))
        f.sendall(yanit)
        t = oku(sag)
        assert t == kayit(db, 1, 2, 1, 37, yanit)
        sol.sendall(sar(t))
        t = oku(sol)
        assert t == kayit(da, 0, 1, 2, 96, b'MVSON')
        sag.sendall(sar(t))
        assert b'PARAM_VALUE 1 1' in bekle(x, xl, HAZIR, 15)
        assert b'MAV iletim ret 1 0' in bekle(a, log, b'kemgu> ', 15)
        for d, bolum, ad in [(da, disk, 'A'), (db, hedef, 'B')]:
            kontrol(d, Fat(bolum.read()).get(f'/GIZLI/{ad}.kgd'), 133, 69+len(yanit))
        print('OTP parametre okuma, iki gerçek disk ve yön OK', flush=True)
