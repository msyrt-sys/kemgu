"""Ürün işlevlerine bağımsız UTF-8, POSIX yol ve piksel örnekleri uygula."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import posixpath
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path('tools/codex').resolve()))
from dalga32_kilavuz_indeks import konular, masa_yardim, uret
from envanter127 import envanter
from onarim import onarim, BOZ
from gunluk127_olcum import isler, sinama

BAS = """// Beklentiler: python3 tests/drivers/gunluk127/konak.py
kullan drivers::duzenle::tampon::{du_bos, du_bayt, du_imlec_sozcugu, DuTampon};
kullan drivers::duzenle::islem::{du_gecmis, du_geri_al, du_duzelt_sinir, du_metin_baytlari, DuGecmis};
kullan drivers::girdi::secim::{MetinSecimi};
kullan drivers::uygulama::gezgin::{gezgin_hedef};
kullan drivers::ekran::tarama::{tarama_bos,tarama_yaz,tarama_gorunum,tarama_yakinlik};

işlev ayni(t: &değişken DuTampon, s: metin) -> mantıksal {
    eğer t.boy!=metin_uzunluk(s) { ver yanlış; }
    değişken i: tam32=0;
    iken i<t.boy {
        eğer du_bayt(t,i)!=((metin_bayt(s,i) olarak tam32)&255) { ver yanlış; }
        i=i+1;
    }
    ver doğru;
}

işlev main() -> tam32 {
    değişken t: DuTampon=du_bos();
    değişken g: DuGecmis=du_gecmis();
"""


def ornekler():
    metin = 'çığ, ışık ve İpek'
    a, b = re.search(r'ışık', metin).span()
    bas, son = (len(metin[:i].encode()) for i in (a, b))
    yeni = metin[:a] + 'gün' + metin[b:]
    for ilk, bit, ek, bekle in [(0, 0, metin, metin), (bas, son, 'gün', yeni)]:
        boy = len(bekle.encode())
        islem = f'du_duzelt_sinir(&değişken t,&değişken g,{ilk},{bit},du_metin_baytlari("{ek}"),'
        yield f'eğer {islem}{boy-1}) {{ ver 1; }}'
        yield f'eğer değil {islem}{boy}) veya değil ayni(&değişken t,"{bekle}") {{ ver 2; }}'
    for tekrar, s in [(False, metin), (True, yeni), (False, metin)]:
        kip = 'doğru' if tekrar else 'yanlış'
        yield f'eğer değil du_geri_al(&değişken t,&değişken g,{kip}) veya değil ayni(&değişken t,"{s}") {{ ver 3; }}'
    for i, m in enumerate(re.finditer(r'\w+|[^\w]', metin)):
        x, y = (len(metin[:j].encode()) for j in m.span())
        yield f'değişken s{i}: MetinSecimi=du_imlec_sozcugu(&değişken t,{x}); eğer s{i}.bas!={x} veya s{i}.son!={y} {{ ver 4; }}'
    for d, ad in [('/', 'not'), ('/ev', 'çiğ.txt'), ('/ev/is', '/ev/başka'), ('/ev', '')]:
        yol = posixpath.join(d, ad)
        sonuc = f'eğer değil metin_esit(v,"{yol}") {{ ver 5; }}' if ad else 'ver 6;'
        yok = 'ver 7;' if ad else ''
        yield f'eşleş gezgin_hedef("{d}","{ad}") {{ hiç=>{{{yok}}} değer(v)=>{{{sonuc}}} }}'
    yield 'eşleş tarama_bos(0,3,1) { hata(e)=>{} tamam(r)=>{ver 8;} }'
    yield 'eşleş tarama_bos(5,3,0) { hata(e)=>{ver 9;} tamam(r)=>{'
    for i in range(15):
        yield f'tarama_yaz(r,{i%5},{i//5},{i+1});'
    for z in range(1, 5):
        for x, y in [(-1, 0), (0, 0), (2, 3), (6, 4), (7, 5), (8, 0)]:
            px = int((x/8 + (z-1)/2)*5/z)
            py = int((y/6 + (z-1)/2)*3/z)
            renk = 1+px+5*py if 0 <= x < 8 else 0
            yield f'eğer tarama_gorunum(r,{x},{y},8,6,{z})!={renk} {{ ver 10; }}'
        for tus, deger in [('+', min(4, z+1)), ('-', max(1, z-1)), ('0', 1)]:
            yield f'eğer tarama_yakinlik({z},{ord(tus)})!={deger} {{ ver 11; }}'
    yield '} }'


def dogrula(d, kod, hata=0):
    yol = d/'ornek.kem'
    yol.write_text(kod, encoding='utf-8', newline='')
    yol = yol.as_posix()
    # Windows'ta çıplak 'bash' System32'deki WSL'e gider; which PATH sırasına uyar.
    r = subprocess.run([shutil.which('bash') or 'bash', 'otomasyon/chatgpt/dogrula.sh', yol],
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=25)
    if hata:
        if r.returncode != 1 or f'HATA[çalıştır] {yol} exit={hata}\n' not in r.stdout:
            raise AssertionError(r.stdout)
        print('KIRMIZI', hata)
    elif r.returncode or 'CHATGPT_DOGRULA OK' not in r.stdout:
        raise AssertionError(r.stdout)
    else:
        print(r.stdout.strip())


if __name__ == '__main__':
    bas = monotonic()
    sinama()
    kayitlar = konular()
    kabuk = uret(kayitlar)[1].decode()
    masa = ' '.join(masa_yardim(kayitlar).decode().split())
    for no, adim in isler().items():
        s = ' → '.join(adim)
        assert f'`{s}`' in kabuk and s in masa, (no, s)
    print('Kabuk ve masaüstü yardımı OK, 30 iş')
    alanlar = set()
    for satir in list(envanter())[1:]:
        alan, tur, eylem, konum, islev, kapi, rehber = satir.split('\t')
        assert all((tur, eylem, konum, islev, kapi, rehber)), satir
        if tur == 'eylem' or tur == 'tuş':
            alanlar.add(alan)
    assert alanlar == {'Pencere', 'Terminal', 'Düzenle', 'Dosyalar', 'Ayarlar',
                       'İzleyici', 'Görüntüleyici'}, alanlar
    kod = BAS+'\n'.join(ornekler())+'\nver 0;\n}\n'
    with TemporaryDirectory(dir='build', prefix='konak127-') as dizin:
        d = Path(dizin)
        dogrula(d, kod)
        boz = kod.replace('tarama_gorunum(r,0,0,8,6,1)', 'tarama_gorunum(r,0,0,8,6,2)')
        assert boz != kod
        dogrula(d, boz, 10)
        dogrula(d, onarim(BAS))
        print("Onarım sabotajları KIRMIZI", len(BOZ))
    print('KONAK127 OK', kod.count('eğer '), 'koşul', round(monotonic()-bas, 2), 'sn')
