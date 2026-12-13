"""Bağımsız Ed25519 ve SHA-256 kâhini ile imzalı bölüm paketi denetimi."""

import argparse
from hashlib import sha256
from pathlib import Path
import stat
import struct
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


ARAC = Path('tools/codex/dalga41_paket.py')


def calistir(*args):
    subprocess.run([sys.executable,str(ARAC),*map(str,args)],check=True)


def dizi(b):
    return '['+','.join(str(n)+' olarak dtam8' for n in b)+']'


def konuk(modul,b,imaj,acik,yabanci,arm,kisa):
    return f'''kullan {modul}::{{ guncel_bildirim, guncel_imaj_dogrula, GuncelBildirim, GUNCEL_X86_64 }};

işlev reddet(b: Dizi<dtam8>,k: Dizi<dtam8>,surum: tam64,neden: metin) -> mantıksal {{
    eşleş guncel_bildirim(b,k,GUNCEL_X86_64,surum) {{
        hata(e)=>{{ver metin_esit(e,neden);}}
        tamam(v)=>{{ver yanlış;}}
    }}
}}
işlev main() -> tam32 {{
    değişken b: Dizi<dtam8> = {dizi(b)};
    değişken k: Dizi<dtam8> = {dizi(acik)};
    değişken diger: Dizi<dtam8> = {dizi(yabanci)};
    değişken imaj: Dizi<dtam8> = {dizi(imaj)};
    değişken arm: Dizi<dtam8> = {dizi(arm)};
    değişken sinir: Dizi<dtam8> = {dizi(kisa)};
    değişken kayit: GuncelBildirim = GuncelBildirim {{surum:0,mimari:0,boy:0,ozet:[]}};
    eşleş guncel_bildirim(b,k,GUNCEL_X86_64,3) {{
        hata(e)=>{{yazdir_metin(e);ver 1;}}
        tamam(v)=>{{kayit=v;}}
    }}
    eğer kayit.surum!=4 veya kayit.boy!=dizi_boyut(imaj) {{ ver 2; }}
    eşleş guncel_imaj_dogrula(kayit,imaj) {{ hata(e)=>{{ver 3;}} tamam(v)=>{{}} }}
    dizi_yaz(imaj,0,(dizi_al(imaj,0)^1) olarak dtam8);
    eşleş guncel_imaj_dogrula(kayit,imaj) {{
        hata(e)=>{{eğer değil metin_esit(e,"guncelle: SHA-256 ozeti gecersiz") {{ver 4;}}}}
        tamam(v)=>{{ver 4;}}
    }}
    dizi_ekle(imaj,0 olarak dtam8);
    eşleş guncel_imaj_dogrula(kayit,imaj) {{
        hata(e)=>{{eğer değil metin_esit(e,"guncelle: paket imaji uzunlugu uyusmuyor") {{ver 5;}}}}
        tamam(v)=>{{ver 5;}}
    }}
    eğer değil reddet(b,k,4,"guncelle: eski veya gecersiz surum") {{ver 6;}}
    eğer değil reddet(arm,k,0,"guncelle: paket hedef mimarisi farkli") {{ver 7;}}
    eğer değil reddet(sinir,k,0,"guncelle: paket imaji boyut siniri") {{ver 8;}}
    eğer değil reddet(b,diger,0,"guncelle: Ed25519 imzasi gecersiz") {{ver 9;}}
    dizi_yaz(b,16,5 olarak dtam8);
    eğer değil reddet(b,k,0,"guncelle: Ed25519 imzasi gecersiz") {{ver 10;}}
    dizi_yaz(b,16,4 olarak dtam8);
    dizi_yaz(b,64,(dizi_al(b,64)^1) olarak dtam8);
    eğer değil reddet(b,k,0,"guncelle: Ed25519 imzasi gecersiz") {{ver 11;}}
    dizi_ekle(b,0 olarak dtam8);
    eğer değil reddet(b,k,0,"guncelle: paket basligi gecersiz") {{ver 12;}}
    ver 0;
}}
'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--modul',default='drivers::disk::guncelleme')
    a = p.parse_args()
    with tempfile.TemporaryDirectory(prefix='d41paket_',dir='build') as gecici:
        w=Path(gecici)
        private,public=w/'test.key',w/'test.pub'
        calistir('anahtar',private,public)
        calistir('anahtar',w/'diger.key',w/'diger.pub')
        assert stat.S_IMODE(private.stat().st_mode)==0o600
        imaj=b'KEMGU bolum imaji\x00'+bytes(range(100))
        eski=w/'sistem.img'
        eski.write_bytes(imaj)
        calistir('imzala',private,'x86_64',4,eski,w/'x86.guncel')
        calistir('imzala',private,'aarch64',4,eski,w/'arm.guncel')
        paket=(w/'x86.guncel').read_bytes()
        assert struct.unpack('<8sHHIQQ32s',paket[:64])==(b'KEMUPD1\0',1,62,0,4,len(imaj),sha256(imaj).digest())
        assert paket[128:]==imaj
        key=Ed25519PublicKey.from_public_bytes(public.read_bytes())
        key.verify(paket[64:128],paket[:64])
        buyuk=bytearray(paket[:64]);struct.pack_into('<Q',buyuk,24,16*1024*1024)
        buyuk+=Ed25519PrivateKey.from_private_bytes(private.read_bytes()).sign(bytes(buyuk))
        test=w/'guncel_kahin.kem'
        test.write_text(konuk(a.modul,paket[:128],imaj,public.read_bytes(),(w/'diger.pub').read_bytes(),
                              (w/'arm.guncel').read_bytes()[:128],buyuk),encoding='utf-8')
        subprocess.run(['bash','otomasyon/chatgpt/dogrula.sh',str(test)],check=True)
    print('DALGA41 IMZALI PAKET OK',flush=True)


if __name__=='__main__':
    main()
