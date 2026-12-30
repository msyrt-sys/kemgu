"""Lig215'in uç değerlerini koru, dalga tabanına karşı her yolu ayrıca zorla."""
from pathlib import Path
import subprocess
import sys
import tempfile

from makine import TABAN
from esle import KOD, MODUL
from olcum import KOK, degistir, lig

# 215 tam tabloyu karşılaştırıyor. Ayrıca seçimlik değeri, taşınan
# anahtarı ve silinmiş yuvadan geçen aramayı her turda gözle.
AL = """
işlev al246(t: Dizi<tam32>, x: tam32) -> tam64 {
    eşleş tablo_bul(t, x) {
        değer(v) => { ver v olarak tam64; }
        hiç => { ver 4294967296; }
    }
    ver -1;
}
"""
TASI = """
        D *uu=eski_tablo_olustur(a,2*k),*ww=tablo_olustur(b,2*k);
        for(int j=0;j<k;j++){
            int *v246=w->v;
            if(v246[1+2*k+j]!=1)continue;
            int x246=v246[1+j],y246=v246[1+k+j];
            BAK(al246,al246(b,w,x246)==y246&&eski_al246(a,u,x246)==y246);
            BAK(tasi,tablo_koy(b,ww,x246,y246)==eski_tablo_koy(a,uu,x246,y246));
        }
        BAK(tasi,ayni(uu,ww));
        int z246=(int)sec();
        BAK(al246,al246(b,ww,z246)==eski_al246(a,uu,z246));
        BAK(var246,tablo_var_mi(b,ww,z246)==eski_tablo_var_mi(a,uu,z246));
"""
# Her turda büyük bir tam sayı ve tam olarak temsil edilen, noktalı bir kesir.
SAYI = """
        int64_t v246=INT64_C(1000000000)+sec();
        MET(yaz215,i%2?v246:-v246);
        double f246=sec()+0.125;
        MET(kesirli64_kisa,f246);
        MET(json_kesirli,-f246);
        snprintf(s,sizeof s,"%u.%04u",sec(),sec()%10000);
        MET(oku215,s);
        BAK(kesir246,bit_esit(ondalik215(b,s),eski_ondalik215(a,s)));
"""


def eslik(d, grup, boz=False):
    surucu = lig.oku(KOK / "eslik.c")
    ek = KOD[grup]
    if grup == "dizi":
        ek += AL
        surucu = degistir(surucu, "CIFT(D*,tek215,D*);",
                          "CIFT(D*,tek215,D*);\nCIFT(int64_t,al246,D*,int);")
        son = "BAK(tablo_son,ayni(w,u));"
        surucu = degistir(surucu, son, son + TASI)
    if grup == "json":
        son = "MET(yaz215,t);"
        surucu = degistir(surucu, son, son + SAYI)
    c = d / (grup + ".c")
    lig.yaz(c, surucu)
    ikili = []
    for eski in (True, False):
        kod = "\n".join(lig.kaynak(m, eski) for m in MODUL[grup].split())
        if boz and not eski:
            kod = degistir(kod, "ver değer(t[1 + k + bas]);", "ver değer(t[1 + bas]);")
        ll = lig.derle(d, grup + str(int(eski)) + ("_boz" if boz else ""), kod + "\n" + ek)
        if eski:
            lig.ayir(ll)
        ikili.append(ll)
    exe = lig.bagla(*ikili, "-D" + grup.upper(), c).resolve()
    # İlk sabit örneklerden sonra da en az yüz bin rastgele tur.
    if boz:
        sonuc = subprocess.run([exe, "128"], cwd=d, capture_output=True, timeout=10)
        if sonuc.returncode != 3 or not sonuc.stderr.startswith(b"FARK al246 "):
            raise ValueError((sonuc.returncode, sonuc.stderr))
        print("KIRMIZI", sonuc.stderr.decode().strip(), flush=True)
    else:
        subprocess.run([exe, "100128"], cwd=d, check=True, timeout=120)


def calistir():
    lig.sinirla()
    lig.TABAN = TABAN
    with tempfile.TemporaryDirectory(dir="build", prefix="eslik246-") as yol:
        for grup in ("json", "dizi", "metin"):
            eslik(Path(yol), grup)
        eslik(Path(yol), "dizi", True)


if __name__ == "__main__":
    calistir()
