"""Linux ölçümü. Kıyasın NumPy, CBLAS ve LAPACK bağımlılıkları kapıda gerekmez."""
import os
import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["ISLEMCI216"] = os.environ.get("ISLEMCI228", "18,19")
import numpy as np
from ortak import DIZIN, denetle, derle, girdi, modul, olc, surucu
from kapi import basamak, lu

TUR = int(os.environ.get("TUR228","7"))


def matris(c):
    exe = derle(c.parent, 'yogun', (DIZIN/'matris.kem.in').read_text(encoding='utf-8'))
    for kip,ad in enumerate(("mat_blok_carp","mat_lu","mat_cholesky","mat_coz")):
        n = int(os.environ.get("MAT228",192 if not kip else 128))
        if not 1 <= n <= 1024:
            raise ValueError(n)
        i,j = np.indices((n,n))
        a = [np.where(i == j, 8*n+t, (i*j+i+j+t)%11-5) for t in range(2 if kip else 1)]
        d = np.ravel(a).tolist()
        if not kip:
            b = (i*7+j*3)%13-6
            args = (d,b.ravel().tolist(),n,n,n,65536)
            bek = (a[0]@b).astype(float).ravel().tolist()
        elif kip == 1:
            args = (d,n)
            bek = sum([lu(x.astype(float).ravel().tolist(),n) for x in a],[])
        elif kip == 2:
            args = (d,n)
            bek = np.linalg.cholesky(a).ravel().tolist()
        else:
            b = [(np.arange(n)+3*t)%17-8 for t in range(2)]
            args = (d,np.ravel(b).tolist(),n)
            bek = np.ravel([np.linalg.solve(x,y) for x,y in zip(a,b)]).tolist()
        if sys.argv[1:] and ad not in sys.argv[1:]:
            continue
        for pay in (False,True):
            for tur in ([kip] if kip else [0,4]):
                ham,sure = olc(exe,tur,n,1+pay,tekrar=TUR)
                denetle(ham,[(ad,args,bek)])
                print(ad if tur != 4 else "mat_tam32","iki" if pay else "tek",sure[0],sep="\t",flush=True)
        for blas in (0,1):
            ham,sure = olc(c,kip,blas,n,tekrar=TUR)
            denetle(ham,[(ad,args,bek)])
            print(ad,"BLAS" if blas else "C",sure[0],sep="\t",flush=True)


def veri(ad, c):
    r = random.Random(228)
    if ad == "seyrek":
        matris(c)
        n = 256
        a,b = [np.array([[r.randrange(-7,8) if r.random()<0.05 else 0 for _ in range(n)]
                          for _ in range(n)]) for _ in range(2)]
        def csr(x):
            i,j = x.nonzero()
            return [0]+np.bincount(i,minlength=n).cumsum().tolist(), j.tolist(), x[i,j].tolist()
        yield "csr_carp",(*csr(a),n,b[:,0].tolist(),1),(a@b[:,0]).astype(float).tolist(),"tek"
        yield "csr_iki_carp",(*csr(a),*csr(b),n),(a@b).astype(float).ravel().tolist(),"tek"
    if ad == "fft":
        for n in (4096,4093):
            x,y = [np.array([r.random() for _ in range(n)]) for _ in range(2)]
            def cift(z):
                return np.column_stack((z.real,z.imag)).ravel().tolist()
            yield "fft_gercek",(x.tolist(),),cift(np.fft.fft(x)),str(n)
            yield "fft_karmasik",(cift(x+1j*y),False),cift(np.fft.fft(x+1j*y)),str(n)
    if ad == "goruntu":
        w = 128
        rgb = np.array([r.randrange(256) for _ in range(w*w*3)]).reshape(-1,3)
        yield "rgb_gri",(rgb.ravel().tolist(),),((rgb@[299,587,114]+500)//1000).tolist(),"tek"
        a = rgb[:,0].reshape(w,w)
        arg = (a.ravel().tolist(),w,w)
        d = np.lib.stride_tricks.sliding_window_view(np.pad(a,1,mode="edge"),(3,3))
        yield "bulaniklastir",arg,((d.sum((2,3))+4)//9).ravel().tolist(),"tek"
        k = np.outer([1,2,1],[-1,0,1])
        s = sum(abs((d*m).sum((2,3))) for m in (k,k.T))
        yield "sobel",arg,s.clip(0,255).ravel().tolist(),"tek"
        yield "olcekle",(*arg,w*2,w*2),np.repeat(a,2,0).repeat(2,1).ravel().tolist(),"tek"
    if ad == "ses":
        a,b = [np.array([r.randint(-32768,32767) for _ in range(16384)]) for _ in range(2)]
        yield "ses_karistir",(a.tolist(),b.tolist()),(a+b).clip(-32768,32767).tolist(),"tek"
        y = np.convolve(a,b[:32])[:len(a)]/32768
        yield "ses_suz",(a.tolist(),b[:32].tolist()),y.clip(-32768,32767).astype(int).tolist(),"tek"
        y = (a+np.append(a[1:],a[-1]))/2
        yield "ses_ornekle",(a.tolist(),1,2),np.column_stack((a,y)).astype(int).ravel().tolist(),"tek"
    if ad == "buyuk_sayi":
        x = r.randrange(10**3600)
        y = r.randrange(10**1800)
        a,b = basamak(x),basamak(y)
        yield "buyuk_oku",(str(x),),a,"tek"
        yield "buyuk_yaz",(a,),str(x),"tek"
        yield "buyuk_topla",(a,b),basamak(x+y),"tek"
        yield "buyuk_carp",(a,basamak(x-1)),basamak(x*(x-1)),"tek"
        yield "buyuk_bol",(a,b),basamak(x//y),"tek"


def kiyas(td):
    c = td/"matris"
    subprocess.run(["gcc","-O3","-Wall","-Wextra","-std=c11",DIZIN/"matris.c",
                    "tests/hiz185/saat.c","-lopenblas","-lm","-o",c],check=True)
    print("işlev\tkip\tns",flush=True)
    for ad in ("seyrek","fft","goruntu","ses","buyuk_sayi"):
        _, imzalar, ithal = modul(ad)
        if sys.argv[1:] and not set(sys.argv[1:]).intersection(i[0] for i in imzalar):
            continue
        exe = derle(td,ad,ithal+surucu(imzalar,True))
        for isim,args,bek,kip in veri(ad,c):
            if sys.argv[1:] and isim not in sys.argv[1:]:
                continue
            grup = [(isim,args,bek)]
            ham,sure = olc(exe,*girdi(imzalar,grup),tekrar=TUR)
            denetle(ham,grup)
            print(isim,kip,sure[0],sep="\t",flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as dizin:
        kiyas(Path(dizin))
