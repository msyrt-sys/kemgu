"""stdlib SHA-256, HMAC ve HKDF: FIPS 180-4, RFC 4231 ve RFC 5869 vektörleri, hashlib ile rastgele ve her bölünmede eşlik, bozmalar.

  kapi.py                 kapı
  kapi.py eski REV ADET   o sürümün sha256_bayt, hmac_sha256 ve HKDF'siyle ADET rastgele örnekte eşlik
"""
import ctypes as C
import hashlib
import hmac
import io
import random
import subprocess as sp
import sys
import tarfile
import time
from pathlib import Path
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
KARMA = Path('stdlib/kripto/karma.kem')
HKDF = Path('stdlib/kripto/hkdf_sha256.kem')
KITAP = 'stdlib/kripto'
# FIPS 180-4 örnekleri (NIST "Examples with Intermediate Values") ve boş ileti.
OZET = [
    (b'', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
    (b'abc', 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'),
    (b'abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq',
     '248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1'),
    (b'abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu',
     'cf5b16a778af8380036ce59e7b0492370b249b11e8f07a51afac45037afee9d1'),
    (b'a'*1000000, 'cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0'),
]
# RFC 4231 §4. Beşincinin etiketi 128 bite kesiktir.
ETIKET = [
    (b'\x0b'*20, b'Hi There', 'b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7'),
    (b'Jefe', b'what do ya want for nothing?', '5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843'),
    (b'\xaa'*20, b'\xdd'*50, '773ea91e36800e46854db8ebd09181a72959098b3ef8c122d9635514ced565fe'),
    (bytes(range(1, 26)), b'\xcd'*50, '82558a389a443c0ea4cc819899f2083a85f0faa3e578f8077a2e3ff46729665b'),
    (b'\x0c'*20, b'Test With Truncation', 'a3b6167473100ee06e0c796c2955552b'),
    (b'\xaa'*131, b'Test Using Larger Than Block-Size Key - Hash Key First',
     '60e431591ee0b67f0d8a26aacbf5b77f8e0bc6213728c5140546040f0ee37f54'),
    (b'\xaa'*131, b'This is a test using a larger than block-size key and a larger than block-size data. '
     b'The key needs to be hashed before being used by the HMAC algorithm.',
     '9b09ffa71b942fcb27635fbcd5b0e944bfdc63644f0713938a7f51535c3a35e2'),
]
# RFC 5869 A.1-3: girdi, tuz, bilgi, PRK, çıktı.
TURET = [
    (b'\x0b'*22, bytes(range(13)), bytes(range(0xf0, 0xfa)),
     '077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad7c2b3e5',
     '3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865'),
    (bytes(range(80)), bytes(range(0x60, 0xb0)), bytes(range(0xb0, 0x100)),
     '06a6b88c5853361a06104c9ceb35b45cef760014904671014a193f40c15fc244',
     'b11e398dc80327a1c8e7f78c596a49344f012eda2d4efad8a050cc4c19afa97c59045a99cac7827271cb41c65e590e09'
     'da3275600c2f09b8367793a9aca3db71cc30c58179ec3e87c14c01d5c1f3434f1d87'),
    (b'\x0b'*22, b'', b'', '19ef24a32c717b167f33a91d6f648bdf96596776afdb6377ac434c1c293ccb04',
     '8da4e775a563c18f715f802a063c5a31b8a11f5c5ee1879ec3454e5f3c738d2d9d201395faa4b61a96c8'),
]
# (ad, eski, yeni): her biri kapıyı kırmızıya çevirmeli.
BOZMA = [
    ('tur_sabiti', '0xC67178F2 + w15', '0xC67178F3 + w15'),
    ('zincir', '    s.d = s.d + d;\n', '    s.d = d;\n'),
    ('dolgu_siniri', 'eğer j > 14 {', 'eğer j > 13 {'),
    ('bit_ust', 'w[14] = z ^ ((bit >> 32) olarak dtam32);', 'w[14] = z;'),
    ('dis_dolgu', '^ 0x6A6A6A6A', '^ 0x6A6A6A6B'),
    ('uzun_anahtar', 'eğer an > 64 {', 'eğer an > 63 {'),
    ('dis_boy', 'c.boy = 96;', 'c.boy = 32;'),
    ('acik_yarim', '            değişken v: sabitsüre<dtam32> = z ^ (veri[i] olarak dtam32);\n            eğer j % 4 > 0',
     '            değişken v: sabitsüre<dtam32> = z ^ (veri[i] olarak dtam32);\n            eğer j % 4 > 1'),
]
HKDF_BOZMA = [
    ('hkdf_sayac', '(bas / 32 + 1)', '(bas / 64 + 1)'),
    ('hkdf_zincir', 'eğer bas > 0 {', 'eğer bas > 32 {'),
    ('hkdf_bilgi', 'hkdf_karma::sha256_ekle(&değişken c, bilgi, 0, dizi_boyut(bilgi));', ''),
    ('hkdf_bayt', '(24 - 8 * (i % 4))', '(24 - 8 * (i % 3))'),
    ('hkdf_anahtar', 'hmac_sha256_kur(prk, dizi_boyut(prk))', 'hmac_sha256_kur(prk, 32)'),
    ('hkdf_prk_boyu', 'dizi_boyut(prk) < 32', 'dizi_boyut(prk) < 31'),
    ('hkdf_cikti_boyu', 'n > 8160', 'n > 8161'),
]


class Dizi(C.Structure):
    _fields_ = [('v', C.c_void_p), ('n', C.c_int), ('kap', C.c_int), ('en', C.c_int), ('b', C.c_void_p)]


def dizi(b, en=1):
    t = (C.c_uint8*max(1, len(b))).from_buffer_copy(b or b'\0')
    d = Dizi(C.addressof(t), len(b)//en, len(b)//en, en, None)
    d.tut = t
    return d


class Kitap:
    def __init__(self, yol):
        self.h = C.CDLL(str(yol))
        self.h.kdl_bolge_olustur.restype = C.c_void_p
        self.h.kdl_bolge_serbest.argtypes = [C.c_void_p]

    def cagir(self, ad, *a, bayt=False):
        f = getattr(self.h, ad)
        f.restype = C.POINTER(Dizi)
        b = self.h.kdl_bolge_olustur()
        d = f(C.c_void_p(b), *(C.byref(x) if isinstance(x, Dizi) else x for x in a)).contents
        assert d.en == 1 if bayt else (d.n, d.en) == (8, 4), (ad, d.n, d.en)
        s = C.string_at(d.v, d.n) if bayt else b''.join(x.to_bytes(4, 'big') for x in C.cast(d.v, C.POINTER(C.c_uint32))[:8])
        self.h.kdl_bolge_serbest(b)
        return s

    def sha(self, m):
        return self.cagir('s_sha', dizi(m), len(m))

    def hmac(self, k, m):
        return self.cagir('s_hmac', dizi(k), len(k), dizi(m), len(m))

    def cikar(self, tuz, girdi):
        return self.cagir('s_cikar', dizi(tuz), dizi(girdi), bayt=True)

    def genislet(self, prk, bilgi, n):
        return self.cagir('s_genislet', dizi(prk), dizi(bilgi), n, bayt=True)

    def parca(self, m, kesim, kip, k=None):
        v, a = dizi(m), dizi(m)
        p = dizi(b''.join(x.to_bytes(4, sys.byteorder) for x in (0, *kesim, len(m))), 4)
        return self.cagir('s_parca', v, a, p, kip) if k is None else self.cagir('s_mparca', dizi(k), v, a, p, kip)


def kur(w, ad, bozma=None, rev=None):
    agac = w/ad
    agac.mkdir()
    if rev:
        tarfile.open(fileobj=io.BytesIO(sp.check_output(['git', 'archive', rev, KITAP]))).extractall(agac, filter='data')
    else:
        (agac/KITAP).mkdir(parents=True)
        kod = {p: p.read_text(encoding='utf-8') for p in (KARMA, HKDF)}
        if bozma:
            hedef = HKDF if ad.startswith('hkdf_') else KARMA
            assert kod[hedef].count(bozma[0]) == 1 and bozma[0] != bozma[1], (ad, kod[hedef].count(bozma[0]))
            kod[hedef] = kod[hedef].replace(*bozma)
        for p, k in kod.items():
            (agac/p).write_text(k, encoding='utf-8', newline='')
    yuz = (D/'ozet.kem.in').read_text(encoding='utf-8')
    if rev and 'hmac: işlev' in (agac/HKDF).read_text(encoding='utf-8'):
        # D-1758'den önce HKDF sağlayıcı işlevini parametre olarak alırdı.
        yuz = yuz.replace('_cikar(t, g)', '_cikar(hmac_sha256, t, g)').replace('_genislet(p, b, n)', '_genislet(hmac_sha256, p, b, n)')
    (agac/'s.kem').write_text(yuz.split('// PARCA:')[0] if rev else yuz, encoding='utf-8', newline='')
    (agac/'s.ll').write_bytes(sp.run([Path('build/kemgu').resolve(), '--llvm', 's.kem'], cwd=agac, check=True,
                                     capture_output=True, timeout=60).stdout)
    sp.run(['clang', '-O2', '-fPIC', '-shared', '-Wl,-Bsymbolic', '-Wno-override-module', '-Iruntime', agac/'s.ll',
            'runtime/kdl_runtime.c', '-lm', '-pthread', '-o', agac/'s.so'], check=True, timeout=120)
    return Kitap(agac/'s.so')


def vektor(s):
    for m, o in OZET:
        assert s.sha(m).hex() == o, ('FIPS 180-4', len(m))
    for i, (k, m, e) in enumerate(ETIKET):
        assert s.hmac(k, m).hex()[:len(e)] == e, ('RFC 4231', i+1)
    for i, (g, t, b, p, o) in enumerate(TURET):
        assert s.cikar(t, g).hex() == p, ('RFC 5869 PRK', i+1)
        assert s.genislet(bytes.fromhex(p), b, len(o)//2).hex() == o, ('RFC 5869', i+1)
    assert s.genislet(bytes(31), b'', 32) == s.genislet(bytes(32), b'', 8161) == s.genislet(bytes(32), b'', -1) == b'\0', 'HKDF sınırı'
    assert s.genislet(bytes(32), b'', 0) == b'', 'HKDF boş çıktı'


def boylar(rng, adet):
    for i in range(adet):
        yield rng.randrange(1000, 200000) if i % 500 == 499 else rng.randrange(301)


def turet(prk, bilgi, n):
    """RFC 5869 §2.3, Python'un hmac'iyle."""
    t = c = b''
    for i in range(1, n//32+2):
        t = hmac.digest(prk, t+bilgi+bytes([i % 256]), 'sha256')
        c += t
    return c[:n]


def turet_esle(s, rng, adet, eski=None):
    for i in range(adet):
        g, t, b = (rng.randbytes(rng.randrange(u)) for u in (200, 150, 150))
        n = rng.randrange(8161) if i % 50 == 49 else rng.randrange(200)
        p = s.cikar(t, g)
        # Genişletme PRK'yi 32 bayttan uzun da kabul eder.
        k = p+rng.randbytes(rng.choice((0, 0, 1, 32, 33, 70)))
        o = s.genislet(k, b, n)
        assert p == hmac.digest(t, g, 'sha256'), ('PRK', len(t), len(g))
        assert o == turet(k, b, n), ('HKDF', len(k), len(b), n)
        if eski:
            assert eski.cikar(t, g) == p and eski.genislet(k, b, n) == o, ('eski HKDF', len(k), len(b), n)


def esle(s, rng, adet, eski=None):
    for n in boylar(rng, adet):
        m, k = rng.randbytes(n), rng.randbytes(rng.randrange(150))
        o, e = s.sha(m), s.hmac(k, m)
        assert o == hashlib.sha256(m).digest(), ('özet', n)
        assert e == hmac.digest(k, m, 'sha256'), ('etiket', len(k), n)
        if eski:
            assert eski.sha(m) == o and eski.hmac(k, m) == e, ('eski', len(k), n)


def bolunme(s, rng, enb):
    """Her boyun her kesim noktası, üç giriş türünde. Sonra çok parçalı büyük iletiler."""
    adet = 0
    for n in range(enb+1):
        m, k = rng.randbytes(n), rng.randbytes(1+n % 90)
        o, e = hashlib.sha256(m).digest(), hmac.digest(k, m, 'sha256')
        for c in range(n+1):
            assert s.parca(m, [c], c % 3) == o, ('bölünme', n, c)
            adet += 1
        for kip in range(3):
            c = sorted(rng.randrange(n+1) for _ in range(rng.randrange(6)))
            assert s.parca(m, c, kip) == o, ('bölünme', n, c, kip)
            assert s.parca(m, c, kip, k) == e, ('hmac bölünme', n, c, kip)
            adet += 2
    return adet


def sina(s, adet, enb):
    rng = random.Random(56)
    vektor(s)
    esle(s, rng, adet)
    turet_esle(s, rng, adet//4)
    b = bolunme(s, rng, enb)
    # 2^29 bayt ve bir fazlası: bit sayısı 32 biti aşar.
    m = rng.randbytes(1 << 20)
    o = hashlib.sha256()
    for _ in range(512):
        o.update(m)
    o.update(m[:1])
    assert s.cagir('s_uzun', dizi(m), 512) == o.digest(), 'bit sayısı'
    return b


def main():
    if sys.platform != 'linux':
        print('SHA-256 eşlik sınaması yalnız Linux konağında yapılır, bu konakta YAPILMADI')
        return
    bas = time.monotonic()
    with TemporaryDirectory(dir='build', prefix='sha56-') as td:
        w = Path(td).resolve()
        s = kur(w, 'saglam')
        if sys.argv[1:2] == ['eski']:
            eski = kur(w, 'eski', rev=sys.argv[2])
            esle(s, random.Random(1), int(sys.argv[3]), eski)
            turet_esle(s, random.Random(2), int(sys.argv[3]), eski)
            print('eskiyle aynı', sys.argv[3], 'örnek')
            return
        b = sina(s, 2000, 300)
        for ad, *bozma in BOZMA+HKDF_BOZMA:
            try:
                sina(kur(w, ad, bozma), 300, 70)
            except AssertionError as e:
                print(ad, 'yakalandı:', *e.args)
            else:
                raise SystemExit(ad+' bozması yakalanmadı')
    print('SHA56 OK', b, 'bölünme', len(BOZMA+HKDF_BOZMA), 'bozma', round(time.monotonic()-bas, 1), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Denetimler açık olmalı')
    main()
