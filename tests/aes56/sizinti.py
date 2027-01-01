"""Etiket maskesi, H, GHASH durumu ve akış blokları iş bitince bellekte kalmamalı: şifreleme, çözme ve ret."""
from pathlib import Path
import random
import shutil
import subprocess as sp
import sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

D = Path(__file__).resolve().parent
GCM, TLS, SSH = 'drivers/kripto/aes_gcm.kem', 'drivers/ag/tls_gcm.kem', 'drivers/ag/ssh_sifre.kem'
# (ad, dosya, silinen satır, kalması beklenen iğne)
BOZMA = [
    ('gcm_g', GCM, '    aes_sil64(g);\n', 'maske'),
    ('gcm_h', GCM, '    aes_sil64(h);\n', 'H'),
    ('tls_g', TLS, '    aes_sil64(a);\n', 'maske'),
    ('ssh_w', SSH, '    aes_sil64(w);\n', 'akis'),
]


def kur(w, ad, bozma=None):
    agac = w/ad
    for p in ('drivers', 'stdlib'):
        shutil.copytree(p, agac/p, ignore=lambda d, a: [x for x in a if not (Path(d)/x).is_dir() and not x.endswith('.kem')])
    if bozma:
        p = agac/bozma[0]
        kod = p.read_text(encoding='utf-8')
        assert kod.count(bozma[1]) == 1, bozma
        p.write_text(kod.replace(bozma[1], ''), encoding='utf-8', newline='')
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


def igneler(degerler):
    for ad, b in degerler:
        for i in range(0, len(b), 8):
            for x in {b[i:i+8], b[i:i+8][::-1], cevir(b[i:i+8]), cevir(b[i:i+8])[::-1]}:
                yield ad+'='+bytes(255-y for y in x).hex()


def kos(w, so, simge, coz, k, iv, a, b, degerler):
    c = sp.run([w/'sizinti', so, simge, str(coz), *(x.hex() for x in (k, iv, a, b)), *igneler(degerler)],
               check=True, capture_output=True, text=True, timeout=60).stdout.splitlines()
    return int(c[0]), [f'{x} {simge} {len(b)} {coz}' for x in c[1:]]


def dene(w, so, simgeler=('s_gcm', 's_tls', 's_ssh')):
    rng = random.Random(56)
    kalan = []
    adet = 0
    for simge in simgeler:
        for n, niv in ((16, 12), (200, 12), (100, 20)):
            k, iv, a, b = (rng.randbytes(t) for t in (16, niv, 5, n))
            if simge == 's_ssh':
                iv, b = iv.ljust(16, b'\5')[:16], rng.randbytes(n//16*16)
                deger = [('akis', ecb(k, artir(iv, i, 16))) for i in range(min(4, n//16))]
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
    sp.run(['clang', '-O1', '-Wall', '-Wextra', D/'sizinti.c', '-o', w/'sizinti', '-ldl'], check=True, timeout=60)
    adet, kalan = dene(w, kur(w, 'saglam'))
    assert not kalan, kalan
    for ad, dosya, satir, beklenen in BOZMA:
        simge = {GCM: 's_gcm', TLS: 's_tls', SSH: 's_ssh'}[dosya]
        _, kalan = dene(w, kur(w, ad, (dosya, satir)), (simge,))
        assert any(x.startswith(beklenen+' ') for x in kalan), (ad, kalan)
        print(ad, 'kalan iz', len(kalan))
    print('bellek artığı yok', adet, 'işlem', len(BOZMA), 'bozma')
