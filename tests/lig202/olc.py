"""Dalga 198 saatinde yalnız 202 işleri. Yerel Git tabanı görev commit'idir."""
from pathlib import Path
import os
import re
from statistics import median
import subprocess as sp
import sys
import tempfile

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'lig198'))
import lig

lig.TABAN = 'dca5684077e62f1069a5379e58fc2fc01cd07cff'
ISLER = """regex.derle regex.ara regex.eslesir regex.tum_bul regex.ara_gruplar
metin.indeks metin.son_indeks metin.degistir_ilk metin.bul_tum metin.kod_noktalari
metin.tekrarla metin.birlestir_uc metin.birlestir_liste
matris.mat_topla matris.mat_skaler_carp matris.mat_transpoze dizi.esit_mi
temel/karsilastir.dizi_esit_mi temel/karsilastir.dizi_karsilastir
dosya.satir_oku dosya.oku_satirlar dosya.uzanti sirali.birlestir_sirali
istatistik.ist_en_sik obek.obek_kur json.yaz""".split()


lig.IS['matris.kare_transpoze'] = (
    'ver mat_transpoze(x,n,n);',
    'if(n<0||(long)n*n!=x->n)abort();D *d=dizi(b,x->n);'
    'for(int j=0;j<n;j++)for(int i=0;i<n;i++)d->v[j*n+i]=x->v[i*n+j];DON(d);',
    'd','kare')
ISLER.append('matris.kare_transpoze')


def karsilik(ad, c):
    k, _, tur, g = lig.IS[ad]
    lig.IS[ad] = k, c, tur, g


for ad, kip in zip(ISLER[1:5], ('ARA','ESLESIR','TUM','GRUP')):
    desen = re.search(r'derle\(("[^"]+")\)', lig.IS[ad][0])[1]
    karsilik(ad, f'DON(rx202(b,s,{desen},{kip}));')
# Paketlemenin büyüyen dizi maliyeti derlemeyi gölgelemesin.
k, c, tur, g = lig.IS['regex.derle']
lig.IS['regex.derle'] = k.replace('= [];', '= dizi_olustur(3*dizi_boyut(r.op));'), c, tur, g
karsilik('regex.derle','DON(derle202(b,s));')
karsilik('metin.bul_tum',"""D *d=dizi(b,0);S p=s;
    while((p=strchr(p,'Z')))ek202(d,p++-s);DON(d);""")
karsilik('metin.kod_noktalari','DON(kod202(b,s));')
karsilik('json.yaz','DON(json202(b,s));')
karsilik('dosya.satir_oku','DON(oku202(b,1));')
karsilik('dosya.oku_satirlar','DON(oku202(b,0));')
karsilik('temel/karsilastir.dizi_karsilastir',"""
    for(int i=0;i<x->n&&i<y->n;i++)
        if(x->v[i]!=y->v[i])DON(x->v[i]<y->v[i]?-1:1);
    DON((x->n>y->n)-(x->n<y->n));""")
karsilik('sirali.birlestir_sirali',"""
    int m=sig((long)x->n+y->n),i=0,j=0; D *d=dizi(b,m);
    for(int k=0;k<m;k++)d->v[k]=(j==y->n||(i<x->n&&x->v[i]<=y->v[j]))
        ?x->v[i++]:y->v[j++];DON(d);""")


karsilik('dosya.uzanti', "if(!strchr(s,'.'))DON(\"\");" + lig.IS['dosya.uzanti'][1])
karsilik('istatistik.ist_en_sik', """
    if(!n)DON(YOK);
    int alt=x->v[0],ust=alt;
    for(int i=1;i<n;i++){
        if(x->v[i]<alt)alt=x->v[i];
        if(x->v[i]>ust)ust=x->v[i];
    }
    long fark=(long)ust-alt;
    if(fark<n&&fark<65536){
        int *v=kdl_bolge_ayir(b,(fark+1)*sizeof(int)),en=0;
        memset(v,0,(fark+1)*sizeof(int));
        for(int i=0;i<n;i++){int k=++v[x->v[i]-alt];if(k>en)en=k;}
        for(int i=0;i<n;i++)if(v[x->v[i]-alt]==en)DON(x->v[i]);
        abort();
    }""" + lig.IS['istatistik.ist_en_sik'][1])

# Çok baytlı aday, sabit sınıf ve çok satırlı dosya yollarını da ölç.
for ad, temel, eski, yeni, c, girdi in [
    ('metin.cift', 'metin.indeks', '"Z"', '"Z31"',
     'S p=strstr(s,"Z31");DON(p?p-s:YOK);','cift202'),
    ('regex.sinif','regex.ara','Z[0-9]{2}','[0-9]{2}',
     'DON(rx202(b,s,"[0-9]{2}",ARA));','ara'),
    ('dosya.cok_satir','dosya.oku_satirlar','"kaynak"','"kaynak"',
     'DON(oku202(b,0));','satir202')]:
    k, _, tur, _ = lig.IS[temel]
    if k.count(eski)!=1:
        raise ValueError(ad)
    lig.IS[ad] = k.replace(eski,yeni), c, tur, girdi
    ISLER.append(ad)


def kur(d, grup, isler, **ayar):
    return lig.kur(d, grup, isler, baslik_ek='#include "../lig202/karsilik.h"\n', **ayar)


def olc(d, desen='.', say=False, tekrar=3, kurucu=kur):
    for grup in lig.GRUP:
        isler = [ad for ad in lig.sec(grup, desen) if ad in ISLER]
        if not isler:
            continue
        exe = kurucu(d, grup, isler, eski=not say, say=say)
        sonuc = {}
        for _ in range(1 if say else tekrar):
            for l in sp.check_output([exe.resolve()] + (['prova'] if say else []),
                                     cwd=d, timeout=90, encoding='utf-8').splitlines():
                ad, n, *v = l.split()
                sonuc.setdefault((ad, int(n)), []).append(list(map(float,v)))
        for anahtar, veri in sonuc.items():
            yield (*anahtar, *map(median,zip(*veri)))


if __name__ == '__main__':
    lig.sinirla()
    if hasattr(os,'sched_getaffinity'):
        os.sched_setaffinity(0,{max(os.sched_getaffinity(0))})
    with tempfile.TemporaryDirectory(dir='build',prefix='olc202-') as td:
        for ad,n,c,y,e,_ in olc(Path(td), *sys.argv[1:]):
            print(ad,n,c,e,y,f'{100*c/e:.2f}',f'{100*c/y:.2f}',f'{e/y:.3f}',sep='\t',flush=True)
