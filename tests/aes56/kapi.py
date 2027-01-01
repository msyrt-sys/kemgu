"""Bit dilimli AES, GCM ve XTS. Standart vektörler, OpenSSL ve eski bit bit kodla karşılaştırma, bozmalar."""
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.keywrap import aes_key_wrap

sys.path.insert(0, 'tests/ag196')
from boz import dene
import sizinti

D = Path(__file__).resolve().parent
H = bytes.fromhex


def oku(p):
    return Path(p).read_text(encoding='utf-8')


def cagri(ad, *v):
    return ad+'('+','.join(f'hex56("{x.hex()}")' if isinstance(x, bytes) else str(x) for x in v)+')'


def ecb(k, b):
    return Cipher(algorithms.AES(k), modes.ECB()).encryptor().update(b)


def blok_vektor():
    # FIPS-197 Ek C.1 ve C.3. C.2 AES-192'dir, kitaplık onu desteklemez.
    acik = H('00112233445566778899aabbccddeeff')
    for n, c in ((16, '69c4e0d86a7b0430d8cdb78070b4c55a'), (32, '8ea2b7ca516745bfeafc49904b496089')):
        k = bytes(range(n))
        assert ecb(k, acik) == H(c)
        yield cagri('dort56', k, 4*acik, 4*H(c))+'!=0', 21
    rng = random.Random(56)
    for n in (16, 32):
        # Dört şerit farklı, konak OpenSSL.
        k, b = rng.randbytes(n), rng.randbytes(64)
        yield cagri('dort56', k, b, ecb(k, b))+'!=0', 21
    # XTS: IEEE 1619-2007 Ek B vektör 4 (512 bayt) ve konak OpenSSL ile beş sektör.
    k = H('2718281828459045235360287471352631415926535897932384626433832795')
    for anahtar, lba, b in ((k, 0, bytes(range(256))*2), (rng.randbytes(32), 2**32-2, rng.randbytes(2560))):
        c = b''.join(Cipher(algorithms.AES(anahtar), modes.XTS((lba+i).to_bytes(16, 'little')))
                     .encryptor().update(b[512*i:512*i+512]) for i in range(len(b)//512))
        if lba == 0:
            assert c[:16] == H('27a7479befa1d476489f308cd4cfa6e2')
        yield cagri('xts56', anahtar, lba, b, c)+'!=0', 22
    kek, b = rng.randbytes(16), rng.randbytes(32)
    yield cagri('kw56', kek, b, aes_key_wrap(kek, b))+'!=0', 23


def akis_vektor():
    # SP 800-38A F.5.1, CTR-AES128. SSH yolu yalnız 128 bit anahtar kullanır.
    k = H('2b7e151628aed2a6abf7158809cf4f3c')
    iv = H('f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff')
    b = H('6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e51'
          '30c81c46a35ce411e5fbc1191a0a52eff69f2445df4f9b17ad2b417be66c3710')
    c = H('874d6191b620e3261bef6864990db6ce9806f66b7970fdff8617187bb9fffdff'
          '5ae4df3edbd5d35e5b4f09020db03eab1e031dda2fbe03d1792170a0f3009cee')
    assert Cipher(algorithms.AES(k), modes.CTR(iv)).encryptor().update(b) == c
    yield 'değil '+cagri('ctr56', k, iv, b, c), 21
    # GCM belirtimi (McGrew, Viega) sınama 1, 3, 4, 6 ve 16. SP 800-38D'nin başvurduğu takım.
    k = H('feffe9928665731c6d6a8f9467308308')
    p = H('d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a72'
          '1c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b391aafd255')
    a = H('feedfacedeadbeeffeedfacedeadbeefabaddad2')
    iv = H('cafebabefacedbaddecaf888')
    uzun = H('9313225df88406e555909c5aff5269aa6a7a9538534f7da1e4c303d2a318a728c3c0c95156809539fcf0e2429a6b5254'
             '16aedbf5a0de6a57a637b39b')
    for k_, iv_, a_, b_, t in (
            (bytes(16), bytes(12), b'', b'', '58e2fccefa7e3061367f1d57a4e7455a'),
            (k, iv, b'', p, '4d5c2af327cd64a62cf35abd2ba6fab4'),
            (k, iv, a, p[:60], '5bc94fbc3221a5db94fae95ae7121a47'),
            (k, uzun, a, p[:60], '619cc5aefffe0bfa462af43c1699d050'),
            (k*2, iv, a, p[:60], '76fc6ece0f4e1768cddf8853bb2d551b')):
        c = AESGCM(k_).encrypt(iv_, b_, a_)
        assert c[-16:] == H(t)
        yield cagri('gcm56', k_, iv_, a_, b_, c, len(c)-1)+'!=0', 22


def kaynak(modul, ek, vektorler, adet):
    v = '\n'.join(f'    eğer {kosul} {{ ver {rc}; }}' for kosul, rc in vektorler)
    return '\n'.join(oku(p) for p in (modul, D/'ref.kem.in', D/ek)).replace(
        '    // VEKTOREKLE', v).replace('ADET', str(adet))


BLOK = [
    ('kutu', 't45: sabitsüre<dtam64> =t42^t41', 't45: sabitsüre<dtam64> =t42^t40', 11),
    ('ters', 'b3:p.b5^p.b0^p.b2', 'b3:p.b5^p.b0^p.b1', 12),
    ('komsu', '(x>>20)|(x<<44)', '(x>>20)|(x<<43)', 21),
    ('karma', '^d.b3^d.b7', '^d.b3', 21),
    ('satir', '&0xff000000ff000000', '&0xff000000fe000000', 21),
    ('dort_kat', '^q.b2^q.b6^q.b7', '^q.b2^q.b6', 21),
    ('sutun', 'eğer tur==3 { on=b;', 'eğer tur==1 { on=b;', 21),
    ('tur256', 'sozcuk==8 ve i%8==4', 'yanlış', 21),
    ('konum', '&0x87', '&0x86', 22),
    ('sektor', 'konum.a3=sabitsüre_olustur(no+3)', 'konum.a3=sabitsüre_olustur(no+2)', 22),
    ('sarma', 'ifşa(a^0xa6a6a6a6a6a6a6a6)==0', 'doğru', 23),
    ('sil', 'd[i]=sabitsüre_olustur(0 olarak dtam64)', 'd[i]=d[i]', 41),
]
AKIS = [
    ('tasima', 'ver u+((a&~(a+ek))>>63);', 'ver u;', 31),
    ('artis', 's.sayac[1]=a+(adet olarak dtam64);', 's.sayac[1]=a+4;', 31),
]


def main():
    bas = monotonic()
    adet = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    with TemporaryDirectory(dir='build', prefix='aes56-') as td:
        w = Path(td)
        for ad, modul, vektor, bozma in (
                ('blok', 'drivers/blok/aes_xts.kem', blok_vektor, BLOK),
                ('akis', 'drivers/ag/ssh_sifre.kem', akis_vektor, AKIS)):
            v = list(vektor())
            dene(w, ad, kaynak(modul, ad+'.kem.in', v, adet))
            kod = kaynak(modul, ad+'.kem.in', v, 64)
            for k, eski, yeni, rc in bozma:
                assert kod.count(eski) == 1 and eski != yeni, (k, kod.count(eski))
                dene(w, k, kod.replace(eski, yeni), rc)
        sizinti.kapi(w.resolve())
    print('AES56 OK', adet, 'rastgele tur', len(BLOK)+len(AKIS), 'bozma', round(monotonic()-bas, 1), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
