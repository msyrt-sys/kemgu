"""NIST ve RFC sonuçlarını KEMGU hesaplarından bağımsız doğrula."""

import argparse
import hashlib
import hmac
from pathlib import Path
import random
import re
import struct
import subprocess

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.poly1305 import Poly1305

KONUK = Path(__file__).with_name('dalga36_kripto_konuk.kem.in')
STDLIB = Path('stdlib/kripto')
KISA_NONCE = bytes.fromhex('000000000000004a00000000')
METIN = (b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip "
         b'for the future, sunscreen would be it.')
HMAC_RFC = (
    (b'\x0b' * 20, b'Hi There'),
    (b'Jefe', b'what do ya want for nothing?'),
    (b'\xaa' * 20, b'\xdd' * 50),
    (bytes(range(1, 26)), b'\xcd' * 50),
    (b'\x0c' * 20, b'Test With Truncation'),
    (b'\xaa' * 131, b'Test Using Larger Than Block-Size Key - Hash Key First'),
    (b'\xaa' * 131, b'This is a test using a larger than block-size key and a larger than '
     b'block-size data. The key needs to be hashed before being used by the HMAC algorithm.'),
)


def dizi(veri, gen=8):
    if not veri:
        return 'k36_bos8()' if gen == 8 else 'k36_yeni32(0)'
    if gen != 8:
        veri = struct.unpack(f'<{len(veri)//4}I', veri)
    return '[' + ','.join(f'sabitsüre_olustur(0x{x:x} olarak dtam{gen})' for x in veri) + ']'


def chacha(key, nonce, ctr, data):
    # Aynı 16 baytlık başlangıç durumu. Bu vektörlerde sayaç taşmaz.
    stream = Cipher(algorithms.ChaCha20(key, struct.pack('<I', ctr) + nonce), None).encryptor()
    return stream.update(data) + stream.finalize()


def vektorler():
    satirlar, beklenen, bulgular = [], {}, {}

    def ekle(ad, cikti, kod):
        beklenen[ad] = cikti.hex()
        satirlar.append(kod.replace('@', f'"{ad}"'))

    def sha(m, ad):
        ekle(ad, hashlib.sha256(m).digest(),
             f'k36_kelimeler(@,sha256_bayt({dizi(m)},{len(m)}),yanlış);')

    def mac(k, m, ad):
        ekle(ad, hmac.digest(k, m, 'sha256'),
             f'k36_kelimeler(@,hmac_sha256({dizi(k)},{len(k)},{dizi(m)},{len(m)}),yanlış);')

    assert hashlib.sha256(b'abc').hexdigest() == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
    for i, m in enumerate((b'', b'abc', b'abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq')):
        sha(m, f'sha256/fips-{i}')
    assert hmac.digest(*HMAC_RFC[4], 'sha256')[:16].hex() == 'a3b6167473100ee06e0c796c2955552b'
    for i, (k, m) in enumerate(HMAC_RFC, 1):
        mac(k, m, f'hmac256/rfc4231-{i}')
    rng = random.Random(36)
    for n in (1, 55, 56, 63, 64, 65, 127, 128, 257):
        m = rng.randbytes(n)
        sha(m, f'sha256/rastgele-{n}')
        mac(rng.randbytes(n % 150), m, f'hmac256/rastgele-{n}')

    anahtar = bytes(range(32))
    nonce = bytes.fromhex('000000090000004a00000000')
    ekle('chacha/2.1.1', struct.pack('<4I', 0xea2a92f4, 0xcb1cf8ce, 0x4581472e, 0x5881c4bb),
         f'değişken qr: Dizi<sabitsüre<dtam32>>={dizi(struct.pack("<4I", 0x11111111, 0x01020304, 0x9b8d6f43, 0x01234567), 32)};'
         'chacha20_qr(qr,0,1,2,3); k36_kelimeler(@,qr,doğru);')
    blok = chacha(anahtar, nonce, 1, bytes(64))
    assert blok.hex().startswith('10f1e7e4d13b5915500fdd1fa32071c4')
    ekle('chacha/2.3.2', blok, f'k36_chacha(@,{dizi(anahtar, 32)},{dizi(nonce, 32)},1,k36_yeni32(0));')
    for i in range(0, len(METIN), 64):
        m = METIN[i:i+64]
        m += bytes(-len(m) % 4)
        ctr = i//64 + 1
        ekle(f'chacha/2.4.2-{ctr}', chacha(anahtar, KISA_NONCE, ctr, m),
             f'k36_chacha(@,{dizi(anahtar, 32)},{dizi(KISA_NONCE, 32)},{ctr},{dizi(m, 32)});')
    anahtar = bytes(range(0x80, 0xa0))
    nonce = bytes.fromhex('000000000001020304050607')
    otk = chacha(anahtar, nonce, 0, bytes(64))
    assert otk[:32].hex() == '8ad5a08b905f81cc815040274ab29471a833b637e3fd0da508dbb8e2fdd1a646'
    ekle('chacha/2.6.2', otk, f'k36_chacha(@,{dizi(anahtar, 32)},{dizi(nonce, 32)},0,k36_yeni32(0));')

    pkey = bytes.fromhex('85d6be7857556d337f4452fe42d506a80103808afb0db2fd4abff6af4149f51b')
    mesaj = b'Cryptographic Forum Research Group'
    assert Poly1305.generate_tag(pkey, mesaj).hex() == 'a8061dc1305136c6c22b8baf0c0127a9'
    r = int.from_bytes(pkey[:16], 'little') & 0x0ffffffc0ffffffc0ffffffc0fffffff
    ekle('poly1305/2.5.2-clamp', r.to_bytes(16, 'little'),
         f'değişken r: Dizi<sabitsüre<dtam8>>={dizi(pkey[:16])}; poly1305_r_clamp(r); k36_baytlar(@,r);')
    birikim = int.from_bytes(mesaj[:16]+b'\x01', 'little') * r % ((1 << 130) - 5)
    ekle('poly1305/2.5.2-blok', (birikim % (1 << 128)).to_bytes(16, 'little'),
         f'değişken h: Dizi<sabitsüre<dtam32>>=k36_yeni32(4); poly1305_blok_birikim(h,{dizi(r.to_bytes(16, "little"), 32)},'
         f'{dizi(mesaj[:16], 32)}); k36_kelimeler(@,h,doğru);')
    bulgular['poly1305/2.5.2-blok'] = 'C36-002'

    nonce = bytes.fromhex('070000004041424344454647')
    aad = bytes.fromhex('50515253c0c1c2c3c4c5c6c7')
    ref = ChaCha20Poly1305(anahtar).encrypt(nonce, METIN, aad)
    assert ref[-16:].hex() == '1ae10b594f09e26a7e902ecbd0600691'
    # Mevcut arayüzdeki tek ChaCha bloğunda RFC girdisinin ilk 64 baytını dene.
    # İlk 64 baytın şifreli çıktısı RFC ile aynı, etiket bu önek için yeniden hesaplanır.
    etiket = ChaCha20Poly1305(anahtar).encrypt(nonce, METIN[:64], aad)[-16:]
    ekle('aead/2.8.2-ilk-blok', ref[:64],
         'değişken c: Dizi<sabitsüre<dtam32>>=k36_yeni32(16); değişken tag: Dizi<sabitsüre<dtam32>>=k36_yeni32(4);'
         f'aead_chacha20_poly1305_sifrele({dizi(anahtar, 32)},{dizi(nonce, 32)},{dizi(aad, 32)},3,{dizi(METIN[:64], 32)},16,c,tag);'
         ' k36_kelimeler(@,c,doğru);')
    ekle('aead/2.8.2-etiket', etiket, 'k36_kelimeler(@,tag,doğru);')
    bulgular['aead/2.8.2-etiket'] = 'C36-003'
    return satirlar, beklenen, bulgular


def sha512_hkdf_vektorler():
    kod, beklenen = [], {}

    def ekle(ad, deger, ifade):
        beklenen[ad] = deger.hex()
        kod.append(ifade.replace('@', f'"{ad}"'))

    assert hashlib.sha512(b'abc').hexdigest().startswith('ddaf35a193617abacc417349ae204131')
    rng = random.Random(512)
    mesajlar = [b'', b'abc', b'abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmn'
                             b'hijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu']
    mesajlar += [rng.randbytes(n) for n in (1, 111, 112, 127, 128, 129, 257)]
    for i, m in enumerate(mesajlar):
        ekle(f'sha512/{i}', hashlib.sha512(m).digest(), f'k36_baytlar(@,sha512_ozet({dizi(m)}));')
    assert hmac.digest(*HMAC_RFC[4], 'sha512')[:16].hex() == '415fad6271580a531d4179bc891d87a6'
    for i, (k, m) in enumerate((*HMAC_RFC, (rng.randbytes(128), rng.randbytes(128))), 1):
        ekle(f'hmac512/{i}', hmac.digest(k, m, 'sha512'), f'k36_baytlar(@,hmac_sha512({dizi(k)},{dizi(m)}));')

    hkdf = (
        (b'\x0b'*22, bytes(range(13)), bytes(range(0xf0, 0xfa)), 42),
        (bytes(range(80)), bytes(range(0x60, 0xb0)), bytes(range(0xb0, 0x100)), 82),
        (b'\x0b'*22, b'', b'', 42),
        (b'girdi', b'tuz', b'baglam', 8160),
    )
    for i, (girdi, tuz, bilgi, n) in enumerate(hkdf, 1):
        p = hmac.digest(tuz, girdi, 'sha256')
        x = HKDF(algorithm=hashes.SHA256(), length=n, salt=tuz, info=bilgi).derive(girdi)
        if i == 1:
            assert p.hex() == '077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad7c2b3e5'
            assert x.hex() == ('3cb25f25faacd57a90434f64d0362f2a'
                               '2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865')
        ekle(f'hkdf/prk-{i}', p, f'değişken p{i}: Dizi<sabitsüre<dtam8>> = '
             f'hkdf_sha256_cikar({dizi(tuz)},{dizi(girdi)}); k36_baytlar(@,p{i});')
        cikti = 'k36_baytlar(@,x);'
        if n == 8160:
            x = hashlib.sha256(x).digest()
            cikti = 'k36_kelimeler(@,sha256_bayt(x,dizi_boyut(x)),yanlış);'
        ekle(f'hkdf/okm-{i}', x, f'eşleş hkdf_sha256_genislet(p{i},{dizi(bilgi)},{n}) '
             '{ tamam(x)=>{ ' + cikti + ' } hata(e)=>{ k36_cikti(e); } }')
    ekle('hkdf/sinir', b'\x00', '''değişken durum: tam32=0;
eşleş hkdf_sha256_genislet(p1,k36_bos8(),0) { tamam(x)=>{ eğer dizi_boyut(x)!=0 { durum=1; } } hata(e)=>{ durum=2; } }
eşleş hkdf_sha256_genislet(p1,k36_bos8(),8161) { tamam(x)=>{ durum=3; } hata(e)=>{} }
eşleş hkdf_sha256_genislet(k36_bos8(),k36_bos8(),32) { tamam(x)=>{ durum=4; } hata(e)=>{} }
k36_cikti(metin_birlestir("hkdf/sinir ",k36_hex(durum)));
''')
    return kod, beklenen, {}


def yap(w, derleyici, siki, sabotaj, grup, yeni):
    satirlar, beklenen, bulgular = sha512_hkdf_vektorler() if yeni else vektorler()
    if grup:
        satirlar = [kod for ad, kod in zip(beklenen, satirlar, strict=True) if ad.startswith(grup + '/')]
        beklenen = {ad: d for ad, d in beklenen.items() if ad.startswith(grup + '/')}
        bulgular = {ad: d for ad, d in bulgular.items() if ad in beklenen}
    sifre = (STDLIB / 'sifre.kem').read_text(encoding='utf-8')
    if sabotaj and not yeni:
        assert sifre.count('0x61707865') == 1
        sifre = sifre.replace('0x61707865', '0x61707864')
    ortak = (STDLIB / 'karma.kem').read_text(encoding='utf-8') + '\n' + sifre + '\n' + KONUK.read_text(encoding='utf-8')
    if yeni:
        sha512 = (STDLIB / 'sha512.kem').read_text(encoding='utf-8')
        if sabotaj:
            assert sha512.count('0x6a09e667f3bcc908') == 1
            sha512 = sha512.replace('0x6a09e667f3bcc908', '0x6a09e667f3bcc909')
        ortak += '\n' + sha512 + '\n' + (STDLIB / 'hkdf_sha256.kem').read_text(encoding='utf-8')
    kaynak = w / 'vektor.kem'
    kaynak.write_text(ortak + '\nişlev main() -> tam32 {\n' +
                      '\n'.join(satirlar) + '\n k36_cikti("KRIPTO VEKTOR BITTI"); kem_qemu_cik(0); ver 0;\n}\n',
                      encoding='utf-8')
    subprocess.run(['bash', str(KONUK.with_name('dalga36_kripto_derle.sh')), str(w), derleyici,
                    str(kaynak)], check=True, timeout=120)
    q = subprocess.run(['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-display', 'none',
                        '-monitor', 'none', '-serial', 'stdio', '-nic', 'none', '-no-reboot',
                        '-device', 'isa-debug-exit,iobase=0xf4,iosize=0x04', '-kernel', str(w / 'k.elf')],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30, check=False)
    (w / 'seri.log').write_bytes(q.stdout)
    assert q.returncode == 1 and b'KRIPTO VEKTOR BITTI' in q.stdout, (q.returncode, q.stdout[-800:])
    satir = re.compile(rb'(?m)^([a-z0-9./-]+) ([0-9a-f]+)\r?$')
    es = [(ad.decode(), deger.decode()) for ad, deger in satir.findall(q.stdout)]
    gercek = dict(es)
    assert len(es) == len(gercek) and gercek.keys() == beklenen.keys(), (len(es), gercek.keys() ^ beklenen.keys())
    fark = set()
    for ad, hedef in beklenen.items():
        if gercek[ad] != hedef:
            fark.add(ad)
            print(f'{bulgular.get(ad,"BEKLENMEYEN")} {ad} beklenen={hedef} ölçülen={gercek[ad]}', flush=True)
    assert fark == bulgular.keys(), (sorted(fark), sorted(bulgular))
    print(f'{derleyici}: {len(gercek) - len(fark)} vektör geçti, {len(fark)} raporlu sapma', flush=True)
    return int(siki and bool(fark))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--siki', action='store_true')
    p.add_argument('--sabotaj', action='store_true')
    p.add_argument('--grup', choices=('poly1305', 'aead'))
    p.add_argument('--sha512-hkdf', action='store_true')
    a = p.parse_args()
    a.dizin.mkdir(parents=True, exist_ok=True)
    raise SystemExit(yap(a.dizin, a.derleyici, a.siki, a.sabotaj, a.grup, a.sha512_hkdf))
