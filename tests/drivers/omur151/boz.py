"""ARM64 konuğunda her seferinde tek bir düzeltmeyi geçici kaynakta geri al."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dosya
import hazirla
import karma
import olay
import olc
from hazirla import UYG, degis, surec_elf
from sinir import sinirla

ESIK = 'kem_tahliye_esik_ayarla(0);'
KOPYA = 'ver metin_kes(sis_dize(kayit),0,boy olarak tam32);'
AYRI = '''güvensiz {
        değişken p: tam64=malloc(boy+1) olarak tam64;
        eğer p==0 { sis_cik(12); }
        değişken i: tam64=0;
        iken i<boy { sis_bayt_koy(p+i,sis_bayt_al(kayit+i)); i=i+1; }
        sis_bayt_koy(p+boy,0); ver sis_dize(p);
    }'''


def kirmizi(ad, neden, dene):
    try:
        dene()
    except (AssertionError, ValueError) as hata:
        if neden not in str(hata):
            raise
        print('KIRMIZI151', ad, str(hata)[:180], flush=True)
        return
    raise AssertionError('Yakalanmayan değişiklik '+ad)


def yaz(w, ad, eski, yeni):
    yol = ad+'.kem'
    s = (UYG/yol).read_text(encoding='utf-8')
    (w/yol).write_text(degis(s, eski, yeni), encoding='utf-8', newline='')


def dosyalar(w):
    with patch.object(dosya, 'UYG', w):
        for ad, eski, yeni, neden in (
            ('ayrı tahsis', KOPYA, AYRI, 'elf büyüdü'),
            ('ödünç ad', KOPYA, 'ver sis_dize(kayit);', 'KOPYA151'),
            ('sonlandırıcı', 'sis_bayt_koy(kayit+boy,0);', '', 'SON151'),
            ('argüman', 'kag_koy(p,0,0); kag_koy(p,1,0);', '', 'ADRES151'),
            ('eşik', ESIK, '', 'elf büyüdü'),
            ('pencere', 'iken doğru {\n        eğer m.odak<0 { ver 0; }', 'iken m.odak>=0 {', 'elf büyüdü'),
            ('panel', 'iken doğru {\n        eğer sis_olay_bekle(p,3,-1) <',
             'iken p!=0 {\n        eğer sis_olay_bekle(p,3,-1) <', 'elf büyüdü'),
        ):
            yaz(w, 'dosyalar', eski, yeni)
            kirmizi(ad, neden, lambda: dosya.kos(True, 256, ad == 'panel'))
        # Eşik çağrısının tanımı kalsın ki yalnız derleme bayrağının etkisi ölçülsün.
        yol = w/'dosyalar.kem'
        s = surec_elf.TAHLIYE.read_text(encoding='utf-8')+'\n'+(UYG/yol.name).read_text(encoding='utf-8')
        yol.write_text(s, encoding='utf-8', newline='')
        with patch.object(surec_elf, 'TAHLIYELI', surec_elf.TAHLIYELI-{'dosyalar'}):
            kirmizi('derleme bayrağı', 'elf büyüdü', lambda: dosya.kos(True, 256))


def diger(w):
    with patch.object(olay, 'UYG', w):
        for ad in ('saat', 'kelime_avi', 'yilan', 'daha'):
            yaz(w, ad, ESIK, '')
            kirmizi(ad, ad+' sabit kalmadı', lambda: olay.kos(True, [ad], False))
    with patch.object(hazirla, 'UYG', w):
        yaz(w, 'sunucu', ESIK, '')
        sonuc = olc.kos(w, True, ['sunucu'], 1000, 100, 'bugun')
        kirmizi('sunucu', 'elf sabit kalmadı',
                lambda: sinirla('sunucu', 'tahliye', sonuc['sunucu', 'tahliye'], arm=True))
    with patch.object(karma, 'UYG', w):
        yaz(w, 'masaustu', 'masa_gecici_ciz(t,0,MASA_BOLGE_WEB_CIZ,hiç);', 'web_ciz_icerik(t);')
        kirmizi('tarayıcı', "('elf', (", lambda: karma.kos(True))


if __name__ == '__main__':
    for uygulama in (dosyalar, diger):
        with TemporaryDirectory(dir='build', prefix='boz151-') as tmp:
            uygulama(Path(tmp).resolve())
