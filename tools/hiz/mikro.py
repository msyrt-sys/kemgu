"""KEMGU yerleşikleri ve standart eşlem için aynı döngüde işlem maliyeti."""
import tempfile
from pathlib import Path

from olc import IS, KOK, hazirla, kem_derle, kos, oku, olc, sure

BLOK = 4096
METIN = '  KEMGU-0123456789-abcdef-'
# Döngüde dönen metnin boyu da sonuca girer. Metin her blokta değişir.
METINLER = {
    'birleştir': ('metin_birlestir(m, m)', lambda m: m + m),
    'küçük': ('metin_kucuk(m)', str.lower),
    'büyük': ('metin_buyuk(m)', str.upper),
    'kırp': ('metin_kirp(m)', str.strip),
    'değiştir': ('metin_yer_degistir(m, "-", "..")', lambda m: m.replace('-', '..')),
    'kes': ('metin_kes(m, x % 8, 16)', None),
}
ESLEM = '''
    değişken a: Dizi<tam32> = dizi_olustur(128);
    değişken b: Dizi<tam32> = dizi_olustur(128);
    iken i < 128 {
        dizi_ekle(a, i); dizi_ekle(b, i + t);
        i = i + 1;
    }
    i = 0;
'''
# İşlem, yardımcı hazırlık ve tek blok sonucu için bağımsız küçük kâhin.
ISLEMLER = {
    'tam_metin': ('s = s + metin_uzunluk(tam_metin(x olarak tam64));', '',
                  lambda t, x: len(str(x))),
    'metin_tam': ('s = s + (metin_tam(sayı) olarak tam32);', '', lambda t, x: t),
    'sözlük-bul': ('s = s + eslem_bul_ya_da(a, b, x % 128, 0);', ESLEM,
                   lambda t, x: x % 128 + t),
    'sözlük-yok': ('s = s + eslem_bul_ya_da(a, b, x + 128, t);', ESLEM,
                   lambda t, x: t),
    'sözlük-yaz': ('''eslem_koy(a, b, x % 128, x);
        s = s + b[x % 128];''', ESLEM, lambda t, x: x),
}
for boy in (0, BLOK):
    ISLEMLER[f'dizi-ekle-{boy}'] = (
        'dizi_ekle(a, x); s = s + a[i];',
        f'    değişken a: Dizi<tam32> = dizi_olustur({boy});', lambda t, x: x)
for ad, (ifade, fn) in METINLER.items():
    ISLEMLER[ad] = (f'''değişken y = {ifade};
        s = s + metin_uzunluk(y) + (metin_bayt(y, x % 8) olarak tam32);''', '', fn)


def beklenen(ad, t):
    toplam = 0
    for i in range(BLOK):
        x = i + t
        fn = ISLEMLER[ad][2]
        if ad in METINLER:
            m = METIN + str(t)
            y = m[x % 8:x % 8 + 16] if ad == 'kes' else fn(m)
            toplam += len(y) + ord(y[x % 8])
        else:
            toplam += fn(t, x)
    return toplam


def kaynak(ad):
    islem, hazirlik, _ = ISLEMLER[ad]
    bas = 'kullan stdlib::eslem::*;\n' if hazirlik == ESLEM else ''
    return bas + f'''işlev blok(t: tam32) -> tam32 {{
    değişken sayı = tam_metin(t olarak tam64);
    değişken m = metin_birlestir("{METIN}", sayı);
    değişken s = 0;
    değişken i = 0;
{hazirlik}
    iken i < {BLOK} {{
        değişken x = i + t;
        {islem}
        i = i + 1;
    }}
    ver s;
}}
işlev iş(n: tam32, t: tam32) -> tam64 {{
    değişken s: tam64 = 0;
    değişken i = 0;
    iken i < n {{
        s = s + (blok(t + i % 7) olarak tam64);
        i = i + 1;
    }}
    ver s;
}}
''' + oku(IS / 'ana.kem.in')


def dene(w, ad):
    kem_derle(w, ad, kaynak(ad))
    for t in (11, 24):
        sonuc = int(kos(w, ad, 'k', 1, t)[0])
        if sonuc != beklenen(ad, t):
            raise ValueError((ad, t, sonuc, beklenen(ad, t)))


def mikro(w, ad):
    dene(w, ad)
    n = 64
    while True:
        s = olc(w, ad, n, 3, ('k',))
        us = sure(s, 'k')
        if us > 50000:
            break
        if n >= 500000:
            raise ValueError(f'{ad} ölçülemeyecek kadar kısa')
        n *= min(32, max(2, 80000 // max(1, us)))
    bloklar = [beklenen(ad, 24+j) for j in range(7)]
    if s['çıktı'] != sum(bloklar[i % 7] for i in range(n)):
        raise ValueError(f'{ad} toplamı yanlış')
    return us * 1000 / (n * BLOK), ad, n, [x[0] for x in s['örnekler']['k']]


def main():
    with tempfile.TemporaryDirectory(dir=KOK/'build', prefix='mikro172-') as tmp:
        w = Path(tmp)
        hazirla(w)
        sonuclar = [mikro(w, ad) for ad in ISLEMLER]
        for ns, ad, n, ornekler in sorted(sonuclar, reverse=True):
            print(f'{ad}\t{n*BLOK}\t{ns:.3f}\t{ornekler}')


if __name__ == '__main__':
    main()
