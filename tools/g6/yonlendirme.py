"""AMT 14 SOL. Yalnız Digest qop=auth, seri veriyi salt okunur ilet."""
import hashlib
import secrets
import struct
import threading

URI = b'/RedirectionService'
KULLANICI = b'admin'


def oku(s, n):
    veri = bytearray()
    while len(veri) < n:
        b = s.recv(n - len(veri))
        if not b:
            raise EOFError('AMT bağlantısı kapandı')
        veri.extend(b)
    return bytes(veri)


def alanlar(*dizi):
    return b''.join(bytes([len(x)]) + x for x in dizi)


def sor(s, tur, veri, durum):
    s.sendall(struct.pack('<B3xBI', 0x13, tur, len(veri)) + veri)
    kod, sonuc, secim, n = struct.unpack('<BB2xBI', oku(s, 9))
    if (kod, sonuc, secim) != (0x14, durum, tur) or n > 4096:
        raise ValueError('AMT doğrulaması reddedildi')
    return oku(s, n)


def ozet(*parcalar):
    return hashlib.md5(b':'.join(parcalar)).hexdigest().encode('ascii')


def baslat(s, parola):
    s.sendall(b'\x10\0\0\0SOL ')
    baslik = oku(s, 13)
    if baslik[:2] != b'\x11\0':
        raise ValueError('Yönlendirme başlatılamadı')
    oku(s, baslik[12])
    if 4 not in sor(s, 0, b'', 0):
        raise ValueError('Digest yok')
    veri = sor(s, 4, alanlar(KULLANICI, b'', b'', URI, b'', b'', b'', b''), 1)
    dizi = []
    for _ in range(3):
        if not veri or not 0 < veri[0] < len(veri):
            raise ValueError('Eksik Digest alanı')
        dizi.append(veri[1:1+veri[0]])
        veri = veri[1+veri[0]:]
    alan, nonce, qop = dizi
    if veri or b'auth' not in [x.strip() for x in qop.split(b',')]:
        raise ValueError('Desteklenmeyen Digest')
    cn = secrets.token_hex(16).encode('ascii')
    nc = b'00000001'
    yanit = ozet(ozet(KULLANICI, alan, parola.encode()), nonce, nc, cn,
                 b'auth', ozet(b'POST', URI))
    sor(s, 4, alanlar(KULLANICI, alan, nonce, URI, cn, nc, yanit, b'auth'), 0)
    # TxTimeout, TxOverflowTimeout, TxLive, RxTimeout, RxFlush, FIFO, hız.
    s.sendall(struct.pack('<B3xI6HB', 0x20, 1, 10000, 100, 0, 10000, 100, 0, 0))
    if oku(s, 23)[:2] != b'\x21\0':
        raise ValueError('SOL reddedildi')
    s.sendall(struct.pack('<B3xIB', 0x27, 2, 0))


def nabiz(s, dur, aralik=2):
    sira = 3
    while not dur.wait(aralik):
        try:
            s.sendall(struct.pack('<B3xI', 0x2b, sira))
        except OSError:
            return
        sira += 1


def aktar(s, cikis):
    # WS-Man yanıt beklerken de nabız ve seri alım devam eder.
    dur = threading.Event()
    isci = threading.Thread(target=nabiz, args=(s, dur))
    with cikis:
        isci.start()
        try:
            while True:
                tur = oku(s, 1)[0]
                if tur == 0x2a:
                    n, = struct.unpack('<7xH', oku(s, 9))
                    cikis.sendall(oku(s, n))
                elif tur in (0x29, 0x21, 0x24, 0x2b):
                    oku(s, {0x29: 9, 0x21: 22, 0x24: 7, 0x2b: 7}[tur])
                else:
                    raise ValueError('Bilinmeyen SOL iletisi')
        except (EOFError, OSError, ValueError):
            return
        finally:
            dur.set()
            isci.join()
