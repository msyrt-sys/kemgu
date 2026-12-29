"""Her bozma kendi derlenebilir geçici dosyasında beklenen çıkışla yakalanmalı."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from olc200 import D, MASA, YUZ, govde, oku


def kontrol(w, ad, kod, beklenen=0):
    yol = w/(ad+'.kem')
    yol.write_text(kod, encoding='utf-8', newline='')
    r = subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', yol], capture_output=True,
                       text=True, encoding='utf-8', timeout=45)
    if beklenen:
        assert r.returncode == 1 and f'HATA[çalıştır] {yol} exit={beklenen}\n' in r.stdout, r
    else:
        assert r.returncode == 0 and 'CHATGPT_DOGRULA OK' in r.stdout, r
    print(ad, 'çıkış', beklenen)


def degistir(s, eski, yeni):
    assert s.count(eski) == 1, eski
    return s.replace(eski, yeni)


def sinir(w):
    sis = oku(Path('runtime/kullanici/ortak/kem_sis.kem'))
    masa = oku(MASA)
    s = oku(YUZ).replace('genel ', '')
    s += sis[sis.index('çıplak işlev sis_metin_adres('):sis.index('çıplak işlev sis_metin(')]
    s += next(l for l in sis.splitlines() if 'işlev sis_alan(' in l)+'\n'
    s += govde(masa, 'term_sayi_koy') + govde(masa, 'masa_kopyala') + govde(masa, 'masa_doldur')
    s += next(l for l in masa.splitlines() if l.startswith('sabit MASA_GLIF_EK:'))+'\n'
    s += govde(masa, 'masa_glif_tablosu')
    s += oku(D/'sinir.kem.in')
    kontrol(w, 'sinir', s)
    kontrol(w, 'renk', degistir(s, 've sis_alan(p,1)==anahtar', ''), 53)
    kontrol(w, 'dolgu', degistir(s, 'v=v|(v<<32)', 'v=v|(v<<31)'), 52)
    kontrol(w, 'kopya', degistir(s, 'sis_alan(oku,i+3)', 'sis_alan(oku,i+2)'), 51)


def serit(w):
    # 179'un RAM ekranı 2048 olayda her pikseli bağımsız baştan çizer.
    masa = oku(MASA)
    sis = oku(Path('runtime/kullanici/ortak/kem_sis.kem'))
    s = oku(YUZ).replace('genel ', '')
    s += sis[sis.index('çıplak işlev sis_metin_adres('):sis.index('çıplak işlev sis_metin(')]
    s += next(l for l in sis.splitlines() if 'işlev sis_alan(' in l)+'\n'
    s += govde(masa, 'term_sayi_koy') + govde(masa, 'masa_alt')
    s += masa[masa.index('sabit MASA_IZ_BAS:'):masa.index('çıplak işlev masa_iz_al(')]
    s += govde(masa, 'masa_iz_tasi')
    deney = oku(Path('tests/drivers/hiz179/kare.kem.in'))
    s += degistir(deney, '        y=0;\n        iken y<64 {', '''        eğer tur==0 {
            güvensiz {
                eğer sunulan179!=96*64 { ver 54; }
                eğer değil masa_fark_sun(istek,iz,arka,96,0,96,0,64,doğru) veya sunulan179!=96*64 { ver 55; }
                // Önce tek renk etiketinden renkli piksel yuvasına geç.
                değişken ilk: tam32=yuzey_oku(arka,88,56);
                yuzey_yaz(arka,88,56,ilk+1);
                eğer değil masa_fark_sun(istek,iz,arka,96,0,96,0,64,doğru) { ver 57; }
                değişken son: tam32=yuzey_oku(arka,95,63);
                yuzey_yaz(arka,95,63,son+1);
                eğer değil masa_fark_sun(istek,iz,arka,96,0,96,0,64,doğru) veya yuzey_oku(on,95,63)!=son+1 { ver 56; }
                yuzey_yaz(arka,88,56,ilk);
                yuzey_yaz(arka,95,63,son);
                eğer değil masa_fark_sun(istek,iz,arka,96,0,96,0,64,doğru) { ver 57; }
            }
        }
        y=0;
        iken y<64 {''')
    kontrol(w, 'serit', s)
    kontrol(w, 'tekrar', degistir(s, 'veya değil degisti veya', 'veya'), 55)
    kontrol(w, 'sonpiksel', degistir(s, 'veya d!=sis_alan(q,3)', ''), 56)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='b200-') as td:
        sinir(Path(td))
        serit(Path(td))
