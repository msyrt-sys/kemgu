"""Açık kalan diğer kullanıcı ELF'lerinin olay döngülerini aynı QMP kâhini ile izle."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import bellek111
from hazirla import ISINMA, UYG, degis, surec_elf
import olc
from sinir import gecici_blok, ozet

# Olay alımı yerine belirli tuş, fare ya da süre sonu. Üretim döngüsü,
# çizim, dosya ve RTC çağrıları konukta kalır. Yılan'da her duvarda yeniden başla.
OLAY = {
    'saat': ('eğer sis_olay_bekle(p,1,1000) < 0 { ver 3; }', 'kag_koy(p,0,0);'),
    'kelime_avi': ('eğer sis_olay_bekle(p,1,-1)<0 { ver 3; }', '''
        eğer e.x!=(n151%2) olarak tam32 { ver 12; }
        kag_koy(p,3,1); kag_koy(p,1,333-2*(n151%2));'''),
    'yilan': ('eğer sis_olay_bekle(olay,1,ms)<0 { ver 3; }', '''
        kag_koy(olay,0,1); kag_koy(olay,3,1); kag_koy(olay,1,28);
        sonraki=0;'''),
    'daha': ('değişken c: tam64 = daha_tus(p);\n        eğer c==113', '''
        eğer toplam!=2 veya sayfa!=(n151%2) olarak tam32 { ver 12; }
        değişken c: tam64=32+66*(n151%2);
        eğer c==113'''),
    'ciz': ('eğer sis_olay_bekle(p,3,-1)<0 { ver 3; }',
            'kag_koy(p,0,2); kag_koy(p,3,32+n151%2); kag_koy(p,4,40);'),
    'goster': ('eğer sis_olay_bekle(p,3,-1)<0 { ver 3; }', '''
        eğer v.ust!=(n151%2) olarak tam32 { ver 12; }
        kag_koy(p,0,1); kag_koy(p,3,1); kag_koy(p,1,336-8*(n151%2));'''),
    'tablo': ('eğer sis_olay_bekle(p,1,-1)<0 { ver hata("tablo grafik klavye"); }',
              'kag_koy(p,3,1); kag_koy(p,1,30);'),
}
ARG = {'daha': ' /ev/veri/b.txt', 'goster': ' --metin /ev/veri/b.txt',
       'tablo': ' /ev/veri/c.csv --grafik 1', 'kelime_avi': ' 1'}
VERI = {'b.txt': b'a\n'*22, 'c.csv': b'1\n2\n'}


def kaynak(ad, adet, adim):
    s = (UYG/(ad+'.kem')).read_text(encoding='utf-8')
    eski, yeni = OLAY[ad]
    bas = s.rindex('işlev go_metin_pencere(') if ad == 'goster' else 0
    yer = s.rindex('iken ', bas, s.index(eski, bas))
    tampon = 'olay' if ad == 'yilan' else 'p'
    don = 'tamam(doğru)' if ad == 'tablo' else '0'
    # Sayaç her işi bitirince sonraki turun başında okunur.
    b = s.index('{', yer)+1
    islem = degis(s[b:], eski, yeni.replace('n151', '(n151-1)'))
    olcu = degis(bellek111.BOLUM[0], 'n!=ISINMA111 ve n!=ISINMA111+ADET111',
                 f'(n<{ISINMA} veya (n-{ISINMA})%{adim}!=0)')
    return s[:yer]+'değişken n151: tam64=0;\n    '+s[yer:b]+f'''
        olcu_dur(n151,{tampon});
        eğer n151=={ISINMA+adet} {{ ver {don}; }}
        n151=n151+1;
'''+islem+'\n'+olcu


def derle(w, arm, ad, adet, adim, tahliye):
    dosya = w/(ad+'.kem')
    dosya.write_text(kaynak(ad, adet, adim), encoding='utf-8', newline='')
    elf = w/f'o{list(OLAY).index(ad)}.elf'
    surec_elf.derle('build/codegen', dosya, elf, arm=arm)
    return elf


def blok_sina():
    for y, kabul in (((9, 9, 9), True), ((65641, 9, 9), True), ((9, 65641, 9), True), ((9, 9, 65641), True),
                     ((9, 9, 57), True), ((9, 57, 105), False), ((9, 57, 57), False), ((9, 65641, 65641), False), ((9, 10, 9), False), ((9, 9, 131273), False)):
        assert gecici_blok(y) is kabul, y


def kos(arm, adlar, taban):
    blok_sina()
    # Sayfalayıcı çok sayıda satır bastığından onu en son başlat.
    adlar = sorted(adlar, key=lambda ad: ad == 'daha')
    adet, adim = 256, 64
    with TemporaryDirectory(dir='build', prefix='o151-') as tmp:
        sonuc = olc.kos(Path(tmp).resolve(), arm, adlar, adet, adim, 'bugun', hazirlayici=derle,
                        ek_veri=VERI, argumanlar=ARG)
    for (ad, kip), seri in sonuc.items():
        degerler = ozet(ad, kip, seri, adet, adim)
        if not taban:
            for alan, deger in degerler.items():
                if deger != (0, 0, 0) and not (arm and alan == 'cekirdek' and gecici_blok([v[3] for v in seri])):
                    raise ValueError(f'{ad} sabit kalmadı {alan} {deger}')
    print('OLAY151', 'TABAN' if taban else 'OK', len(sonuc))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=('aarch64', 'x86_64'))
    ap.add_argument('--ad', nargs='+', choices=OLAY, default=list(OLAY))
    ap.add_argument('--taban', action='store_true')
    a = ap.parse_args()
    kos(a.mimari == 'aarch64', a.ad, a.taban)
