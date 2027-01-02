"""Kayıt onarımlarını tek tek geri alır. Her bozma kendi maddesini düşürmeli, ötekini düşürmemeli."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import traceback

import arm_kabuk_parite
import kayit365
from ag_arm_derle import derle
from bekle import BeklemeAsimi

# (dosya, eski, yeni, düşmesi beklenen maddeler)
KULLANICI = [
    ('duzenle', 'değişken fd: tam64 = sis_ac(yol,1);', 'değişken fd: tam64 = sis_ac(yol,11);', {'M16', 'M16-masa'}),
    ('duzenle', 'değişken a: tam64 = sis_dosya_akis(fd,2,t.boy olarak tam64);',
     'eğer t.boy>65536 { ver -27; } değişken a: tam64 = sis_dosya_akis(fd,2,t.boy olarak tam64);', {'M17', 'M16-ext2'}),
    ('masaustu', 'ver masa_alt(BELGE_SINIRI,SIS_AKIS_SINIRI);', 'ver BELGE_SINIRI;', {'M7'}),
    ('masaustu', '{ b.ezme=simdi; ver -116; }', '{ b.ezme=simdi; }', {'M9-uyar', 'M9-ez'}),
    ('masaustu', 've simdi!=b.ezme', '', {'M9-ez'}),
    ('masaustu', '// Düşen adımın hedefi başkasının olabilir: yalnız biten adımlar geri alınır.',
     'eğer r!=0 { sis_sil(a.hedef); }', {'T4', 'T5'}),
    ('masaustu', 'eğer term_betik_eksik(&a) {', 'eğer term_betik_eksik(&a) ve yanlış {', {'M14'}),
    ('masaustu', 've (c==38 veya c==59 veya c==60 veya c==62 veya c==124)', 've yanlış', {'M14'}),
    ('masaustu', 'değil cift ve (c==38 veya', '(c==38 veya', {'M14-duz'}),
    ('masaustu', 'değilse { term_duzen(t,TusOlayi::Yok,yanlış,yazi); }', '', {'T6'}),
    ('masaustu', '(t.tur==MENU_TAKVIM ve t.takvim.duzen ve', '(yanlış ve', {'T6'}),
    ('tablo', 'eğer a.sayi_mi { ver a.sayi<b.sayi; }', '', {'T1'}),
    ('tablo', '231 => { ver 397; }', '231 => { ver 924; }', {'T1-harf'}),
    ('tablo', 'eğer dizi_boyut(s.sayi)>0 ve ', 'eğer yanlış ve ', {'T2'}),
    ('tablo', 'dizi_ekle(ham,v olarak tam8);', 'dizi_ekle(ham,(v&127) olarak tam8);', {'T3'}),
    ('tablo', 'değişken y: tam32=1;', 'değişken y: tam32=0;', {'T2', 'T8'}),
    ('hesap', 'eğer r!=0 veya sis_alan(b,0)<=HESAP_GECMIS_BOY-boy {', 'eğer doğru {', {'T7'}),
]
CEKIRDEK = [
    ('e.imlec=0; ver 0;', 'ver 0;', {'V3'}),
    ('eşleş kd_hedef_bos(d,dst) { hata(e)=>{ver hata(e);} tamam(ok)=>{} }', '', {'T4', 'T9', 'T9-bos'}),
    ('eğer src.indeks==dst.indeks { ver kd_ext2_tasi(d,k,s,src,dst); }', '', {'V1-kip', 'V1-dizin', 'M8-ext2'}),
    ('eşleş kd_tasi_nitelik(d,src,dst) { hata(e) => { ver hata(e); } tamam(ok) => { } }', '', {'V1-bag'}),
    ('eşleş kv_tum(d,src,1048576) {', 'eşleş kv_tum(d,src,65536) {',
     {'M8-tasi', 'M8-var', 'M7-alt'}),
]


# ARM64 seri düzenleyicinin sorusu (M15). Ölçen: arm_kabuk_parite.duzenle.
SORU = [
    ('eğer n>=256 { tasti=doğru; }', 'eğer n>=256 { }', 'METIN UZUN'),
    ('iken n>0 ve (av_bayt::oku_u8(b,n)&192)==128 { n=n-1; }\n        } değilse eğer c>=32 {\n            eğer n>=256',
     '} değilse eğer c>=32 {\n            eğer n>=256', 'BULUNAMADI'),
]


def boz(metin, eski, yeni):
    assert metin.count(eski) == 1 and eski != yeni, (metin.count(eski), eski)
    return metin.replace(eski, yeni)


def dene(derleyici, ad, beklenen):
    dusen = kayit365.main(derleyici, [True])[True]
    print('BOZMA', ad, sorted(dusen), flush=True)
    assert dusen == beklenen, (ad, dusen, beklenen)


def kos(derleyici):
    with TemporaryDirectory(dir='build', prefix='s365-') as td:
        w = Path(td).resolve()
        ozgun, imaj = kayit365.KAYNAK, kayit365.IMAJ
        for ad, eski, yeni, beklenen in KULLANICI:
            for k in ('duzenle', 'masaustu', 'tablo', 'hesap'):
                s = (ozgun/f'{k}.kem').read_text(encoding='utf-8')
                (w/f'{k}.kem').write_text(boz(s, eski, yeni) if k == ad else s, encoding='utf-8')
            kayit365.KAYNAK = w
            dene(derleyici, eski[:60], beklenen)
        kayit365.KAYNAK = ozgun
        # Çekirdek bozmaları ayrı maddeleri vurur, tek imaj yeter.
        t = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
        hepsi = set()
        for eski, yeni, beklenen in CEKIRDEK:
            t = boz(t, eski, yeni)
            hepsi |= beklenen
        (w/'bozuk.kem').write_text(t, encoding='utf-8')
        kayit365.IMAJ = derle(w, derleyici, w/'bozuk.kem')
        dene(derleyici, 'çekirdek', hepsi)
        kayit365.IMAJ = imaj
        ozgun = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
        for i, (eski, yeni, iz) in enumerate(SORU):
            (w/'soru.kem').write_text(boz(ozgun, eski, yeni), encoding='utf-8')
            bozuk = derle(w/f's{i}', derleyici, w/'soru.kem')
            try:
                arm_kabuk_parite.kos(w/f'p{i}', bozuk)
            except (AssertionError, BeklemeAsimi):
                son = traceback.format_exc()
                assert iz in son and 'in duzenle' in son, son
                print('BOZMA', eski[:60], iz, flush=True)
            else:
                raise AssertionError((eski, 'yeşil kaldı'))


if __name__ == '__main__':
    kos(sys.argv[1])
