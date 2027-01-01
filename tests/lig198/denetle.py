"""Süre yerine 8 KiB başına yürütülen LLVM komutları ve sonuçlar."""
from pathlib import Path
import subprocess as sp
import tempfile
import sys

from eslik import dene
from lig import GRUP, IS, kur, sec, sinirla
from tablo import LIG, boylar, envanter, oku

TAVAN = {
    'kripto/cekirdek/sifre_cekirdek.sifre_sifir32':56000,
    'kripto/cekirdek/sifre_cekirdek.sifre_baytlara':300000,
    'metin.bos_mu':30, 'metin.dolu_mu':42, 'metin.sarmala':50,
    'metin.birlestir_liste':170, 'metin.son_indeks':22000,
    'metin.say':18000, 'metin.bul_tum':21000,
    'metin.sadece_rakam_mi':21000,'metin.sadece_harf_mi':25000,
    'metin.kirp_sol':22500, 'metin.kirp_sag':22000,
    'regex.bayt_say':18000, 'json.yaz':50000, 'json.json_ayristir':45000,
    'regex.ara':27000, 'regex.eslesir':27000, 'regex.degistir':27500,
    'regex.tum_bul':27500, 'regex.ara_gruplar':48000, 'regex.derle':1900000,
    'eslem.eslem_sil_anahtar':65000, 'eslem.eslem_sil_deger':76000,
    'dizi.say_tam':115000, 'dizi.aralik_adim':49000,
    'karma.karma_dizi_tam':86000, 'istatistik.ist_varyans':116000,
    'temel/sayisal.varyans':116000,
}

# Kaynakta tam bir eşleşme, ardından başarılı derleme ve yalnız hedefte
# çıktı farkı. Çökme veya yanlış hata kodu bozma kanıtı değildir.
BOZ = {
    'metin.dolu_mu': ('ver değil bos_mu(s);', 'ver bos_mu(s);'),
    'metin.son_indeks': ('değilse { i = i - 16; }', 'değilse { ver değer(i - 1); }'),
    'metin.kirp_sol': ('vektor_esit(v, bos)) { i = i + 16;', 'vektor_esit(v, bos)) { ver s;'),
    'metin.kirp_sag': ('vektor_esit(v, bos)) { son = son - 16;', 'vektor_esit(v, bos)) { ver s;'),
    'istatistik.ist_varyans': ('= ist_varyans64(xs, n);', '= ist_varyans64(xs, n) + 1;'),
    'temel/sayisal.varyans': ('tam32_sigdir(varyans64(xs, n),', 'tam32_sigdir(varyans64(xs, n) + 1,'),
    'kripto/cekirdek/sifre_cekirdek.sifre_sifir32': ('i = i - 4;', 'i = i - 5;'),
    'kripto/cekirdek/sifre_cekirdek.sifre_baytlara': ('dizi_ekle(b,x olarak sabitsüre<dtam8>);',
                                                     'dizi_ekle(b,(x>>8) olarak sabitsüre<dtam8>);'),
    'metin.bos_mu': ('ver metin_bayt(s, 0) == 0;', 'ver metin_bayt(s, 0) != 0;'),
    'metin.birlestir_liste': ('parcalar[0], ayrac), parcalar[1]', 'parcalar[0], ""), parcalar[1]'),
    'metin.bul_tum': ('dizi_ekle(konumlar, i);','dizi_ekle(konumlar, i + 1);'),
    'metin.sadece_rakam_mi': ('vektor_max(v) > 57','vektor_max(v) > 55'),
    'metin.sadece_harf_mi': ('i = i + 16; }\n            değilse { ascii = yanlış;', 'ver yanlış; }\n            değilse { ascii = yanlış;'),
    'regex.derle': ('dizi_ekle(op, 4);', 'dizi_ekle(op, 3);'),
    'regex.degistir': ('c[e.baslangic + j] = y[j];','c[e.baslangic + j] = 97;'),
    'regex.ara_gruplar': ('eğer vektor_veya_azalt(vektor_esit(v, h)) { sür = yanlış; }\n                        değilse { poz', 'eğer yanlış { sür = yanlış; }\n                        değilse { poz'),
    'dizi.aralik_adim': ('değişken kalan = boy - 1;', 'değişken kalan = boy - 2;'),
    'eslem.eslem_sil_deger': ('dizi_ekle(sonuc, vs[i]);','dizi_ekle(sonuc, vs[0]);'),
    'karma.karma_dizi_tam': ('(h olarak tam64) * 131', '(h olarak tam64) * 130'),
}


def kayit():
    genel=envanter()
    beklenen={(ad,tur,str(n)) for ad,tur in genel.items()
              for n in (boylar(ad) if ad in IS else ['-'])}
    for s in oku(LIG).splitlines()[1:]:
        ad,tur,g,n,c,e,y,oran,hiz,notlar=s.split('\t')
        beklenen.remove((ad,tur,n))
        if not notlar:
            raise ValueError(ad)
        if ad in IS:
            if (g!=IS[ad][3] or min(float(c),float(e),float(y))<=0
                    or oran!=f'{100*float(c)/float(y):.2f}' or hiz!=f'{float(e)/float(y):.3f}'):
                raise ValueError(s)
    if beklenen:
        raise ValueError(beklenen)
    print(sum(t=='genel' for t in genel.values()),'genel işlev,',len(IS),'ölçüm işi')


def kapi(d):
    olcu={}
    for grup in GRUP:
        isler=[ad for ad in sec(grup,'.') if ad in TAVAN]
        if not isler:
            continue
        exe=kur(d,grup,isler,say=True)
        for satir in sp.check_output([exe,'prova'],encoding='utf-8',timeout=10).splitlines():
            ad,n,_,_,komut=satir.split()
            if n!='8192' or ad in olcu or not 0<int(komut)<=TAVAN[ad]:
                raise ValueError(satir)
            olcu[ad]=int(komut)
    if olcu.keys()!=TAVAN.keys():
        raise ValueError(olcu)
    print('LLVM',olcu,flush=True)


def bozmalari_sina(d, liste):
    for ad, boz in liste:
        grup,=[g for g in GRUP if ad in sec(g,'.')]
        exe=kur(d,grup,[ad],boz=boz)
        p=sp.run([exe,'prova'],capture_output=True,encoding='utf-8',timeout=10)
        if p.returncode!=3 or not p.stderr.startswith(f'FARK {ad} 8192 kol=1 '):
            raise ValueError((ad,p.returncode,p.stderr))
        print('KIRMIZI',ad,flush=True)


if __name__=='__main__':
    sinirla()
    if sys.argv[1:]:
        from ortak import bozma_parcasi
        if bozma_parcasi(bozmalari_sina, BOZ, sys.argv[1:]):
            raise SystemExit(0)
    with tempfile.TemporaryDirectory(dir='build',prefix='kapi198-') as td:
        dene(Path(td),4096)
        kapi(Path(td))
        if not sys.argv[1:]:
            bozmalari_sina(Path(td), BOZ.items())
    kayit()
    print('LIG198 OK')
