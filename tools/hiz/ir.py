"""Yalnız doğrulanmış H0 girdileri için geçici IR karşı deneyleri."""
import argparse
import re
import tempfile
from pathlib import Path

from kapi import sinama, tavanlar, uzunluk
from olc import (CC, IS, KOK, bagla, derle, dogrula, hazirla, isler, komut, oku,
                 olc, sure)

# Her adımdaki sayı üretilen IR'daki beklenen eşleşmedir.
# İkinci ve sonraki adımlar birikimlidir. Dallar arası etkileşim toplanamaz.
ADIM = {
    'cagri': [('bölge', [
        ('%1 = call ptr @kdl_bolge_olustur()', '%1 = getelementptr i8, ptr %rho, i64 0', 1),
        ('  call void @kdl_bolge_serbest(ptr %1)\n', '', 2)])],
    'json': [('bayt', [('br i1 %k, label %oku, label %yavas', 'br label %oku', 1)])],
}
SINIR = 'br i1 %u, label %ic, label %dis, !prof !905'
GENISLIK = 'br i1 %k, label %hiz, label %genel, !prof !905'
for ad, adet in [('yapi', 2), ('icice', 2), ('siralama', 3), ('karma', 2), ('elek', 4)]:
    ADIM[ad] = [
        ('genişlik', [(GENISLIK, 'br label %hiz', 2)]),
        ('sınır', [(SINIR, 'br label %ic', adet)]),
    ]
# Elek önceden n göz ayırır ve tam n kez ekler.
ADIM['elek'].append(('ekle', [
    ('br i1 %u, label %ic, label %yavas, !prof !905', 'br label %ic', 1),
    ('br i1 %k, label %hiz, label %yavas, !prof !905', 'br label %hiz', 1)]))
# Tohum pozitif ve x her turda [0,16383] içinde. Bu işte kalan işaretsiz alınabilir.
ADIM['karma'].append(('kalan', [('srem i32', 'urem i32', 3), ('sdiv i32', 'udiv i32', 1)]))
ADIM['matris'] = [
    ('sınır', [(SINIR, 'br label %ic', 2)]),
    ('çarp-topla', [('fmul double', 'fmul contract double', 1),
                     ('fadd double %87, %97', 'fadd contract double %87, %97', 1)])]


def duzenle(ir, kurallar):
    for eski, yeni, adet in kurallar:
        ir, sayi = re.subn(re.escape(eski), lambda _: yeni, ir)
        if sayi != adet or eski == yeni:
            raise ValueError(f'IR değişti: {eski!r} için {sayi} != {adet}')
    return ir


def vektor(p):
    # Yalnız hesap komutlarını say, başlangıçtaki toplu bellek işlemlerini değil.
    ir = komut(*CC, '-S', '-emit-llvm', p, '-o', '-', capture_output=True).stdout
    return len(re.findall(rb'(?:fadd|fmul) (?:contract )?<\d+ x double>|call .*?@llvm.fmuladd.v', ir))


def varyantlar(ad, ir):
    for adim, kurallar in ADIM[ad]:
        ir = duzenle(ir, kurallar)
        yield adim, ir, ()
        if ad in ('yapi', 'icice', 'matris') and adim == 'sınır':
            yield 'SIMD-kapalı', ir, ('-fno-vectorize', '-fno-slp-vectorize')


def yap(w, ad, kip, ir, ek=()):
    ll = w / f'{ad}-{kip}.ll'
    ll.write_text(ir, encoding='utf-8', newline='')
    bagla(ll, w / f'{ad}-{kip}', *ek)
    return ll


def pay(w, ad):
    n, kucuk = isler()[ad]
    derle(w, ad)
    ll = w / (ad + '.ll')
    kipler = ['k']
    print(ad, 'vektör C/K', vektor(IS / (ad+'.c')), vektor(ll))
    for kip, ir, ek in varyantlar(ad, oku(ll)):
        p = yap(w, ad, kip, ir, ek)
        if not ek and ad in ('yapi', 'icice', 'matris'):
            print(ad, kip, 'vektör', vektor(p))
        kipler.append(kip)
    dogrula(w, ad, kucuk, ['c', *kipler])
    s = olc(w, ad, n, 3, kipler)
    uzunluk(s)
    if s['çıktı'] != tavanlar()[ad][0]:
        raise ValueError(f'{ad} değişmiş çıktı')
    for k in kipler:
        print(ad, k, *(x[0] for x in s['örnekler'][k]), 'en az', sure(s, k), flush=True)


# Normal kodda olmayan çalışmayı ekle. İkinci okumayı uçucu yaparak
# aynı karşılaştırmanın iyileştiricide tek denetime inmesini önle.
BOZMA = {
    'bölge': ('taban', [('  %15 = mul i64 %14, 48271', '''  %fazla = call ptr @kdl_bolge_olustur()
  call void @kdl_bolge_serbest(ptr %fazla)
  %15 = mul i64 %14, 48271''', 1)]),
    'çift': ('kap', [(SINIR, '''br i1 %u, label %tekrar, label %dis, !prof !905
tekrar:
  %ikinci_boy = load volatile i32, ptr %np
  %ikinci = icmp ult i32 %i, %ikinci_boy
  br i1 %ikinci, label %ic, label %dis, !prof !905''', 2)]),
    'kopya': ('karma', [('  %o = load i32, ptr %g, !tbaa !904', '''  %gecici = alloca i32
  call void @kdl.kopya(ptr %gecici, ptr %g, i64 4)
  %o = load i32, ptr %gecici''', 1)]),
}


def kirmizi(w, kip):
    ad, kurallar = BOZMA[kip]
    n, kucuk = isler()[ad]
    derle(w, ad)
    ll = yap(w, ad, kip, duzenle(oku(w / (ad+'.ll')), kurallar))
    kanit = {'bölge': b'@kdl_bolge_olustur(', 'çift': b'load volatile i32',
             'kopya': b'@kdl.kopya('}[kip]
    opt = komut(*CC, '-S', '-emit-llvm', ll, '-o', '-', capture_output=True).stdout
    if not any(kanit in s and (b'call ' in s or b'volatile' in s) for s in opt.splitlines()):
        raise ValueError(f'{kip} iyileştirmede silindi')
    kipler = ('c', 'g', kip)
    dogrula(w, ad, kucuk, kipler)
    tavan = tavanlar()[ad]
    if sinama(w, ad, n, tavan)[0]:
        raise ValueError(f'{ad} temiz ikili zaten kırmızı')
    # Normal kapı tam olarak aynı ikili adlarını ve oran yolunu kullansın.
    (w / f'{ad}-{kip}').replace(w / f'{ad}-k')
    if not sinama(w, ad, n, tavan)[0]:
        raise ValueError(f'{ad} {kip} değişikliği yakalanmadı')
    print(ad, kip, 'beklenen kırmızı', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--boz', action='store_true', help='Üç yavaşlatmayı gerçek oran kapısıyla sına')
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir=KOK/'build', prefix='ir172-') as tmp:
        w = Path(tmp)
        hazirla(w)
        if a.boz:
            for kip in BOZMA:
                kirmizi(w, kip)
        else:
            for ad in ADIM:
                pay(w, ad)


if __name__ == '__main__':
    main()
