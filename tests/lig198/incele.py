"""C198-001/002/003 için en küçük örnekler. Yalnız geçici LLVM kopyası değişir."""
from pathlib import Path
import re
import subprocess as sp
import tempfile

from lig import KOK, bagla, baslik, derle, govde, oku, sinirla, yaz

ORNEK = """işlev katla(x: Dizi<tam32>, f: işlev(tam32,tam32) -> tam32) -> tam32 {
    değişken t = 0;
    için z: x { t = f(t,z); }
    ver t;
}
işlev dene(x: Dizi<tam32>) -> tam32 { ver katla(x,|a: tam32,c: tam32| a+c); }
işlev kesit(s: metin) -> metin { ver metin_kes(s,1,16); }
işlev ayir(n: tam32) -> Dizi<tam32> { ver dizi_olustur(n); }
"""


def incele(d):
    ll=derle(d,'ornek',ORNEK)
    print(ORNEK)
    for satir in oku(ll).splitlines():
        if 'call ' in satir and re.search(r'@(?:katla|kdl_metin_kes|kdl_dizi_|kdl_bolge_)|call i32 %',satir):
            print(satir)
    isler=['dizi.indirgeme_tam']
    yaz(d/'isler.h',baslik(isler,False))
    ll=derle(d,'dizi',govde('dizi',isler,False))
    for ek in ('',' inlinehint',' alwaysinline'):
        ir,n=re.subn(r'^(define i32 @indirgeme_tam\(.*?\)) \{',r'\1'+ek+' {',oku(ll),flags=re.M)
        if n!=1:
            raise ValueError(n)
        p=d/'dene.ll'
        yaz(p,ir)
        opt=sp.check_output(['clang','-O3','-Wno-override-module','-S','-emit-llvm',p,'-o','-'],encoding='utf-8')
        gov=re.search(r'^define .*?@lig_dizi_indirgeme_tam\(.*?^}',opt,re.S|re.M)
        if not gov:
            raise ValueError('sarmalayıcı yok')
        print(ek or 'özgün',flush=True)
        for s in gov[0].split('@lig_dizi_indirgeme_tam(')[-1].splitlines():
            if 'call ' in s and ('@llvm.' not in s or 'vector.reduce' in s):
                print(s,flush=True)
        exe=bagla(p,KOK/'olcu.c','-I'+str(d),'-I'+str(KOK))
        sp.run([exe],check=True,timeout=10)


if __name__=='__main__':
    sinirla()
    with tempfile.TemporaryDirectory(dir='build') as td:
        incele(Path(td))
