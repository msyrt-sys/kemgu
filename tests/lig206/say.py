"""Her yürütülen LLVM komutunu tek sınıfa yaz. Çalışma zamanı gövdeleri hariç."""
from pathlib import Path
import re
import subprocess as sp
import tempfile

from olcum import KOK, lig, olc

BASLIK = 'iş bayt sürüm ayırma başlık kapı kopya diğer toplam'.replace(' ','\t')
TABLO = Path('docs/drivers/codex206_komut.tsv')


def sinif(fn,s):
    if 'alloca ' in s or re.search(r'@kdl_(dizi_(olustur|kapasite_ayarla)|bolge_ayir)',s):
        return 0
    if re.search(r'\b(icmp|fcmp|br|switch|select)\b',s):
        return 2
    if (fn.startswith(('kdl.boy','kdl.uzunluk','kdl.yer','kdl.veri','kdl.gen'))
        or re.search(r'@kdl[._](boy|uzunluk|metin_uzunluk|yer|veri|gen|dizi_boyut|dizi_kapasite\()',s)):
        return 1
    if re.search(r'\b(load|store)\b|@llvm.mem|@kdl_metin_(baytlar|birlestir|kes)|@kdl\.kopya',s):
        return 3
    return 4


def sayac(ll):
    cikti = []
    fn = ''
    v = [0]*5
    for satir in lig.oku(ll).splitlines():
        s = satir.strip()
        if s.startswith('define '):
            fn = s.split('@')[1].split('(')[0].strip('"').removeprefix('eski_')
        elif s == '}':
            if any(v):
                raise ValueError(fn)
            fn = ''
        elif fn and satir.startswith('  ') and s and not s.startswith((';',']','i32 ','i8 ')):
            v[sinif(fn,s.replace('@eski_','@'))] += 1
            if s.split()[0] in ('br','ret','switch','unreachable'):
                args = ', '.join('i32 '+str(x) for x in v)
                cikti.append(f'  call void @say206({args})')
                v = [0]*5
        cikti.append(satir)
    cikti.append('declare void @say206(i32,i32,i32,i32,i32)')
    hedef = ll.with_suffix('.say.ll')
    lig.yaz(hedef,'\n'.join(cikti)+'\n')
    return hedef


def say(d, eski=True):
    for grup in ('dosya','metin','dizi','sayi'):
        isler = [ad for ad in lig.sec(grup,'.') if ad in olc.ISLER]
        ek = [lig.KOK/'olcu.c','-I'+str(d),'-I'+str(lig.KOK)]
        if grup == 'dosya':
            ek.append('-DDOSYA')
        lig.yaz(d/'isler.h','#include "../lig202/karsilik.h"\n#include "../lig206/say.h"\n'
                +lig.baslik(isler,eski))
        if eski:
            ll = lig.derle(d,'taban',lig.govde(grup,isler,True))
            lig.ayir(ll)
            ek.append(sayac(ll))
        ll = lig.derle(d,'yeni',lig.govde(grup,isler,False))
        exe = lig.bagla(sayac(ll),*ek)
        for n in (64,8192):
            p = sp.run([exe.resolve(),str(n)],cwd=d,capture_output=True,encoding='utf-8',timeout=15)
            if p.returncode:
                raise ValueError((p.returncode,p.stderr))
            kalan = {(ad,kol) for ad in isler for kol in range(1,3 if eski else 2)}
            for satir in p.stderr.splitlines():
                ad,kol,*v = satir.split()
                kalan.remove((ad,int(kol)))
                if len(v)!=5 or sum(map(int,v))<=0:
                    raise ValueError(satir)
                yield ad,n,'206' if kol=='1' else 'taban',list(map(int,v))
            if kalan:
                raise ValueError(kalan)


def metin(d):
    tablo = [BASLIK]
    for ad,n,kol,v in say(d):
        tablo.append('\t'.join(map(str,[ad,n,kol,*v,sum(v)])))
    return '\n'.join(tablo)+'\n'


if __name__ == '__main__':
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='say206-') as td:
        print(metin(Path(td)),end='')
