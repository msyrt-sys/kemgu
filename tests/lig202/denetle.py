"""Kararlı kapı. Süreler yalnız raporda, LLVM tavanları 8192 baytta."""
from pathlib import Path
import subprocess as sp
import tempfile
import sys

from eslik import dene
from tablo202 import TABLO, denetle
from olc import ISLER, kur, lig, olc

# PYTHONPATH=tests/lig202 ile olc(d, say=True) ölçümüne yaklaşık %10 pay.
TAVAN = {
    # 36 idi: bayt görünümü (D-1650) kopya çağrısının yerine başlığı satır içinde kurar.
    'dosya.uzanti':54, 'dosya.oku_satirlar':245000, 'dosya.satir_oku':217000,
    'dosya.cok_satir':411000, 'metin.birlestir_uc':52, 'metin.tekrarla':125,
    'metin.birlestir_liste':165, 'metin.indeks':12800, 'metin.son_indeks':11900,
    'metin.bul_tum':12900, 'metin.degistir_ilk':12800, 'metin.kod_noktalari':213000,
    'json.yaz':52000, 'regex.ara':20600, 'regex.eslesir':20600, 'regex.tum_bul':20800,
    'regex.ara_gruplar':16000, 'regex.derle':822000, 'metin.cift':40200,
    'regex.sinif':33400, 'sirali.birlestir_sirali':424000, 'dizi.esit_mi':48000,
    'obek.obek_kur':205000, 'matris.mat_topla':51600, 'matris.mat_skaler_carp':50000,
    'matris.mat_transpoze':54300, 'matris.kare_transpoze':70300,
    'temel/karsilastir.dizi_esit_mi':48000, 'temel/karsilastir.dizi_karsilastir':54100,
    'istatistik.ist_en_sik':155000,
}

# Her değişiklik ayrı bir geçici kaynakta. Yalnız çıktı farkı kabul edilir.
BOZ = {
    'regex.ara': ('rx_yay(&değişken r, op, x, 0);', 'rx_yay(&değişken r, 0, 88, 0);'),
    'regex.ara_gruplar': ('son_yuva[1] = t.es_son;', 'son_yuva[1] = t.es_bas;'),
    'regex.sinif': ('vektor_kucuk(v, alt) | vektor_buyuk(v, ust)',
                    'vektor_kucuk(v, alt) | vektor_buyuk(v, alt)'),
    'metin.cift': ('vektor_esit(y, b)) { ver baş;', 'vektor_esit(y, a)) { ver baş;'),
    'metin.indeks': ('ver vektor_veya_azalt(x | y);','ver vektor_veya_azalt(x);'),
    'metin.degistir_ilk': ('d[i] = metin_bayt(yeni, 0);', 'd[i] = h;'),
    'metin.tekrarla': ('r = blok; ilk = yanlış;', 'r = ""; ilk = yanlış;'),
    'metin.kod_noktalari': ('iken i < sınır {\n        dizi_ekle(d, bayt[i]',
                            'iken i < sınır {\n        dizi_ekle(d, bayt[0]'),
    'dizi.esit_mi': ('iken i <= na - 256 {', 'iken i <= na - 256 { ver yanlış;'),
    'temel/karsilastir.dizi_esit_mi': ('iken i <= n - 256 {', 'iken i <= n - 256 { ver yanlış;'),
    'temel/karsilastir.dizi_karsilastir': ('eğer tara { i = son; }','eğer tara { ver 1; }'),
    'matris.mat_topla': ('vektor_sakla(sonuc, i, z);','vektor_sakla(sonuc, i, x);'),
    'matris.mat_skaler_carp': ('vektor_sakla(sonuc, i, x * çarpan);','vektor_sakla(sonuc, i, x);'),
    'matris.kare_transpoze': ('blok, 0,4,8,12,','blok, 0,1,8,12,'),
    'matris.mat_transpoze': ('dizi_ekle(düz, x);','dizi_ekle(düz, 0);'),
    'dosya.uzanti': ('değil metin_icerir(yol, ".") { ver "";','değil metin_icerir(yol, ".") { ver yol;'),
    'dosya.satir_oku': ('satir = değer(s);','satir = değer("");'),
    'dosya.cok_satir': ('baytlar[i] == 10 {','baytlar[i] == 12 {'),
    'istatistik.ist_en_sik': ('sayılar[x - alt] == en { ver değer(x);',
                              'sayılar[x - alt] == en { ver değer(üst);'),
    'obek.obek_kur': ('eğer k != i { o[k] = kök; }','eğer k != i { o[k] = o[i]; }'),
}


def kapi(d):
    gorulen = set()
    for ad, n, _, _, komut in olc(d,say=True):
        if ad in gorulen or n != 8192 or not 0 < komut <= TAVAN[ad]:
            raise ValueError((ad,n,komut))
        gorulen.add(ad)
    if gorulen != set(ISLER) or gorulen != TAVAN.keys():
        raise ValueError(gorulen)
    print('LLVM tavanı',len(gorulen),flush=True)


def bozmalari_sina(d, liste):
    for ad, boz in liste:
        grup, = [g for g in lig.GRUP if ad in lig.sec(g,'.')]
        exe = kur(d,grup,[ad],boz=boz)
        p = sp.run([exe.resolve(),'prova'],cwd=d,capture_output=True,encoding='utf-8',timeout=10)
        if p.returncode != 3 or not p.stderr.startswith(f'FARK {ad} 8192 kol=1 '):
            raise ValueError((ad,p.returncode,p.stdout,p.stderr))
        print('KIRMIZI',ad,flush=True)


if __name__ == '__main__':
    lig.sinirla()
    if sys.argv[1:]:
        from ortak import bozma_parcasi
        if bozma_parcasi(bozmalari_sina, BOZ, sys.argv[1:]):
            raise SystemExit(0)
    denetle(lig.oku(TABLO))
    with tempfile.TemporaryDirectory(dir='build',prefix='lig202-') as yol:
        dene(Path(yol),1024)
        kapi(Path(yol))
        if not sys.argv[1:]:
            bozmalari_sina(Path(yol), BOZ.items())
    print('LIG202 OK')
