"""G6 için ham FAT32 imajı ve ayrı imzalı, son sıfırları atılmış KEMRAM1."""
import argparse
import os
from hashlib import sha256
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

AZAMI = 128 << 20
TEL = (16 << 20) - 4096


def kisa(ad):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,8}(?:\.[a-zA-Z0-9_-]{1,3})?', ad):
        raise ValueError(f'FAT 8.3 adı gerekli: {ad}')
    kok, _, ek = ad.upper().partition('.')
    return (kok.ljust(8) + ek.ljust(3)).encode('ascii')


def olustur(dizin, arm=False):
    # mkfs yalnız bu süreçte oluşturulan boş dosyayı görür. Küme = 1 sektör.
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2]/'build') as tmp:
        hedef = Path(tmp)/'ram.img'
        subprocess.run(['mkfs.fat', '-C', '-F', '32', '-s', '1', str(hedef), '65536'],
                       check=True, stdout=subprocess.DEVNULL)
        b = bytearray(hedef.read_bytes())
    ayr, = struct.unpack_from('<H', b, 14)
    fs, = struct.unpack_from('<I', b, 36)
    ilk = ayr + 2*fs
    son = len(b)//512 - ilk + 2
    bos = 2

    def ayir(n):
        nonlocal bos
        adet = (n + 511)//512
        if not adet:
            return 0
        bas = bos
        bos += adet
        if bos > son or (ilk + bos - 2)*512 > TEL:
            raise ValueError('RAM diski aktarım sınırı aşıldı')
        for i in range(bas, bos):
            for fat in (ayr, ayr+fs):
                struct.pack_into('<I', b, fat*512+i*4, i+1 if i+1 < bos else 0x0fffffff)
        return bas

    def yaz(k, veri):
        p = (ilk+k-2)*512
        b[p:p+len(veri)] = veri

    def kayit(ad, k, n=0, tur=16):
        return struct.pack('<11sB8xH2xHHI', ad, tur, k >> 16, 33, k & 65535, n)

    def ekle(yol, ust):
        yollar = sorted(yol.iterdir())
        adlar = [kisa(p.name) for p in yollar]
        if len(set(adlar)) != len(adlar):
            raise ValueError('FAT ad çakışması')
        bas = ayir(32*(len(yollar) + 3))
        veri = bytearray()
        if ust:
            veri += kayit(b'.          ', bas) + kayit(b'..         ', 0 if ust == 2 else ust)
        for p, ad in zip(yollar, adlar):
            if p.is_symlink():
                raise ValueError('Bağ kabul edilmez')
            if p.is_dir():
                veri += kayit(ad, ekle(p, bas))
            elif p.is_file():
                n = p.stat().st_size
                k = ayir(n)
                with p.open('rb') as f:
                    icerik = f.read(n+1)
                if len(icerik) != n:
                    raise ValueError('Dosya boyu değişti')
                if n:
                    yaz(k, icerik)
                veri += kayit(ad, k, n, 32)
            else:
                raise ValueError('Normal dosya gerekli')
        yaz(bas, veri)
        return bas

    ekle(dizin, 0)
    if arm:
        # OEM alanı bu ek FAT32 bölümünün yalnız RAM üzerinde değişeceğini belirtir.
        for sektor in (0, 6):
            bas = sektor*512+3
            b[bas:bas+8] = b'KEMRAM73'
    for sektor in (1, 7):
        struct.pack_into('<II', b, sektor*512+488, son-bos, bos)
    return bytes(b)


def oku(kaynak):
    if kaynak.is_symlink():
        raise ValueError('Bağ kabul edilmez')
    if kaynak.is_dir():
        return olustur(kaynak)
    if not kaynak.is_file():
        raise ValueError('Normal imaj dosyası gerekli')
    with kaynak.open('rb') as f:
        b = f.read(AZAMI+1)
    if not (1024 <= len(b) <= AZAMI and len(b)%512 == 0 and b[510:512] == b'\x55\xaa'
            and struct.unpack_from('<H', b, 11)[0] == 512 and b[17:19] == bytes(2)
            and struct.unpack_from('<I', b, 32)[0]*512 == len(b)):
        raise ValueError('Ham FAT32 imajı gerekli')
    return b


def paket(kaynak, anahtar, surum):
    b = oku(kaynak)
    # Açılmış uzunluk da imzalıdır. Atılan baytların tamamı sıfırdır.
    veri = struct.pack('<Q', len(b)) + b.rstrip(b'\0')
    if len(veri) > TEL:
        raise ValueError('KEMGU.RD gövde sınırı aşıldı')
    baslik = struct.pack('<8sHHIQQ32s', b'KEMRAM1', 1, 62, 0, surum, len(veri), sha256(veri).digest())
    with anahtar.open('rb') as f:
        imza = Ed25519PrivateKey.from_private_bytes(f.read(33)).sign(baslik)
    return baslik + imza + veri


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('imaj', type=Path)
    p.add_argument('--arm', action='store_true', help='ARM64 ek bölümü için KEMRAM73 işareti')
    a = p.parse_args()
    if not a.dizin.is_dir() or a.dizin.is_symlink():
        p.error('Normal dizin gerekli')
    veri = olustur(a.dizin, a.arm)
    with os.fdopen(os.open(a.imaj, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'wb') as f:
        f.write(veri)
