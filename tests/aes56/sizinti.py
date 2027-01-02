"""Etiket maskesi, H, GHASH durumu, akış blokları ve HKDF'nin ara anahtarı iş bitince bellekte kalmamalı: şifreleme, çözme ve ret."""
from hmac import digest
from pathlib import Path
import random
import shutil
import subprocess as sp
import sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

D = Path(__file__).resolve().parent
GCM, TLS, SSH = 'drivers/kripto/aes_gcm.kem', 'drivers/ag/tls_gcm.kem', 'drivers/ag/ssh_sifre.kem'
KARMA, HKDF = 'stdlib/kripto/karma.kem', 'stdlib/kripto/hkdf_sha256.kem'
# (ad, dosya, silinen satır, kalması beklenen iğne)
BOZMA = [
    ('gcm_g', GCM, '    aes_sil64(g);\n', 'maske'),
    ('gcm_h', GCM, '    aes_sil64(h);\n', 'H'),
    ('tls_g', TLS, '    aes_sil64(a);\n', 'maske'),
    ('ssh_w', SSH, '    aes_sil64(w);\n', 'akis'),
    ('ssh_hmac', SSH, '    hmac_sha256_sil(&s.hmac);\n', 'hmac_ic'),
    ('hmac_k', KARMA, '    sha256_sifirla(k);\n', 'hmac_k'),
    ('hkdf_ozet', HKDF, ' o[i] = sabitsüre_olustur(0 olarak dtam32);', 'prk_s'),
    ('hkdf_zincir', KARMA, '    c.zincir = sha256_ilk();\n', 'artan_s'),
    ('hkdf_hmac', HKDF, '    hkdf_karma::hmac_sha256_sil(&h);\n    ver tamam', 'hmac_ic'),
    ('hkdf_prk', 'drivers/kripto/gizli_kdf.kem', '    kripto_sil(prk);\n', 'prk'),
]


def kur(w, ad, bozma=None):
    agac = w/ad
    for p in ('drivers', 'stdlib'):
        shutil.copytree(p, agac/p, ignore=lambda d, a: [x for x in a if not (Path(d)/x).is_dir() and not x.endswith('.kem')])
    if bozma:
        p = agac/bozma[0]
        kod = p.read_text(encoding='utf-8')
        assert kod.count(bozma[1]) == 1, bozma
        p.write_text(kod.replace(bozma[1], '    ver tamam' if bozma[1].endswith('    ver tamam') else ''), encoding='utf-8', newline='')
    shutil.copy(D/'sizinti.kem.in', agac/'s.kem')
    ll = sp.run([Path('build/kemgu').resolve(), '--llvm', 's.kem'], cwd=agac, check=True, capture_output=True, timeout=60).stdout
    (agac/'s.ll').write_bytes(ll)
    sp.run(['clang', '-O2', '-fPIC', '-shared', '-Wl,-Bsymbolic', '-Wno-override-module', '-Iruntime', agac/'s.ll',
            'runtime/kdl_runtime.c', '-lm', '-pthread', '-o', agac/'s.so'], check=True, timeout=120)
    return agac/'s.so'


def ecb(k, b):
    return Cipher(algorithms.AES(k), modes.ECB()).encryptor().update(b)


def artir(j, i, boy):
    u = (int.from_bytes(j[-boy:], 'big')+i) % 256**boy
    return j[:-boy]+u.to_bytes(boy, 'big')


def cevir(b):
    """Sekiz baytın bit sırası ters çevrilmiş hâli, GHASH'in ikinci gösterimi."""
    return int(f'{int.from_bytes(b, "big"):064b}'[::-1], 2).to_bytes(8, 'big')


# Kabuktaki HMAC anahtarı: 1..32.
HMAC = bytes(range(1, 33))


def sikistir(b):
    """SHA-256'nın ilk bloktan sonraki zincir değeri (FIPS 180-4 §6.2.2)."""
    def kok(x, n):  # x'in n'inci dereceden kökünün kesir bölümünün ilk 32 biti
        y = 1 << 72
        while y**n > x << 32*n:
            y = ((n-1)*y+(x << 32*n)//y**(n-1))//n
        return y & 0xffffffff
    asal = [p for p in range(2, 312) if all(p % q for q in range(2, p))]
    don = lambda x, *n: [(x >> i | x << 32-i) & 0xffffffff for i in n]
    w = [int.from_bytes(b[i:i+4], 'big') for i in range(0, 64, 4)]
    for i in range(16, 64):
        (a, c), (d, e) = don(w[i-15], 7, 18), don(w[i-2], 17, 19)
        w.append((w[i-16]+(a ^ c ^ w[i-15] >> 3)+w[i-7]+(d ^ e ^ w[i-2] >> 10)) & 0xffffffff)
    ilk = d = [kok(p, 2) for p in asal[:8]]
    for i in range(64):
        a, b_, c, e, f, g = d[0], d[1], d[2], d[4], d[5], d[6]
        x, y, z = don(e, 6, 11, 25)
        t = d[7]+(x ^ y ^ z)+(e & f ^ ~e & g)+kok(asal[i], 3)+w[i]
        x, y, z = don(a, 2, 13, 22)
        d = [(t+(x ^ y ^ z)+(a & b_ ^ a & c ^ b_ & c)) & 0xffffffff, a, b_, c, (d[3]+t) & 0xffffffff, e, f, g]
    return [(x+y) & 0xffffffff for x, y in zip(ilk, d)]


def igneler(degerler):
    for ad, b in degerler:
        for i in range(0, len(b), 8):
            for x in {b[i:i+8], b[i:i+8][::-1], cevir(b[i:i+8]), cevir(b[i:i+8])[::-1]}:
                yield ad+'='+bytes(255-y for y in x).hex()


def kos(w, so, simge, coz, k, iv, a, b, degerler):
    c = sp.run([w/'sizinti', so, simge, str(coz), *(x.hex() for x in (k, iv, a, b)), *igneler(degerler)],
               check=True, capture_output=True, text=True, timeout=60).stdout.splitlines()
    return int(c[0]), [f'{x} {simge} {len(b)} {coz}' for x in c[1:]]


def sozcuk(b):
    """Büyük uçlu sözcüklerin bu makinenin belleğindeki hâli."""
    return b''.join(b[i:i+4][::-1] for i in range(0, len(b), 4))


def hmac_izleri(k):
    """Dolgulu anahtardan sonraki iki zincir ve son dolgulu anahtar, küçük uçlu sözcüklerle."""
    for ad, x in (('ic', 0x36), ('dis', 0x5c)):
        p = bytes(y ^ x for y in k.ljust(64, b'\0'))
        yield f'hmac_{ad}', b''.join(y.to_bytes(4, 'little') for y in sikistir(p))
        if ad == 'dis':
            yield 'hmac_k', sozcuk(p[:32])


def hkdf(w, so, rng, ayrinti):
    """Çıktı yalnız dönen dizide kalır. PRK, HMAC durumu ve son bloğun verilmeyen ucu hiçbir yerde kalmaz."""
    kalan = []
    for n in (16, 42, 104):
        g, tuz, bilgi = (rng.randbytes(x) for x in (40, 20, 11))
        prk = digest(tuz, g, 'sha256')
        t, o = b'', []
        for i in range(1, n//32+2):
            t = digest(prk, t+bilgi+bytes([i]), 'sha256')
            o.append(t)
        ucu = (n % 32+7)//8*8
        deger = [('prk', prk), ('prk_s', sozcuk(prk)), *hmac_izleri(prk), ('artan', t[ucu:]), ('artan_s', sozcuk(t)[ucu:])]
        for i, x in enumerate(o):
            dolu = min(32, (n-32*i)//8*8)
            deger += [('cikti', x[:dolu]), ('cikti_s', sozcuk(x)[:dolu])]
        igne = [ad+'='+bytes(255-y for y in b[i:i+8]).hex() for ad, b in deger for i in range(0, len(b), 8)]
        c = sp.run([w/'sizinti', so, 's_hkdf', '0', *(x.hex() for x in (g, tuz, bilgi, bytes(n))), *igne],
                   check=True, capture_output=True, text=True, timeout=60)
        yerler, c = c.stderr, c.stdout.splitlines()
        assert int(c[0]) == n, c[0]
        adet = n//32*4+n % 32//8
        assert c.count('cikti öbek') >= adet, ('dönen çıktı görülmedi', n, c)
        for _ in range(adet):
            c.remove('cikti öbek')
        kalan += [f'{x} s_hkdf {n}' for x in c[1:]]
        if c[1:] and ayrinti:
            print(yerler, file=sys.stderr)   # izin hangi eşlemede kaldığı
    return 3, kalan


def dene(w, so, simgeler=('s_gcm', 's_tls', 's_ssh', 's_hkdf')):
    rng = random.Random(56)
    kalan = []
    adet = 0
    for simge in simgeler:
        if simge == 's_hkdf':
            a, k = hkdf(w, so, rng, so.parent.name == 'saglam')
            adet += a
            kalan += k
            continue
        for n, niv in ((16, 12), (200, 12), (100, 20)):
            k, iv, a, b = (rng.randbytes(t) for t in (16, niv, 5, n))
            if simge == 's_ssh':
                iv, b = iv.ljust(16, b'\5')[:16], rng.randbytes(n//16*16)
                deger = [('akis', ecb(k, artir(iv, i, 16))) for i in range(min(4, n//16))]
                deger += hmac_izleri(HMAC)
                for coz in range(1+(n == 16)):
                    boy, iz = kos(w, so, simge, coz, k, iv, a, b, deger)
                    assert boy == len(b)+32*(1-coz), boy
                    kalan += iz
                    adet += 1
                continue
            if simge == 's_tls' and niv != 12:
                continue
            j = iv+b'\0\0\0\1'
            if niv != 12:
                # J0 = GHASH(IV). Sıfır metnin akışı J0+1'in AES'idir, geri çözülür.
                j = artir(Cipher(algorithms.AES(k), modes.ECB()).decryptor().update(AESGCM(k).encrypt(iv, bytes(16), b'')[:16]), -1, 4)
            c = AESGCM(k).encrypt(iv, b, a)
            maske = ecb(k, j)
            deger = [('maske', maske), ('H', ecb(k, bytes(16))), ('ozet', bytes(x ^ y for x, y in zip(c[-16:], maske)))]
            deger += [('akis', ecb(k, artir(j, i, 4))) for i in range(1, min(4, n//16+1))]
            if niv != 12:
                deger.append(('J0', j))
            # Retle dönen çözmede beklenen etiketin kendisi de sahte ileti üretir. Bozulan yarı girdiden farklıdır.
            bozuk = c[:-16]+bytes(x ^ 255 for x in c[-16:])
            for coz, girdi, beklenen, ek in ((0, b, n+16, []), (1, c, n, []), (1, bozuk, 0, [('etiket', c[-16:])])):
                boy, iz = kos(w, so, simge, coz, k, iv, a, girdi, deger+ek)
                assert boy == beklenen, (simge, n, coz, boy)
                kalan += iz
                adet += 1
    return adet, kalan


def kapi(w):
    if sys.platform != 'linux':
        print('bellek artığı taraması yalnız Linux konağında yapılır, bu konakta YAPILMADI')
        return
    sp.run(['clang', '-O1', '-Wall', '-Wextra', D/'sizinti.c', '-o', w/'sizinti', '-ldl', '-Wl,-z,now'], check=True, timeout=60)
    adet, kalan = dene(w, kur(w, 'saglam'))
    assert not kalan, kalan
    for ad, dosya, satir, beklenen in BOZMA:
        simge = {GCM: 's_gcm', TLS: 's_tls', SSH: 's_ssh', KARMA: 's_ssh'}.get(dosya) if not ad.startswith('hkdf') else 's_hkdf'
        _, kalan = dene(w, kur(w, ad, (dosya, satir)), (simge,))
        assert any(x.startswith(beklenen+' ') for x in kalan), (ad, kalan)
        print(ad, 'kalan iz', len(kalan))
    print('bellek artığı yok', adet, 'işlem', len(BOZMA), 'bozma')
