"""Sabit ve tohumlu P-256 noktaları, ortak sır ve ECDSA için OpenSSL tabanlı kâhin."""

import argparse
from hashlib import sha256
from pathlib import Path
import random
import subprocess

from cryptography.hazmat.primitives.asymmetric import ec, utils
from cryptography.hazmat.primitives import serialization, hashes

N = int('ffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551', 16)


def dizi(b):
    return '[' + ','.join(f'sabitsüre_olustur({x} olarak dtam8)' for x in b) + ']'


def acik(k):
    return k.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)


def kaynak(modul):
    rng = random.Random(37003)
    s = [f'kullan {modul}::{{ p256_acik,p256_ortak,p256_dogrula }};']
    s.append('''işlev esit(a: Dizi<sabitsüre<dtam8>>,b: Dizi<sabitsüre<dtam8>>) -> mantıksal {
    eğer dizi_boyut(a)!=dizi_boyut(b) { ver yanlış; }
    değişken i: tam32=0;
    iken i<dizi_boyut(a) { eğer ifşa(a[i])!=ifşa(b[i]) { ver yanlış; } i=i+1; }
    ver doğru;
}
işlev vektor(k: Dizi<sabitsüre<dtam8>>, b: Dizi<sabitsüre<dtam8>>, p: Dizi<sabitsüre<dtam8>>, ortak: Dizi<sabitsüre<dtam8>>) -> mantıksal {
    eşleş p256_acik(k) { hata(e)=>{ver yanlış;} tamam(r)=>{eğer değil esit(r,b) { ver yanlış; }} }
    eşleş p256_ortak(k,p) { hata(e)=>{ver yanlış;} tamam(r)=>{ver esit(r,ortak);} }
}
işlev main() -> tam32 {''')
    for i, k in enumerate([1, 2, N - 1] + [rng.randrange(1, N) for _ in range(4)], 1):
        o = ec.derive_private_key(k, ec.SECP256R1())
        p = ec.derive_private_key(rng.randrange(1, N), ec.SECP256R1())
        parametre = (k.to_bytes(32, 'big'), acik(o), acik(p), o.exchange(ec.ECDH(), p.public_key()))
        s.append(f'    eğer değil vektor({",".join(dizi(x) for x in parametre)}) {{ ver {i}; }}')
        ozet = sha256(bytes([i])).digest()
        r, imza = utils.decode_dss_signature(o.sign(ozet, ec.ECDSA(utils.Prehashed(hashes.SHA256()))))
        test = f'p256_dogrula({dizi(acik(o))},{dizi(ozet)},{dizi(r.to_bytes(32, "big"))},'
        s.append(f'    eğer değil {test}{dizi(imza.to_bytes(32, "big"))}) {{ ver {20+i}; }}')
        s.append(f'    eğer {test}{dizi(bytes(32))}) {{ ver {40+i}; }}')
    for i, k in enumerate((0, N), 51):
        s.append(f'    eşleş p256_acik({dizi(k.to_bytes(32, "big"))}) {{ hata(e)=>{{}} tamam(v)=>{{ver {i};}} }}')
    bozuk_nokta = bytes([4]) + bytes(64)
    s.append(f'    eşleş p256_ortak({dizi((1).to_bytes(32,"big"))},{dizi(bozuk_nokta)}) {{ hata(e)=>{{}} tamam(v)=>{{ver 53;}} }}')
    s.append('    ver 0;\n}')
    return '\n'.join(s) + '\n'


def kos(derleyici, sabotaj):
    w = Path('build/dalga37')
    w.mkdir(parents=True, exist_ok=True)
    modul = 'drivers::kripto::p256'
    if sabotaj:
        yol = w/'p256_vektor_sabotaj.kem'
        kod = Path('drivers/kripto/p256.kem').read_text(encoding='utf-8')
        once = 'p256_nokta_sec(r,d,toplam,bit);'
        assert kod.count(once) == 1
        yol.write_text(kod.replace(once,'p256_nokta_sec(r,d,toplam,bit^p256_ct(1));'),encoding='utf-8')
        modul = 'build::dalga37::p256_vektor_sabotaj'
    ad = f'p256-vektor-{Path(derleyici).stem}-{int(sabotaj)}'
    kem, ll, elf = (w/f'{ad}{son}' for son in ('.kem', '.ll', ''))
    kem.write_text(kaynak(modul), encoding='utf-8')
    with ll.open('wb') as f:
        subprocess.run([derleyici,'--llvm',kem],stdout=f,check=True)
    subprocess.run(['clang','-O2',ll,'build/kdl_runtime.o','build/kdl_runtime_mmio.o','-o',elf],check=True)
    sonuc = subprocess.run([elf],timeout=90,check=False)
    print(f'P-256 vektörleri {derleyici} rc={sonuc.returncode}', flush=True)
    return sonuc.returncode


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    a = p.parse_args()
    raise SystemExit(kos(a.derleyici,a.sabotaj))
