"""Kurulu genel işlevler, şablonlar ve ölçüm sonuçlarının bire bir hesabı."""
from pathlib import Path
import re
import subprocess as sp
import sys

from lig import IS, KOK, oku, yaz

LIG = Path("docs/drivers/codex198_lig.tsv")
BOY = (64, 8192, 1048576)
OZEL = 'regex.bayt_say'


def envanter():
    genel = {}
    for p in sorted(Path('stdlib').rglob('*.kem*')):
        if p.name.endswith(('.kem','.kem.in')):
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
    mod=ad.split('.')[0]
    if mod.startswith('kripto/'):
        return 'Kitaplık, uyum.h sağlayıcısı ile sabitsüre dizilerinin blok ve dönüşüm maliyeti'
    if mod=='regex' and ad!=OZEL:
        return 'Kitaplık, sabit C deseni karşısında genel ayrıştırıcı ve komut dizileri'
    if mod in ('dosya','ag'):
        return 'Çalışma zamanı, tutamaç işlemleri ve geçici aktarım tamponları'
    if ad in ('dizi.harita','dizi.harita_yerinde_tam','dizi.katla_sag','dizi.filtre') or 'indirgeme' in ad or 'uygun' in ad or ad.startswith(('dizi.say','dizi.bir_mu','dizi.tum_mu')):
        return 'Derleyici, geri çağrı ve dizi döngüsü (C198-001)'
    if mod in ('metin','json') or ad==OZEL:
        return 'Metin taraması, dönüşüm ve tahsis ayrımı için C198-002'
    if IS[ad][2]=='d':
        return 'Derleyici, öğe başına kapasite ve uzunluk denetimi (C198-003)'
    return 'Kitaplık, isler.py içindeki aynı adlı C döngüsüyle karşılaştırıldı'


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
                notlar.append('Komut sınırı, hata kolu')
            if ad in ('matris.mat_birim','matris.mat_iz') and n==8192:
                notlar.append('45×45, 8100 bayt')
            if c/y<.8:
                notlar.append(neden(ad))
            satir.append(f'{ad}\t{tur}\t{IS[ad][3]}\t{n}\t{c:.2f}\t{e:.2f}\t{y:.2f}\t{100*c/y:.2f}\t{e/y:.3f}\t'+(' / '.join(notlar) or '≥80'))
    return '\n'.join(satir)+'\n'


if __name__=='__main__':
    ham=sp.check_output([sys.executable,'-B',KOK/'lig.py','--eski'],encoding='utf-8')
    s=tablo(olcum(ham))
    yaz(LIG,s)
    print(LIG,len(IS),'iş',len(s.splitlines())-1,'satır')
