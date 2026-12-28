"""Yalnız deney ELF'inde her turda tahliye iste, sonraki turun verisini doğrula."""
import argparse
from functools import partial
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest.mock import patch

from hazirla import degis, kaynak, derle
from olc import kos
from sinir import ozet


def sik(w, ad, adet, adim, *, pencere=False):
    yol, ek = kaynak(w, ad, adet, adim)
    once, giris = yol.read_text(encoding='utf-8').rsplit('işlev kullanici_main(', 1)
    giris = giris.replace('{', '{\n    kem_tahliye_esik_ayarla(0);', 1)
    if ad == 'masaustu':
        # Eşik karşılaştırması sıkıdır. Boş bölgede sıfır eşik de devir
        # yaptırmaz. Her işte küçük bir canlı metni sonraki tura taşı.
        giris, n = re.subn(r'iken doğru \{\s*olcu_dur\(i,p\);', '''değişken sira140: metin="0";
    iken doğru {
        olcu_dur(i,p);
        eğer değil kag_esit(sira140,tam_metin(i)) { ver 25; }''', giris)
        assert n == giris.count('i=i+1;') == 4
        giris = giris.replace('i=i+1;', 'i=i+1; sira140=tam_metin(i);')
    if ad == 'dosyalar':
        # ge_pencere_kos gibi durumu dış çağrıdan ödünç al. Yeni liste
        # öncekinin yerini almadan önce eski satırı, etiketini ve adını oku.
        giris = degis(giris, 'değişken i: tam64=0;', '''ver pencere140(&değişken g,p);
}
işlev pencere140(g: &değişken GeDurum,p: tam64) -> tam64 {
    değişken i: tam64=0;''')
        giris = degis(giris, 'ge_liste(&değişken g,', 'ge_liste(g,')
        if pencere:
            # Üretimdeki koşullu pencere döngüsü ile sonsuz döngüyü ayır.
            giris = degis(giris, 'iken doğru {\n        olcu_dur(i,p);', '''değişken m: PencereMasa=pnc_masa(GE_MASA_GEN,GE_MASA_YUK);
    eğer değil pnc_ac(&değişken m,1,64,48,480,264) { ver 24; }
    iken m.odak>=0 {
        olcu_dur(i,p);''')
        giris = degis(giris, 'olcu_dur(i,p);', '''olcu_dur(i,p);
        eğer i>0 {
            eğer dizi_boyut(g.girdiler)!=2 { ver 21; }
            eğer değil kag_esit(dizi_al(g.girdiler,1).ad,"a.txt") { ver 22; }
            eğer değil kag_esit(dizi_al(g.girdiler,1).etiket,"a.txt  2") { ver 23; }
        }''')
    yol.write_text(once+'işlev kullanici_main('+giris, encoding='utf-8', newline='')
    return yol, ek


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mimari', choices=('x86_64', 'aarch64'))
    p.add_argument('ad', choices=('masaustu', 'dosyalar'))
    p.add_argument('--derle', action='store_true')
    p.add_argument('--pencere', action='store_true')
    a = p.parse_args()
    arm = a.mimari == 'aarch64'
    if a.pencere and a.ad != 'dosyalar':
        p.error('--pencere yalnız Dosyalar için geçerli')
    with TemporaryDirectory(dir='build', prefix='s140-') as tmp, patch('hazirla.kaynak', partial(sik, pencere=a.pencere)):
        w = Path(tmp).resolve()
        if a.derle:
            derle(w, arm, a.ad, 1000, 100, True)
        else:
            for (ad, kip), seri in kos(w, arm, [a.ad], 1000, 100, 'tahliye').items():
                ozet(ad, kip, seri, 1000, 100)
                if not a.pencere:
                    assert seri[-1][-2]-seri[0][-2] >= 1000, ad
