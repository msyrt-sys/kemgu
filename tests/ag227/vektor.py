"""Ayrı kaynak kopyasındaki bozmalar derlenmeli ve yalnız beklenen nedenle düşmeli."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

sys.path.insert(0, 'tests/ag196')
from boz import boz, dene

D = Path(__file__).resolve().parent


def oku(p):
    return Path(p).read_text(encoding='utf-8')


def aes(w):
    # Dört farklı şerit. İlk tur öncesinde düz metin ^ anahtar
    # 0..255 değerlerinin hepsini içerir.
    kod = oku('drivers/blok/aes_xts.kem') + '\n' + oku(D/'dort.kem.in')
    yardim = oku('tests/drivers/kripto/dalga39_gcm_test.kem.in')
    kod += yardim[yardim.index('işlev hex_deger'):yardim.index('işlev reddet')]
    kod += 'işlev main() -> tam32 {\n'
    for n in (16, 32):
        k = bytes((i*71+29) % 256 for i in range(n))
        b = bytes(i ^ k[i % 16] for i in range(256))
        c = Cipher(algorithms.AES(k), modes.ECB()).encryptor().update(b)
        kod += f'    eğer değil dort227(hex("{k.hex()}"),hex("{b.hex()}"),hex("{c.hex()}")) {{ ver {n}; }}\n'
    kod += '    ver 0;\n}\n'
    boz(w, 'dort', kod, [
        ('kutu', 't45: sabitsüre<dtam64> =t42^t41', 't45: sabitsüre<dtam64> =t42^t40', 16),
        ('satir', '&0xff000000ff000000', '&0xff000000fe000000', 16),
        ('sutun', 'k.b1^d.b0^d.b7', 'k.b1^d.b0^d.b6', 16),
        ('ust', 'b7:aes_tek_sutun(v.a3,v.u3)', 'b7:aes_tek_sutun(v.a3,v.u2)', 16),
        ('tur256', 'sozcuk==8 ve i%8==4', 'yanlış', 32),
    ])


def ssh(w):
    kod = oku('drivers/ag/ssh_sifre.kem')+'\n'+oku(D/'sayac.kem.in')
    boz(w, 'sayac', kod, [
        ('tasima', 'ver u+((a&~(a+ek))>>63);', 'ver u;', 41),
        ('artis', 's.sayac[1]=a+(adet olarak dtam64);', 's.sayac[1]=a+(adet olarak dtam64)+1;', 41),
        ('kalan', 'i=i+16*adet;', 'i=i+16*adet+16;', 41),
    ])


def gcm(w):
    import random
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    rng = random.Random(227)
    # Ortak GHASH ve akış aynı birime alınır ki bozulabilsin.
    tls = oku('drivers/ag/tls_gcm.kem').splitlines(keepends=True)
    kod = oku('drivers/kripto/gcm_ortak.kem')+''.join(
        s for s in tls if 'gcm_ortak::{' not in s and 'aes_xts::{' not in s)
    kod = kod.replace('{ AesCizelge, aes_dort_yerinde,', '{ AesCizelge, aes_cizelge, aes_cizelge_bos, aes_cizelge_sil, aes_dort_yerinde,', 1)
    kod += '\n'+oku(D/'gcm.kem.in')
    test = oku('tests/drivers/kripto/dalga39_gcm_test.kem.in')
    kod += test[test.index('işlev hex_deger'):]
    v = ['    eğer değil sil227() { ver 52; }']
    for n in (79, 0, 1, 15, 16, 17, 63, 64, 65, 4097, 16385, 16624):
        k, iv, a, b = (rng.randbytes(t) for t in (16, 12, 5, n))
        c = AESGCM(k).encrypt(iv, b, a)
        args = ','.join('"'+x.hex()+'"' for x in (k, iv, a, b, c))
        v.append(f'    eğer değil vektor({args}) {{ ver 51; }}')
    kod = kod.replace('    // VEKTOREKLE', '\n'.join(v))
    boz(w, 'gcm', kod, [
        ('delik', 'x0*y0^x1*y3', 'x0*y0^x1*y2', 51),
        ('indir', '(z2>>7),', '(z2>>6),', 51),
        ('boy', 'gcm_boy(g.h,a,5,n)', 'gcm_boy(g.h,a,4,n)', 51),
        ('inc32', 'değişken ek: dtam64=4;', 'değişken ek: dtam64=3;', 51),
        ('etiket', 'ifşa(gcm_etiket(a,c,n,coz))==0', 'ifşa(gcm_etiket(a,c,n,coz))>=0', 51),
        ('sil', 'aes_sil64(g.h);', '', 52),
    ])


def tcp(w):
    kod = oku('drivers/ag/tcp.kem')+'\n'+oku(D/'tcp.kem.in')
    boz(w, 'tcp', kod, [
        ('port', '((sp olarak tam64)<<16)', '((sp olarak tam64)<<15)', 60),
        ('bayrak', '((fl&255) olarak tam64)<<16', '((fl&255) olarak tam64)<<17', 60),
        ('damga', '0x0101080a', '0x01010809', 60),
        ('syn', 'fl==2 { olcek=s.olcek_iste;', 'fl==2 { olcek= -1;', 61),
        ('biz', 'win=win>>s.biz_olcek;', 'win=win>>1;', 62),
        ('es', 'ilan=ilan<<s.es_olcek;', 'ilan=ilan<<2;', 63),
        ('vade', 's.ack_ms=ms+25;', 's.ack_ms=ms+500;', 64),
        ('ikinci', 's.ack_ms=0; s.onay=doğru;', 's.ack_ms=0; s.onay=yanlış;', 66),
        ('delik', 's.onay veya s.sira_disi veya atla>0', 's.onay veya atla>0', 69),
    ])


def yanit(w):
    # Aynı konuk yükü konakta da çalışır. Yalnız saat ve seri çıktı çıkar.
    kod = oku(D/'olc.kem.in')+'''
işlev masa_profil_saat() -> tam64 { ver 0; }
işlev bildir(ad: metin,bas: tam64) {}
işlev main() -> tam32 { ver kullanici_main(0,0) olarak tam32; }
'''
    boz(w, 'yanit', kod, [
        ('blok_yanit', '18145124268147174653', '18145124268147174652', 9),
        ('ctr_yanit', '4060630660', '4060630661', 18),
        ('gcm_yanit', '1517857231', '1517857230', 12),
        ('poly_yanit', '1966497278', '1966497279', 13),
        ('aead_yanit', '2536123931', '2536123930', 15),
    ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='v227-') as td:
        w = Path(td)
        aes(w)
        ssh(w)
        gcm(w)
        tcp(w)
        yanit(w)
        for ad in ('ag/ssh_sifre', 'ag/tls_kripto', 'blok/aes_xts'):
            dene(w, ad.split('/')[1], oku(f'tests/drivers/{ad}_test.kem'))
