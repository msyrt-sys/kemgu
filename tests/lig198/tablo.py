"""Kurulu genel işlevler, şablonlar ve ölçüm sonuçlarının bire bir hesabı."""
from pathlib import Path
import re
import subprocess as sp
from statistics import median
import sys

from lig import IS, KOK, oku, yaz

LIG = Path("docs/drivers/codex198_lig.tsv")
BOY = (64, 8192, 1048576)
OZEL = 'regex.bayt_say'


def envanter():
    genel = {}
    for p in sorted(Path('stdlib').rglob('*.kem*')):
        if p.name.endswith(('.kem','.kem.in')):
            if p.suffix=='.in' and p.with_suffix('').exists():   # şablonun kurulmuş biçimi var
                continue
            modul = str(p.relative_to('stdlib')).split('.kem')[0]
            for ad in re.findall(r'^genel\s+işlev\s+(\w+)', oku(p), re.M):
                isim = modul+'.'+ad
                if isim in genel:
                    raise ValueError(isim)
                genel[isim] = 'şablon' if p.suffix=='.in' else 'genel'
    if set(IS)-set(genel) != {OZEL}:
        raise ValueError(set(IS)-set(genel))
    genel[OZEL]='iç'
    return genel


def kapsam(ad,tur):
    if tur=='şablon':
        return 'Kurulu modül değil, ayrı .kem.in şablonu'
    if ad in ('kuyruk.kuyruk_ekle','yigin.yigin_it'):
        return 'Tek ekleme, amorti sabit, kapasite aşımı ayırıcıya bağlı'
    if ad.startswith(('dosya.','ag.')):
        return 'Sabit işlem veya işletim sistemi yolu, veri yükü yok'
    if ad.startswith('kripto/'):
        return 'Sabit blok, anahtar, indis veya uzunluk sınaması'
    if ad.startswith(('opsiyonel.','sonuc.')):
        return 'Tek taşıyıcı, dış işlem sayısı sabit'
    return 'Skaler veya sabit sayıda öğe'


def neden(ad):
    mod,fn=ad.split('.')
    kem,c,tur,_=IS[ad]
    if 'sifre_sifir32'==fn:
        return 'Kitaplık dört sözcük ekliyor, C aynı tamponu memset ile dolduruyor'
    if 'sifre_baytlara'==fn:
        return 'Kitaplık kaydırarak ayırıyor, küçük sonlu C doğrudan memcpy kullanıyor'
    if mod.startswith('kripto/'):
        return 'Kitaplık sabitsüre dizileri işliyor, uyum.h aynı vektörde yerel sağlayıcıyı çağırıyor'
    if ad==OZEL:
        return 'Derleyici, dört denetimli vektör yükü ve yatay toplam, C metin.h içinde doğrudan yüklüyor'
    if ad=='regex.derle':
        return 'Kitaplık komut ve iki bağımsız argüman dizisi kuruyor, C düz deseni tek arabelleğe açıyor'
    if mod=='regex':
        if fn=='grup_metin':
            return 'Kitaplık grup aralığını ve metin kesimini denetliyor (C198-002)'
        return 'Kitaplık her çağrıda desen derleyip geçiş kuruyor, C metin.h içinde sabit deseni arıyor'
    if mod in ('dosya','ag'):
        if fn in ('uzanti','yol_birlestir'):
            return 'Kitaplık yol parçalarını metin yerleşikleriyle işliyor, C doğrudan bayt arıyor veya kopyalıyor'
        return 'Çalışma zamanı tutamaçları ve aktarım tamponları var, bu süreye sistem çağrısı da dahil'
    if '|' in kem:
        return 'Derleyici döngüde dolaylı geri çağrı bırakabiliyor, C koşulu gövdeye alıyor (C198-001)'
    if mod=='metin':
        if fn in ('bos_mu','dolu_mu','sarmala','uzunluk'):
            return 'Çalışma zamanında ayrı yerleşik çağrısı var, C doğrudan ilk baytı veya strlen kullanıyor'
        if fn in ('kes','on_ek_kaldir','son_ek_kaldir','kes_arasi','basharf_buyut'):
            return 'Çalışma zamanı kısa kesitte bile tüm uzunluğu ölçüyor (C198-002)'
        if fn in ('birlestir','birlestir_uc','birlestir_liste','tekrarla','doldur_sol','doldur_sag'):
            return 'Kitaplık parçaları art arda işliyor, C bir() ile tek sonuç ayırıyor'
        if 'kdl_metin_' in c:
            return 'Aynı çalışma zamanı işlevini sarmalayan iki yol ölçüldü, küçük farkın nedeni ayrışmadı'
        if 'str' in c and 'chr' in c:
            return 'Kitaplık baytları tarıyor, C karşılığı doğrudan libc araması kullanıyor'
        return 'Kitaplık metin yerleşiklerini çağırıyor, isler.py içindeki C doğrudan baytlar üzerinde çalışıyor'
    if mod=='json':
        if fn=='json_alan':
            return 'Kitaplık çeşit ve alan dizilerini açıyor, C tek anahtar üzerinde strcmp çağırıyor'
        return 'Kitaplık metin_baytlari ve metin_baytlardan ile kopyalıyor, C denetlerken çıktıyı yazıyor'
    if mod=='matris':
        return 'Kitaplık matris biçimi ve indisleri denetliyor, C sabit deney biçiminin düz dizisini işliyor'
    if mod=='obek':
        return 'Kitaplık yığın düzenini denetimli dizi erişimleriyle kuruyor, C ele() doğrudan indisliyor'
    if mod=='tablo':
        return 'Kitaplık sondalama boyunca dizi sınırlarını denetliyor, C işaretçi üzerinden geziyor'
    if mod=='rastgele':
        return 'Kitaplıkta ardışık üreteç adımları ve dizi erişimleri var, C aynı adımı döngü içinde hesaplıyor'
    if fn.endswith('en_sik') or fn.endswith('medyan') or 'sirala' in fn:
        return 'Kitaplık sıralı dizi yardımcılarını çağırıyor, C qsort kullanıyor'
    if 'varyans' in fn or 'sapma' in fn:
        return 'Kitaplık kare toplamını iki yarıda tutuyor, C doğrudan __int128 topluyor'
    if mod=='temel/matematik':
        return 'Kitaplık denetimli sayı yardımcılarını çağırıyor, C obeb döngüsünü doğrudan kuruyor'
    if 'memcmp' in c or 'memcpy' in c:
        return 'Derleyici denetimli dizi döngüsü üretiyor, C blok işlemi kullanıyor'
    if tur=='d':
        return 'Kitaplık başlık ve kapasiteyi ayrı çağrılarla kurup öğe ekliyor (C198-003)'
    return 'Derleyici indis sınırı denetimli okuma üretiyor, C deney boyunu kullanarak doğrudan okuyor'


def olcum(veri):
    sonuc={}
    for satir in veri.splitlines():
        ad,boy,c,yeni,eski,say=satir.split()
        k=(ad,int(boy))
        if k in sonuc or ad not in IS or min(float(c),float(yeni),float(eski))<=0 or say!='0':
            raise ValueError(satir)
        sonuc[k]=[float(x) for x in (c,eski,yeni)]
    return sonuc


def boylar(ad):
    return (64,4096) if 'rastgele_aygit_' in ad else BOY


def tablo(veri):
    genel=envanter()
    if set(veri)!={(ad,n) for ad in IS for n in boylar(ad)}:
        raise ValueError('Eksik veya fazladan ölçüm')
    def sira(ad):
        if ad not in IS:
            return (float('inf'),ad)
        c,e,_=veri[ad,boylar(ad)[1]]
        return (c/e,ad)
    satir=['işlev\ttür\tgirdi\tbayt\tC_ns\ttaban_ns\tyeni_ns\tC_yüzde\thızlanma\tnot']
    for ad in sorted(genel,key=sira):
        tur=genel[ad]
        if ad not in IS:
            satir.append(f'{ad}\t{tur}\t-\t-\t-\t-\t-\t-\t-\t'+kapsam(ad,tur))
            continue
        for n in boylar(ad):
            c,e,y=veri[ad,n]
            notlar=[]
            if 'rastgele_aygit_' in ad:
                notlar.append('4096 üstü sözleşmede hata')
            if ad=='regex.derle' and n>65536:
                notlar.append('Komut sınırı, kitaplık bayt dizisine kopyalayıp doğruluyor, C doğrudan doğruluyor')
            if ad in ('matris.mat_birim','matris.mat_iz') and n==8192:
                notlar.append('45×45, 8100 bayt')
            if c/y<.8 and not (ad=='regex.derle' and n>65536):
                notlar.append(neden(ad))
            satir.append(f'{ad}\t{tur}\t{IS[ad][3]}\t{n}\t{c:.2f}\t{e:.2f}\t{y:.2f}\t{100*c/y:.2f}\t{e/y:.3f}\t'+(' / '.join(notlar) or '≥80'))
    return '\n'.join(satir)+'\n'


def ortanca(turlar):
    if not turlar or any(t.keys()!=turlar[0].keys() for t in turlar):
        raise ValueError('Tur kapsamları farklı')
    return {k:[median(t[k][i] for t in turlar) for i in range(3)] for k in turlar[0]}


if __name__=='__main__':
    turlar=[]
    for _ in range(3):
        ham=sp.check_output([sys.executable,'-B',KOK/'lig.py','--eski'],encoding='utf-8')
        turlar.append(olcum(ham))
    s=tablo(ortanca(turlar))
    yaz(LIG,s)
    print(LIG,len(IS),'iş',len(s.splitlines())-1,'satır')
