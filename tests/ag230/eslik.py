"""Ayrı derlenen kopyalarda bozmalar. Beklenmeyen çıkış başarı değildir."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz, dene

D = Path(__file__).resolve().parent
ADET = 100000
BASLIK = ('kullan drivers::ag::tcp::{ TcpBaslik, tcp_bas_yaz, tcp_baslik };\n'
          'kullan drivers::ag::bayt::{ ag_b8, ag_be16 };\n')
PAKET = 'kullan drivers::ag::bayt::{ ag_saglama, ag_saglama_iki, ag_kopyala, ag_be32 };\n'


def konuk():
    # Konakta doğrulanan iki gövdeyi tek kullanıcı ELF'inde, ayrı sayaçlarla çalıştır.
    kod = """kullan drivers::ag::tcp::{ TcpBaslik, tcp_bas_yaz, tcp_baslik };
kullan drivers::ag::bayt::{ ag_b8, ag_be16, ag_saglama, ag_saglama_iki, ag_kopyala, ag_be32 };
kullan drivers::ortak::bayt::{ bayt_sifir };
"""
    for ad in ('baslik', 'eslik'):
        govde = (D/(ad+'.kem.in')).read_text(encoding='utf-8')
        assert govde.count('işlev main()') == govde.count('ADET') == 1
        kod += govde.removeprefix('kullan drivers::ortak::bayt::{ bayt_sifir };').replace(
            'işlev main()', 'işlev '+ad+'230()').replace('ADET', str(ADET))
    return kod+"""
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    değişken bas: tam64=masa_profil_saat();
    değişken rc: tam32=baslik230();
    bildir("baslik ",bas);
    eğer rc!=0 { ver rc olarak tam64; }
    bas=masa_profil_saat();
    rc=eslik230();
    bildir("eslik ",bas);
    ver rc olarak tam64;
}
"""


def eslik(w):
    yuva = (D/'yuva.kem.in').read_text(encoding='utf-8') + """
işlev masa_profil_saat() -> tam64 { ver 0; }
işlev bildir(ad: metin,bas: tam64) {}
işlev main() -> tam32 { ver kullanici_main(0,0) olarak tam32; }
"""
    boz(w, 'yuva', yuva, [('kayip', 'tcp_al(&değişken y.bag,v,b,0,5);', '', 41)])
    eth = Path('drivers/ag/eth.kem').read_text(encoding='utf-8') + """
kullan drivers::ortak::bayt::{ bayt_sifir } olarak tampon;
işlev main() -> tam32 {
    // Python: (0x665544332202).to_bytes(6, 'little').hex() = 022233445566.
    değişken b: Dizi<dtam8> =bayt_sifir(8);
    eth_mac_yaz(b,1,0x665544332202);
    eğer (b[0] olarak tam32)!=0 veya (b[7] olarak tam32)!=0 veya (b[1] olarak tam32)!=2
        veya (b[4] olarak tam32)!=68 veya (b[5] olarak tam32)!=85 veya (b[6] olarak tam32)!=102 { ver 51; }
    eğer eth_mac(b,1)!=0x665544332202 { ver 52; }
    ver 0;
}
"""
    boz(w, 'mac', eth, [('ust', 'i+4,m>>32', 'i+4,m>>24', 51),
                        ('alt', 'i+5) olarak tam64)<<40', 'i+5) olarak tam64)<<32', 52)])
    baslik = (D/'baslik.kem.in').read_text(encoding='utf-8')
    dene(w, 'baslik', BASLIK+baslik.replace('ADET', str(ADET)))
    print(ADET, 'TCP başlığı ve', ADET, 'tek bit bozması')
    tcp = Path('drivers/ag/tcp.kem').read_text(encoding='utf-8')
    boz(w, 'tcp', tcp+'\n'+baslik.replace('ADET', '64'), [
        ('boy', 'denetim>>28', 'denetim>>27', 60),
        ('port', 'portlar>>16', 'portlar>>15', 61),
        ('bayrak', 'denetim>>16', 'denetim>>15', 62),
        ('pencere', 'denetim&65535', 'denetim&32767', 62),
    ])
    test = (D/'eslik.kem.in').read_text(encoding='utf-8')
    dene(w, 'paket', PAKET+test.replace('ADET', str(ADET)))
    print(ADET, 'paket ve iki tampon eşit')
    kaynak = Path('drivers/ag/bayt.kem').read_text(encoding='utf-8')
    kod = kaynak+'\n'+test.replace('ADET', '128')
    dene(w, 'saglam', kod)
    for ad, eski, yeni, rc in [
            ('ortusme', 'fark<=0 veya fark>=', 'doğru veya fark>=', 36),
            ('kopya', 'vektor_sakla(hedef,h+', 'vektor_sakla(hedef,h+1+', 35),
            ('sira', 'vektor_eleman(x,0) olarak tam64)<<24', 'vektor_eleman(x,0) olarak tam64)<<23', 38),
            ('sekiz', 'vektor_eleman(x,14)', 'vektor_eleman(x,13)', 33),
            ('bol', 'eğer (n&1)!=0', 'eğer yanlış', 34),
            ('ikinci', 'ag_saglama(b,j,m,0)', 'ag_saglama(b,j,m,ilk)', 34),
            ('aralik', 'ilk>4294967295', 'ilk>4294967296', 30),
            ('gecersiz', 'sag<0 { ver -1;', 'sag<0 { ver 0;', 31),
    ]:
        assert kod.count(eski) == 1, eski
        dene(w, ad, kod.replace(eski, yeni), rc)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='es230-') as td:
        eslik(Path(td))
