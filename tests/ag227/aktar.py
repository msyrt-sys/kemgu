"""KEX sonrası iki yönde gerçek SSH taşıması. Yalnız yerel, sabit test anahtarları."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import hmac
import socket
import struct
import sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from olc227 import D, OKU, Path, TemporaryDirectory, kos

sys.path.insert(0, 'tests/aktarim213')
from olc213 import tam


def yuk(i):
    return struct.pack('>BII', 94, 0, 16384) + bytes((i+(i >> 8)*7+j*37) & 255 for j in range(256))*64


def hizmet(t, adet):
    def aes(k):
        return Cipher(algorithms.AES(k), modes.CTR(bytes(16)))

    yaz = aes(bytes(16)).encryptor()
    oku = aes(b'\1'+bytes(15)).decryptor()
    ozet = sha256()
    with t.accept()[0] as s:
        s.settimeout(240)
        for i in range(adet):
            b = yuk(i)
            ozet.update(b[9:])
            p = struct.pack('>IB', 16412, 18)+b+sha256(i.to_bytes(4, 'big')).digest()[:18]
            s.sendall(yaz.update(p)+hmac.digest(bytes(32), struct.pack('>I', i)+p, 'sha256'))
        for i in range(adet):
            p = oku.update(tam(s, 16416))
            et = hmac.digest(b'\1'+bytes(31), struct.pack('>I', i)+p, 'sha256')
            assert hmac.compare_digest(tam(s, 32), et) and p[:5] == struct.pack('>IB', 16412, 18)
            assert p[5:-18] == yuk(i)
        s.sendall(b'\xff')
    return ozet.hexdigest()


def aktar(adet):
    s = OKU(Path('runtime/kullanici/ortak/kem_ssh_ulasim.kem'))
    kod = (s[:s.index('işlev ssh_kimlik_al')] + s[s.index('yapı SshOturum'):s.index('işlev ssh_beklenen')]
           + s[s.index('çıplak işlev ssh_bolge_alan'):] + OKU(D/'aktar.kem.in').replace('ADET', str(adet)))
    with TemporaryDirectory(dir='build', prefix='s227-') as td, socket.create_server(('127.0.0.1', 0)) as t:
        t.settimeout(60)
        yon = f'guestfwd=tcp:10.0.2.100:9213-cmd:nc -N 127.0.0.1 {t.getsockname()[1]}'
        ag = ['-netdev', 'user,id=n0,restrict=on,ipv6=off,'+yon, '-device', 'virtio-net-pci,netdev=n0']
        with ThreadPoolExecutor(1) as havuz:
            sonuc = havuz.submit(hizmet, t, adet)
            try:
                kos(Path(td).resolve(), Path('build/onbellek197_pc'), False, kod,
                    dict.fromkeys(['al', 'yaz'], 16384*adet), ag, 600)
            finally:
                t.close()
            print('SSH', 16384*adet, sonuc.result())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    aktar(1024)
