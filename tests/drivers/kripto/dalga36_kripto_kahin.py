"""NIST ve RFC sonuçlarını KEMGU hesaplarından bağımsız doğrula."""

import argparse
import hashlib
import hmac
from pathlib import Path
import random
import re
import struct
import subprocess
import sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.poly1305 import Poly1305

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from hizlandirici import sec  # noqa: E402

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
    sifreli = chacha(anahtar, KISA_NONCE, 1, METIN)
    assert sifreli.hex() == ('6e2e359a2568f98041ba0728dd0d6981e97e7aec1d4360c20a27afccfd9fae0b'
                             'f91b65c5524733ab8f593dabcd62b3571639d624e65152ab8f530c359f0861d8'
                             '07ca0dbf500d6a6156a38e088a22b65e52bc514d16ccf806818ce91ab7793736'
                             '5af90bbf74a35be6b40b8eedf2785e42874d')
    ekle('chacha/2.4.2', sifreli,
         f'değişken akis: Dizi<sabitsüre<dtam8>>=k37_yeni8({len(METIN)});'
         f'chacha20_akis({dizi(anahtar,32)},{dizi(KISA_NONCE,32)},1,{dizi(METIN)},akis); k36_baytlar(@,akis);')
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
    def uzuvlar(x):
        return struct.pack('<5I', *(x >> (26*i) & 0x3ffffff for i in range(5)))

    ekle('poly1305/2.5.2-blok', uzuvlar(birikim),
         f'değişken h: Dizi<sabitsüre<dtam32>>=k36_yeni32(5); poly1305_blok_birikim(h,{dizi(pkey[:16],32)},'
         f'{dizi(mesaj[:16],32)}); k36_kelimeler(@,h,doğru);')
    # Şekil olarak p ve çevresinde kalan birikimler ve 128 bitlik son toplama.
    for i, (k, m) in enumerate(((pkey, mesaj), (pkey, b''), (b'\x01'+bytes(31), b'\xff'*16),
                                (b'\x02'+bytes(31), b'\xff'*16), (b'\xff'*32, b'\xff'*257))):
        ekle(f'poly1305/etiket-{i}', Poly1305.generate_tag(k, m),
             f'k36_kelimeler(@,poly1305_etiket({dizi(k,32)},{dizi(m)}),doğru);')

    nonce = bytes.fromhex('070000004041424344454647')
    aad = bytes.fromhex('50515253c0c1c2c3c4c5c6c7')
    ref = ChaCha20Poly1305(anahtar).encrypt(nonce, METIN, aad)
    assert ref[-16:].hex() == '1ae10b594f09e26a7e902ecbd0600691'
    assert ref[:-16].hex() == ('d31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d6'
                                '3dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b36'
                                '92ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc'
                                '3ff4def08e4b7a9de576d26586cec64b6116')
    ekle('aead/2.8.2-sifreli', ref[:-16],
         f'değişken c: Dizi<sabitsüre<dtam8>>=k37_yeni8({len(METIN)});'
         f'değişken tag: Dizi<sabitsüre<dtam32>>=k36_yeni32(4);'
         f'aead_chacha20_poly1305_bayt_sifrele({dizi(anahtar,32)},{dizi(nonce,32)},{dizi(aad)},{dizi(METIN)},c,tag);'
         'k36_baytlar(@,c);')
    ekle('aead/2.8.2-etiket', ref[-16:], 'k36_kelimeler(@,tag,doğru);')
    # Bağımsız bilinen şifreli metinle çözme. Negatif şekil çıktı tamponuna yazamaz.
    ekle('aead/2.8.2-coz', METIN,
         f'değişken p: Dizi<sabitsüre<dtam8>>=k37_yeni8({len(METIN)});'
         f'eğer ifşa(aead_chacha20_poly1305_bayt_dogrula({dizi(anahtar,32)},{dizi(nonce,32)},{dizi(aad)},'
         f'{dizi(ref[:-16])},{dizi(ref[-16:],32)},p)) {{ k36_baytlar(@,p); }}')
    ekle('aead/2.8.2-ret', bytes(len(METIN)),
         f'değişken red: Dizi<sabitsüre<dtam8>>=k37_yeni8({len(METIN)});'
         f'eğer değil ifşa(aead_chacha20_poly1305_bayt_dogrula({dizi(anahtar,32)},{dizi(nonce,32)},{dizi(aad)},'
         f'c,{dizi(ref[-16:-1]+bytes([ref[-1]^1]),32)},red)) {{ k36_baytlar(@,red); }}')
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
             f'hkdf_sha256_cikar(hmac_sha256,{dizi(tuz)},{dizi(girdi)}); k36_baytlar(@,p{i});')
        cikti = 'k36_baytlar(@,x);'
        if n == 8160:
            x = hashlib.sha256(x).digest()
            cikti = 'k36_kelimeler(@,sha256_bayt(x,dizi_boyut(x)),yanlış);'
        ekle(f'hkdf/okm-{i}', x, f'eşleş hkdf_sha256_genislet(hmac_sha256,p{i},{dizi(bilgi)},{n}) '
             '{ tamam(x)=>{ ' + cikti + ' } hata(e)=>{ k36_cikti(e); } }')
    ekle('hkdf/sinir', b'\x00', '''değişken durum: tam32=0;
eşleş hkdf_sha256_genislet(hmac_sha256,p1,k36_bos8(),0) { tamam(x)=>{ eğer dizi_boyut(x)!=0 { durum=1; } } hata(e)=>{ durum=2; } }
eşleş hkdf_sha256_genislet(hmac_sha256,p1,k36_bos8(),8161) { tamam(x)=>{ durum=3; } hata(e)=>{} }
eşleş hkdf_sha256_genislet(hmac_sha256,k36_bos8(),k36_bos8(),32) { tamam(x)=>{ durum=4; } hata(e)=>{} }
k36_cikti(metin_birlestir("hkdf/sinir ",k36_hex(durum)));
''')
    for i, (girdi, tuz, bilgi, n) in enumerate(hkdf[:3], 1):
        p = hmac.digest(tuz, girdi, 'sha256')
        x = HKDF(algorithm=hashes.SHA256(), length=n, salt=tuz, info=bilgi).derive(girdi)
        ekle(f'hkdf/eski-prk-{i}', p, f'değişken eski{i}: Dizi<sabitsüre<dtam8>>=k37_yeni8(32);'
             f'eğer hkdf_extract({dizi(tuz)},{len(tuz)},{dizi(girdi)},{len(girdi)},eski{i})==0 '
             f'{{ k36_baytlar(@,eski{i}); }}')
        ekle(f'hkdf/eski-okm-{i}', x, f'değişken okm{i}: Dizi<sabitsüre<dtam8>>=k37_yeni8({n});'
             f'eğer hkdf_expand(eski{i},{dizi(bilgi)},{len(bilgi)},okm{i},{n})==0 {{ k36_baytlar(@,okm{i}); }}')
    return kod, beklenen, {}


def x25519_vektorler(uzun):
    kod, beklenen = [], {}

    def degisim(k, u):
        return X25519PrivateKey.from_private_bytes(k).exchange(X25519PublicKey.from_public_bytes(u))

    def ekle(ad, k, u, hedef=None):
        ad = 'x25519/' + ad
        ref = degisim(k, u)
        if hedef:
            assert hedef == ref.hex()
        beklenen[ad] = ref.hex()
        kod.append(f'eşleş x25519({dizi(k)},{dizi(u)}) {{ tamam(x)=>{{ k36_baytlar("{ad}",x); }} hata(e)=>{{ k36_cikti(e); }} }}')

    taban = b'\x09' + bytes(31)
    vektor = (
        ('a546e36bf0527c9d3b16154b82465edd62144c0ac1fc5a18506a2244ba449ac4',
         'e6db6867583030db3594c1a424b15f7c726624ec26b3353b10a903a6d0ab1c4c',
         'c3da55379de9c6908e94ea4df28d084f32eccf03491c71f754b4075577a28552'),
        ('4b66e9d4d1b4673c5ad22691957d6af5c11b6421e0ea01d42ca4169e7918ba0d',
         'e5210f12786811d3f4b7959d0538ae2c31dbe7106fc03c3efc4cd549c715a493',
         '95cbde9476e8907d7aade45cb4b873f88b595a68799fa152e6f8f7647aac7957'),
    )
    for i, (k, u, hedef) in enumerate(vektor, 1):
        ekle(f'rfc-{i}', bytes.fromhex(k), bytes.fromhex(u), hedef)
    a = bytes.fromhex('77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a')
    b = bytes.fromhex('5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb')
    ekle('alice', a, taban, '8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a')
    ekle('bob', b, taban, 'de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f')
    ortak = '4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742'
    ekle('alice-bob', a, degisim(b, taban), ortak)
    ekle('bob-alice', b, degisim(a, taban), ortak)
    ekle('tur-1', taban, taban, '422c8e7a6227d7bca1350b3e2bb7279f7897b87bb6854b783c60e80311ae3079')
    for i, girdi in enumerate((bytes(32), bytes(31))):
        ad = f'x25519/ret-{i}'
        beklenen[ad] = '00'
        kod.append(f'eşleş x25519({dizi(a)},{dizi(girdi)}) '
                   f'{{ tamam(x)=>{{ k36_cikti("{ad} 01"); }} hata(e)=>{{ k36_cikti("{ad} 00"); }} }}')
    if uzun:
        k = u = taban
        for _ in range(1000):
            k, u = degisim(k, u), k
        assert k.hex() == '684cf59ba83309552800ef566f2f4d3c1c3887c49360e3875f2eb94d99532c51'
        beklenen['x25519/tur-1000'] = k.hex()
        kod.append(f'değişken k: Dizi<sabitsüre<dtam8>> = {dizi(taban)}; değişken u: Dizi<sabitsüre<dtam8>> = k;'
                   'değişken t: tam32=0; iken t<1000 { eşleş x25519(k,u) '
                   '{ tamam(x)=>{ u=k; k=x; } hata(e)=>{ k36_cikti(e); kem_qemu_cik(1); } } t=t+1; }'
                   ' k36_baytlar("x25519/tur-1000",k);')
    return kod, beklenen, {}


def ed25519_vektorler():
    kod, beklenen = [], {}
    rfc = (
        ('9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60', b'',
         'd75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a',
         'e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155'
         '5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b'),
        ('4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb', b'\x72',
         '3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c',
         '92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da'
         '085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00'),
        ('833fe62409237b9d62ec77587520911e9a759cec1d19755b7da901b96dca3d42', hashlib.sha512(b'abc').digest(),
         'ec172b93ad5e563bf4932c70e1245034c35467ef2efd4d64ebf819683467e2bf',
         'dc2a4459e7369633a52b1bf277839a00201009a3efbf3ecb69bea2186c26b589'
         '09351fc9ac90b3ecfdfbc7c66431e0303dca179c138ac17ad9bef1177331a704'),
    )
    rng = random.Random(8032)
    vektorler = (*rfc, (rng.randbytes(32).hex(), rng.randbytes(129), '', ''))
    for i, (seed, m, pub, sig) in enumerate(vektorler, 1):
        k = bytes.fromhex(seed)
        ref = Ed25519PrivateKey.from_private_bytes(k)
        a = ref.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        s = ref.sign(m)
        assert not pub or (a.hex(), s.hex()) == (pub, sig)
        for ad, fonk, sonuc in (('acik', f'ed25519_acik_anahtar(sha512_ozet,{dizi(k)})', a),
                                 ('imza', f'ed25519_imzala(sha512_ozet,{dizi(k)},{dizi(m)})', s)):
            tam = f'ed25519/{ad}-{i}'
            beklenen[tam] = sonuc.hex()
            kod.append(f'eşleş {fonk} {{ tamam(x)=>{{ k36_baytlar("{tam}",x); }} hata(e)=>{{ k36_cikti(e); }} }}')
        tam = f'ed25519/dogrula-{i}'
        beklenen[tam] = '01'
        kod.append(f'eğer ed25519_dogrula(sha512_ozet,{dizi(a)},{dizi(m)},{dizi(s)}) {{ k36_cikti("{tam} 01"); }} '
                   f'değilse {{ k36_cikti("{tam} 00"); }}')
    l = (1 << 252) + 27742317777372353535851937790883648493
    s_uzun = s[:32] + (int.from_bytes(s[32:], 'little') + l).to_bytes(32, 'little')
    gecersizler = ((a, m+b'\x00', s), (a, m, s_uzun), (bytes([1])+bytes(31), m, s), (a, m, s[:-1]))
    for i, (a, m, s) in enumerate(gecersizler, 1):
        tam = f'ed25519/ret-{i}'
        beklenen[tam] = '00'
        kod.append(f'eğer ed25519_dogrula(sha512_ozet,{dizi(a)},{dizi(m)},{dizi(s)}) {{ k36_cikti("{tam} 01"); }} '
                   f'değilse {{ k36_cikti("{tam} 00"); }}')
    return kod, beklenen


def arm_komutu(w, derleyici, kaynak, *, cekirdek_yolu=Path("build/kem_os_comb.kem")):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
    from ag_arm_derle import derle

    os_kaynagi = cekirdek_yolu.read_text(encoding='utf-8')
    giris = 'işlev main() -> tam32 {'
    assert os_kaynagi.count(giris) == 1
    kaynak.write_text(os_kaynagi.replace(giris, 'işlev k36_arm_giris() -> tam32 {') + '''
çıplak işlev kem_qemu_cik(kod: tam32) {
    güvensiz {
        satıriçi_asm { mimari: arm64 şablon: r#"movz x0, #8
        movk x0, #0x8400, lsl #16
        hvc #0"# bozulan("~{x0}") }
    }
}
''' + kaynak.read_text(encoding='utf-8'), encoding='utf-8')
    imaj = derle(w, derleyici, kaynak)
    hiz = ('kvm', 'host') if sec('arm64') == 'kvm' else ('tcg', 'cortex-a72')   # x86 konağın KVM'i ARM konuk açamaz
    return ['qemu-system-aarch64', '-M', 'virt', '-accel', hiz[0], '-cpu', hiz[1], '-m', '384M', '-kernel', str(imaj)]


def aead_rastgele():
    # QEMU konuğu ve Python aynı tohumlu test verisini bağımsız üretir.
    # Kripto kâhini yalnız Python cryptography AEAD çıktısıdır.
    durum = 0x37A3CE11

    def baytlar(n):
        nonlocal durum
        sonuc = bytearray()
        for _ in range(n):
            durum = (1664525*durum + 1013904223) & 0xffffffff
            sonuc.append(durum >> 24)
        return bytes(sonuc)

    beklenen = {}
    for i in range(1000):
        k, n = baytlar(32), baytlar(12)
        a, m = baytlar(i % 37), baytlar((i*67) % 199)
        beklenen[f'rastgele/{i:04x}'] = ChaCha20Poly1305(k).encrypt(n,m,a).hex()
    return ['k37_rastgele();'], beklenen, {}


def yap(w, derleyici, siki, sabotaj, grup, yeni, egri, uzun, mimari, rastgele=False, poly_sabotaj=False):
    if egri:
        satirlar, beklenen, bulgular = x25519_vektorler(uzun)
        ed_kod, ed_beklenen = ed25519_vektorler()
        satirlar += ed_kod
        beklenen.update(ed_beklenen)
    else:
        satirlar, beklenen, bulgular = sha512_hkdf_vektorler() if yeni else vektorler()
    if rastgele:
        satirlar, beklenen, bulgular = aead_rastgele()
    if grup:
        satirlar = [kod for ad, kod in zip(beklenen, satirlar, strict=True) if ad.startswith(grup + '/')]
        beklenen = {ad: d for ad, d in beklenen.items() if ad.startswith(grup + '/')}
        bulgular = {ad: d for ad, d in bulgular.items() if ad in beklenen}
    sifre = (STDLIB / 'sifre.kem').read_text(encoding='utf-8')
    if (sabotaj and not yeni and not egri) or poly_sabotaj:
        # Yalnız konuk dizinindeki kopya değişir. Genel API yine aynı sarmalayıcıdır.
        cekirdek = (STDLIB / 'cekirdek/sifre_cekirdek.kem').read_text(encoding='utf-8')
        if sabotaj and not yeni and not egri:
            assert cekirdek.count('0x61707865') == 1
            cekirdek = cekirdek.replace('0x61707865', '0x61707864')
        if poly_sabotaj:
            once = '=(h[0] olarak sabitsüre<dtam64>)+(a[4]>>26)*sabitsüre_olustur(5 olarak dtam64)'
            assert cekirdek.count(once)==1
            cekirdek = cekirdek.replace(once, once.replace('(5 olarak', '(4 olarak'))
        (w / 'sifre_cekirdek.kem').write_text(cekirdek, encoding='utf-8')
        bag = 'kullan stdlib::kripto::cekirdek::sifre_cekirdek;'
        assert sifre.count(bag) == 1
        sifre = sifre.replace(bag, 'kullan sifre_cekirdek;')
    ortak = (STDLIB / 'karma.kem').read_text(encoding='utf-8') + '\n' + sifre + '\n' + KONUK.read_text(encoding='utf-8')
    if rastgele:
        ortak += '\n' + KONUK.with_name('dalga37_aead_konuk.kem.in').read_text(encoding='utf-8')
    if yeni:
        sha512 = (STDLIB / 'sha512.kem').read_text(encoding='utf-8')
        if sabotaj:
            assert sha512.count('0x6a09e667f3bcc908') == 1
            sha512 = sha512.replace('0x6a09e667f3bcc908', '0x6a09e667f3bcc909')
        ortak += '\n' + sha512 + '\n' + (STDLIB / 'hkdf_sha256.kem').read_text(encoding='utf-8')
        ortak += '\n' + (STDLIB / 'anahtar.kem').read_text(encoding='utf-8')
    if egri:
        dosya = (STDLIB / 'egri25519.kem').read_text(encoding='utf-8')
        if sabotaj:
            assert dosya.count('121665') == 1
            dosya = dosya.replace('121665', '121666')
        # ARM çekirdeği aynı modülü zaten içeri alır. İkinci bir EdNokta
        # tanımı özel alanları başka bir modülden kullanmış gibi görünür.
        if mimari == 'arm64' and not sabotaj:
            ortak += ('\nkullan stdlib::kripto::egri25519::{ x25519, ed25519_acik_anahtar, '
                      'ed25519_imzala, ed25519_dogrula };\n')
        else:
            ortak += '\n' + dosya
        ortak += '\n' + (STDLIB / 'sha512.kem').read_text(encoding='utf-8')
    kaynak = w / 'vektor.kem'
    kaynak.write_text(ortak + '\nişlev main() -> tam32 {\n' +
                      '\n'.join(satirlar) + '\n k36_cikti("KRIPTO VEKTOR BITTI"); kem_qemu_cik(0); ver 0;\n}\n',
                      encoding='utf-8')
    if mimari == 'arm64':
        komut = arm_komutu(w, derleyici, kaynak)
        rc = 0
    else:
        subprocess.run(['bash', str(KONUK.with_name('dalga36_kripto_derle.sh')), str(w), derleyici,
                        str(kaynak)], check=True, timeout=120)
        komut = ['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-no-reboot',
                 '-device', 'isa-debug-exit,iobase=0xf4,iosize=0x04', '-kernel', str(w / 'k.elf')]
        rc = 1
    gunluk = w / 'seri.log'
    with gunluk.open('wb') as f:
        q = subprocess.run([*komut, '-display', 'none', '-monitor', 'none', '-serial', 'stdio', '-nic', 'none'],
                           stdout=f, stderr=subprocess.STDOUT, timeout=900 if uzun or rastgele else 120, check=False)
    seri = gunluk.read_bytes()
    assert q.returncode == rc and b'KRIPTO VEKTOR BITTI' in seri, (q.returncode, seri[-800:])
    satir = re.compile(rb'(?m)^([a-z0-9./-]+) ([0-9a-f]+)\r?$')
    es = [(ad.decode(), deger.decode()) for ad, deger in satir.findall(seri)]
    gercek = dict(es)
    assert len(es) == len(gercek), "Yinelenen vektör adı"
    # Eksik satır, daha önce alınan bağımsız vektörlerin farkını örtmesin.
    fark = set()
    for ad, hedef in beklenen.items():
        if ad in gercek and gercek[ad] != hedef:
            fark.add(ad)
            print(f'{bulgular.get(ad,"BEKLENMEYEN")} {ad} beklenen={hedef} ölçülen={gercek[ad]}', flush=True)
    eksik = beklenen.keys() - gercek.keys()
    fazla = gercek.keys() - beklenen.keys()
    assert fark == bulgular.keys() and not eksik and not fazla, (
        'vektör farkı', sorted(fark), 'raporlu', sorted(bulgular),
        'eksik', sorted(eksik), 'fazla', sorted(fazla))
    print(f'{derleyici} {mimari}: {len(gercek) - len(fark)} vektör geçti, {len(fark)} raporlu sapma', flush=True)
    return int(siki and bool(fark))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--siki', action='store_true')
    p.add_argument('--sabotaj', action='store_true')
    p.add_argument('--grup', choices=('poly1305', 'aead'))
    grup = p.add_mutually_exclusive_group()
    grup.add_argument('--sha512-hkdf', action='store_true')
    grup.add_argument('--egri25519', action='store_true')
    grup.add_argument('--aead-rastgele', action='store_true')
    p.add_argument('--poly-sabotaj', action='store_true')
    p.add_argument('--uzun', action='store_true', help='RFC 7748 1.000 tur')
    p.add_argument('--mimari', choices=('x86_64', 'arm64'), default='x86_64')
    a = p.parse_args()
    if a.uzun and not a.egri25519:
        p.error('--uzun için --egri25519 seçin')
    a.dizin.mkdir(parents=True, exist_ok=True)
    raise SystemExit(yap(a.dizin, a.derleyici, a.siki, a.sabotaj, a.grup, a.sha512_hkdf, a.egri25519, a.uzun, a.mimari, a.aead_rastgele, a.poly_sabotaj))
