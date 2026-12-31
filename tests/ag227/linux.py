"""ARM64 Linux, aynı çekirdekte KEMGU ve OpenSSL yazılım yolları. QEMU süresi karışmaz."""
import os
from pathlib import Path
import re
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

D = Path(__file__).resolve().parent
KOD = '''
işlev main() -> tam32 {
    değişken k: Dizi<sabitsüre<dtam8>> =kripto_sifir(16);
    değişken ana: Dizi<sabitsüre<dtam32>> =kripto_le(kripto_sifir(32),0,8);
    değişken gizli: Dizi<sabitsüre<dtam8>> =kripto_sifir(2048);
    değişken p: Dizi<dtam8> =[];
    için x: gizli { dizi_ekle(p,ifşa(x)); }
    değişken s: TlsYon=tls_yon_yeni(TAKIM,kripto_sifir(32));
    değişken iv: Dizi<sabitsüre<dtam8>> =kripto_sifir(12);
    değişken aad: Dizi<sabitsüre<dtam8>> =kripto_sifir(5);
    değişken i: tam32=0;
    iken i<512 {
        iv[10]=sabitsüre_olustur((i>>8) olarak dtam8);
        iv[11]=sabitsüre_olustur(i olarak dtam8);
        eşleş ISLEM {
            hata(e)=>{ ver 1; }
            tamam(c)=>{ eğer dizi_boyut(c)<2064 { ver 2; } }
        }
        i=i+1;
    }
    ver 0;
}
'''


def karsilastir(w, cpu, evp, islem, takim):
    ortam = dict(os.environ, OPENSSL_armcap='0')
    komut = ['taskset', '-c', cpu]
    hiz = []
    for _ in range(3):
        satir = sp.check_output([*komut, 'openssl', 'speed', '-mr', '-elapsed', '-evp', evp,
                                 '-aead', '-seconds', '1', '-bytes', '2048'], env=ortam, text=True)
        hiz.append(float(re.search(r'^\+F:\d+:[^:]+:([\d.]+)$', satir, re.M)[1]))
    for ad, ifade in [('ham', islem), ('TLS', 'tls_kayit_yaz(&değişken s,23,p)')]:
        ek = (D/'olc.kem.in').read_text(encoding='utf-8').split('işlev ayni227')[0]
        src = w/'yerel.kem'
        src.write_text(ek+KOD.replace('ISLEM', ifade).replace('TAKIM', takim), encoding='utf-8', newline='')
        ir = sp.check_output(['build/codegen', '--llvm', src])
        sp.run(['clang', '-O2', '-w', '-x', 'ir', '-', '-x', 'none', 'build/kdl_runtime.o',
                'build/kdl_runtime_mmio.o', '-o', w/'kos'], input=ir, check=True)
        sure = []
        for _ in range(5):
            bas = perf_counter()
            sp.run([*komut, w/'kos'], check=True)
            sure.append(perf_counter()-bas)
        bizim = 2**20/min(sure)
        print(evp, ad, 'MB/sn', round(bizim/1e6, 2), round(max(hiz)/1e6, 2),
              'OpenSSL/KEMGU', round(max(hiz)/bizim, 2), flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='yerel227-') as td:
        karsilastir(Path(td), sys.argv[1], 'aes-128-gcm', 'aes_gcm_sifrele(k,iv,aad,gizli)', 'TLS_AES_128_GCM')
        karsilastir(Path(td), sys.argv[1], 'chacha20-poly1305', 'kripto_aead_yaz(ana,iv,aad,gizli)', 'TLS_CHACHA20')
