"""Yerel git tabanı ile çalışma ağacını aynı süreçte karşılaştır."""
import subprocess as sp
import tempfile
from pathlib import Path
from lig import KOK, ayir, derle, kaynak, oku, sinirla

MODUL = {
    'metin':'metin regex',
    'dizi':'temel/denetli sirali dizi karma eslem istatistik temel/sayisal',
    'cekirdek':'kripto/cekirdek/sifre_cekirdek',
}


def dene(d, adet):
    ek = []
    for grup, yollar in MODUL.items():
        for eski in (True,False):
            kod = [kaynak(y, eski) for y in yollar.split()]
            if grup!='cekirdek':
                kod.append(oku(KOK/(grup+'198.kem.in')))
            if grup=='dizi':
                kod.append(oku(KOK/'sayi198.kem.in'))
            ll=derle(d,grup+str(int(eski)),'\n'.join(kod))
            if eski:
                ayir(ll)
            ek.append(ll)
    exe=d/'eslik.exe'
    sp.run(['clang','-Wno-override-module','-O2','-Iruntime',*ek,KOK/'eslik.c',
            'build/kdl_runtime.o','-lm','-o',exe],check=True,timeout=45)
    sp.run([exe,str(adet)],check=True,timeout=180)
    import resource
    # panik182.sh ile aynı sınır. Boru kullanan Linux'ta sıfır bile
    # döküm yardımcısını başlatır ve beklenen SIGABRT gecikebilir.
    _, ust = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (1 if ust else 0, ust))
    panik=[]
    for kip in ('0','1'):
        p=sp.run([exe,'panik',kip],capture_output=True,timeout=5)
        if not p.returncode or b'sonuc donus tipine sigmiyor (varyans)' not in p.stderr+p.stdout:
            raise ValueError((p.returncode,p.stderr))
        panik.append((p.returncode,p.stdout,p.stderr))
    if panik[0]!=panik[1]:
        raise ValueError(panik)
    print('Varyans taşması aynı çıkış ve ileti',panik[0][0])


if __name__=='__main__':
    sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='eslik198-') as td:
        dene(Path(td),100000)
