"""Bilinen girdilerden beklenen UDP yüklerini konakta üretir."""
import struct

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.poly1305 import Poly1305


def paketler(kayit):
    # QEMU filter-dump, Ethernet ve seçeneksiz IPv4.
    b = kayit.read_bytes()
    i = 24
    while i < len(b):
        n, = struct.unpack_from('<I', b, i + 8)
        f = b[i+16:i+16+n]
        i += 16+n
        assert len(f) == n
        if f[12:15] == b'\x08\x00E' and f[23] == 17 and f[34:38] == struct.pack('>HH', 6600, 6600):
            boy, = struct.unpack_from('>H', f, 38)
            yield f[42:34+boy]


def hkdf(k, bilgi, tuz=None):
    return HKDF(hashes.SHA256(), 32, tuz, bilgi).derive(k)


def dogrula(kayit, defter, psk, veri):
    tel = paketler(kayit)
    konum = 0
    katkilar = set()
    for kip, mesaj, dosya in [(1, b'Merhaba', veri), (2, b'Selam', veri[::-1])]:
        kimlik = defter[12:28] if kip == 1 else psk[:16]
        for tur, icerik in enumerate((mesaj, dosya)):
            if kip == 2:
                a, b = next(tel), next(tel)
                assert len(a) == 53 and a[:21] == b'KGN1\0'+kimlik
                assert len(b) == 85 and b[:21] == b'KGN1\1'+kimlik
                katkilar.update((a[21:], b[21:53]))
                kok = hkdf(psk[16:], b'KG1-PSK'+kimlik, a[21:]+b[21:53])
                assert b[53:] == hkdf(kok, b'KG1-CONFIRM')
            parcalar = [struct.pack('<BI', tur, len(icerik))]
            parcalar.extend(icerik[i:i+1024] for i in range(0, len(icerik), 1024))
            for no, b in enumerate(parcalar):
                h = struct.pack('<2sBBBBxx16sQII', b'KG', 1, kip, 0, 1 if no == 0 else 2,
                                kimlik, no, konum if kip == 1 else 0, len(b))
                if kip == 1:
                    i = 512+konum
                    c = bytes(x ^ y for x, y in zip(b, defter[i+32:i+32+len(b)]))
                    beklenen = h+c+Poly1305.generate_tag(defter[i:i+32], h+c)
                    konum += 32+len(b)
                else:
                    k = hkdf(kok, b'KG1-DATA\0'+struct.pack('>I', no//1024))
                    beklenen = h+ChaCha20Poly1305(k).encrypt(struct.pack('<IQ', 0, no), b, h)
                assert next(tel) == beklenen, (kip, tur, no)
                assert next(tel) == beklenen[-16:], (kip, tur, no, 'akış yanıtı')
    a, b = next(tel), next(tel)
    assert a[:21] == b'KGN1\0'+psk[:16] and b[:21] == b'KGN1\1'+psk[:16]
    katkilar.update((a[21:], b[21:53]))
    kok = hkdf(psk[16:], b'KG1-PSK'+psk[:16], a[21:]+b[21:53])
    assert b[53:] == hkdf(kok, b'KG1-CONFIRM')
    for yon, veri in enumerate((b'durum', struct.pack('<QQQ', 1025, 0, 0))):
        h = struct.pack('<2sBBBBxx16sQII', b'KG', 1, 2, yon, 3, psk[:16], 0, 0, len(veri))
        k = hkdf(kok, b'KG1-DATA'+bytes([yon])+bytes(4))
        assert next(tel) == h+ChaCha20Poly1305(k).encrypt(struct.pack('<IQ', yon, 0), veri, h)
    assert len(katkilar) == 6 and next(tel, None) is None
    print('UDP 2054 çerçeve, akış yanıtları ve üç PSK oturumu ile durum sorgusu OK')
