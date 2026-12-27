"""D bölümündeki sıcak işlemlerin bağımsız, tek döngülü küçük karşılıkları."""

from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from dilsinama110_ortak import derle, karsilastir, kos, oku
from dilsinama110_program import c_derle

# Verinin her iki dilde aynı olması için bir dosya kullanılır.
ISLER = {
    "ifade": (
        "kullan stdlib::dosya::{oku_satirlar};",
        """
    eşleş oku_satirlar(arg_al(1)) {
        hata(_) => { ver 1; }
        tamam(ss) => { için s: ss { x = x + (metin_tam(s) olarak tam32); } }
    }""",
        "while (fgets(s,sizeof s,f)) x+=atoi(s);",
    ),
    "bicim": (
        "kullan stdlib::metin::{bol_metin};",
        """
    iken i < n {
        x = x + dizi_boyut(bol_metin("bir iki üç dört beş"," "));
        i = i + 1;
    }""",
        """for(int i=0;i<n;i++){
        strcpy(s,"bir iki üç dört beş");
        for(char *p=strtok(s," ");p;p=strtok(NULL," "))x++;
    }""",
    ),
    "depo": (
        "kullan stdlib::sirali::{sirali_konum};",
        """
    değişken d: Dizi<tam32> = [];
    iken i < 256 { dizi_ekle(d, i); i = i + 1; }
    iken i < n { x = x + sirali_konum(d, i % 256); i = i + 1; }""",
        """
    int d[256];
    for(int i=0;i<256;i++)d[i]=i;
    for(int i=256;i<n;i++){int l=0,h=256;
        while(l<h){int m=(l+h)/2;if(d[m]<i%256) l=m+1;else h=m;}
        x+=l;
    }""",
    ),
    "zamanlayici": (
        "",
        """
    değişken d: Dizi<tam32> = [];
    iken i < n { dizi_ekle(d, i % 19); i = i + 1; }
    için v: d { eğer v > 4 { x = x + v; } }""",
        """
    int *d=ayir(n,sizeof(int));for(int i=0;i<n;i++)d[i]=i%19;
    for(int i=0;i<n;i++)if(d[i]>4)x+=d[i];free(d);""",
    ),
    "sikistir": (
        "kullan stdlib::dosya::{ikili_oku};",
        """
    eşleş ikili_oku(arg_al(1)) {
        hata(_) => { ver 1; }
        tamam(d) => { için b: d { x = x + (b olarak tam32); } }
    }""",
        """unsigned char d[8192];size_t k;
    while((k=fread(d,1,sizeof d,f)))for(size_t i=0;i<k;i++)x+=d[i];""",
    ),
    "renk": (
        "",
        """
    değişken s = dosya_oku(arg_al(1));
    değişken boy = metin_uzunluk(s);
    iken i < boy { yaz_bayt(metin_bayt(s, i) olarak tam32); i = i + 1; }""",
        "int b;while((b=getc(f))!=EOF)putchar(b);",
    ),
}


def olc(d, ad):
    ithal, govde, c = ISLER[ad]
    n = 40000 if ad == "bicim" else 1000000
    f = d / "girdi"
    f.write_bytes(b"1203\n" * (n // 5))
    kem = derle(
        d,
        ithal
        + f"""
işlev main() -> tam32 {{
    değişken i = 0;
    değişken x = 0;
    değişken n = metin_tam(arg_al(2)) olarak tam32;
    {govde}
    yazdir_tam(x);
    ver 0;
}}
""",
        ad,
    )
    kaynak = d / "k.c"
    kaynak.write_text(
        """#include "ortak.h"
int main(int argc,char **argv) {
    char s[64]; int x=0,n=atoi(argv[2]); FILE*f=ac(argv[1],"rb");
"""
        + c
        + """
    printf("%d\\n",x);fclose(f);return 0;
}
""",
        encoding="utf-8",
    )
    exe = d / "k"
    kos(["clang", "-O2", "-Itest/programlar110", kaynak, "-o", exe])
    sonuc = []
    for x in (exe, kem):
        sure = []
        bellek = []
        for _ in range(3):
            kayit = d / "sayac"
            kayit.unlink(missing_ok=True)
            cikti = kos([d / "sure_c", kayit, x, f, str(n)], True)
            if x == exe:
                bekle = cikti
            else:
                karsilastir(ad, cikti, bekle)
            t, b = map(int, oku(kayit).split())
            sure.append(t)
            bellek.append(b)
        sonuc.extend([median(sure), median(bellek)])
    print(ad, *sonuc, flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        c_derle(d, "sure")
        for ad in ISLER:
            olc(d, ad)
