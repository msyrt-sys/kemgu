"""104 ile aynı PID ve başlık ölçümü, geçici kullanıcı ELF'inde TSC ara süreleri."""
from pathlib import Path
from statistics import median
from struct import unpack
from tempfile import TemporaryDirectory

from bekle import bekle
from dalga43_profil import surec_sayfalari, kullanici_bellek
from gecikme107 import degis
from masa100 import CEKIRDEK, cekirdek_derle, derle
from olcum104 import x86
from smp_kahin import semboller


def sonda(w):
    kaynak = Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8')
    # Tablo ilk çizim bitene kadar yalnız yazılır. Konsola çıktı ekleme.
    kaynak = '''küresel değişken ilk108: tam64=0;
çıplak işlev an108(i: tam64) {
    term_sayi_koy(ilk108,i,masa_profil_saat());
}
'''+kaynak
    kaynak = degis(kaynak, '    eğer argc>=3 ve argc<=31', '''    güvensiz { ilk108=kag_ayir(80); }
    an108(0);
    eğer argc>=3 ve argc<=31''')
    for i, yer in enumerate((
            'eşleş term_kur(metin_kes', 'değişken ic: MasaIcerik=i;',
            'değişken h: MasaHasar=masa_hasar_kur(&m,is+512,ayir_gen);',
            'eğer (denetimler ve h.taban==0)', 'eğer h.taban!=0 {\n        masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));\n        eğer değil masa_arka_ciz',
            'değişken cpu: MasaCpuOlcum=MasaCpuOlcum', 'değişken olcum_alani: tam64=masa_olcum_alani(&m);'), 1):
        kaynak = degis(kaynak, yer, f'an108({i}); '+yer)
    yer = 'ver masa_piksel_dikdortgeni(istek,bas,en olarak tam64)==0;'
    kaynak = degis(kaynak, yer, '''değişken bas108: tam64=masa_profil_saat();
            değişken sonuc108: tam64=masa_piksel_dikdortgeni(istek,bas,en olarak tam64);
            güvensiz {
                eğer sis_alan(ilk108,7)==0 {
                    term_sayi_koy(ilk108,8,sis_alan(ilk108,8)+masa_profil_saat()-bas108);
                }
            }
            ver sonuc108==0;''')
    yol = w/'masaustu.kem'
    yol.write_text(kaynak, encoding='utf-8')
    return yol


def cekirdek(w, d, kaynak):
    zaman = ('yayin', 'aktar', 'giris')
    k = ''.join(f'küresel değişken ilk108_{ad}: tam64=0;\n' for ad in zaman)+kaynak
    for ad, yer in zip(zaman, ('eğer p.son_program.sicak {', 'değişken i: tam32 = yuva olarak tam32;', 'kxs_bir_dilim(y);')):
        satir = f'eğer ilk108_{ad}<bm_tsc_oku() {{ ilk108_{ad}=bm_tsc_oku(); }} '
        if ad == 'yayin':
            satir += 'ilk108_giris=0; '
        elif ad == 'giris':
            satir = 'eğer ilk108_giris==0 { '+satir+'} '
        k = degis(k, yer, satir+yer)
    k = 'küresel değişken ilk108_isabet: tam64=0;\n'+degis(
        k, 'ks_on_kopyala(&değişken p.son_program,yuva,yanlış);',
        'ilk108_isabet=ilk108_isabet+1; ks_on_kopyala(&değişken p.son_program,yuva,yanlış);')
    yol = w/CEKIRDEK.name
    yol.write_text(k, encoding='utf-8')
    cekirdek_derle(w, d, yol)


def kos(w, d, kaynak=None):
    elf = w/'masaustu.elf'
    derle(d, sonda(w), elf)
    adres = semboller(elf)['ilk108']
    echo = w/'echo.elf'
    derle(d, Path('test/kullanici/echo.kem'), echo)
    cekirdek(w, d, kaynak or CEKIRDEK.read_text(encoding='utf-8'))
    zaman = []

    def gozle(c):
        isabet = c.sayi('ilk108_isabet')
        assert isabet == len(zaman), ('ELF isabeti', isabet, len(zaman))
        _, _, cr3 = next(surec_sayfalari(c))
        taban, = unpack('<Q', kullanici_bellek(c, cr3, adres, 8))
        def oku():
            return unpack('<9Q', kullanici_bellek(c, cr3, taban, 72))
        z = bekle('İlk çizim', oku, lambda t: t[7] > 0, surec=c.p)
        m = c.sayi('kap_tsc_ms')
        assert m > 0 and all(a < b for a, b in zip(z, z[1:8])) and 0 < z[8] < z[6]-z[5], z
        satir = [(b-a)/m for a, b in zip(z, z[1:8])]
        satir[5] -= z[8]/m
        a, b, g = (c.sayi('ilk108_'+ad) for ad in ('yayin', 'aktar', 'giris'))
        assert 0 < a < b < g < z[0], (a,b,g,z)
        zaman.append([(b-a)/m, (g-b)/m, (z[0]-g)/m]+satir+[z[8]/m])
    sonuc = x86(w, {p.name: p.read_bytes() for p in (elf, echo)}, gozle)
    print('İlk pencere ms, PID sonrası', median(p-a for a, _, p in sonuc))
    print('TSC ms, ELF aktarımı, sıra, başlangıç, giriş, terminal, ayar, tampon, temizleme, çizim, çubuk, sunum',
          [round(median(s), 2) for s in zip(*zaman)])
    return zaman


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='ilk108-') as td:
        kos(Path(td).resolve(), 'build/codegen')
