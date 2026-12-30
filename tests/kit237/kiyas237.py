"""Lig 215'i iki bağlantı sırasıyla çalıştırıp her kolun en kısa süresini al."""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit232"))
from kiyas import lig, olc

TABAN = "983d47997ef3f8f2d7cab8957e2e6ad7103a76a9"


# Yerinde sıralama aynı tamponda tekrarlanırsa sonraki girdiler sıralı olur.
# Küçük işte saat çözünürlüğünü aşmak için aynı girdinin bağımsız kopyaları.
TOPLU = """
    if(boy==64 && (!strcmp(tip,"yerinde") || !strcmp(tip,"artan") ||
                   !strcmp(tip,"azalan") || !strcmp(tip,"yazi"))){
        tur=256;
        D *g=kdl_bolge_ayir(b,tur*sizeof(D));
        size_t boyut=(size_t)dx.n*dx.en;
        for(int i=0;i<tur;i++){
            g[i]=dx;
            g[i].v=kdl_bolge_ayir(b,(size_t)dx.kap*dx.en);
            memcpy(g[i].v,dx.v,boyut);
        }
        uint64_t bas=saat();
        for(int i=0;i<tur;i++){
            x=&g[i];
            z=f(ARG);
        }
        uint64_t bit=saat();
        for(int i=0;i<tur;i++)if(!esit(a.bicim,z,(R)&g[i]))abort();
        *r=z;
        return (double)(bit-bas)/tur;
    }
"""


def iki_sira(d, desen, surec):
    # C karşılıkları aynıdır. Bağlantı ve saat sırasının etkisini
    # dengelemek için iki KEMGU gövdesinin yerini birlikte değiştir.
    bagla, kaynak = lig.bagla, lig.kaynak

    def toplu(once, sonra, saat, *ek):
        kod = lig.oku(saat)
        basla = "    uint64_t bas=saat();"
        if kod.count(basla) != 1:
            raise ValueError("Saatin başlangıcı bulunamadı")
        lig.yaz(saat, kod.replace(basla, TOPLU + basla))
        # Aynı hizalama üç kolda da küçük işlevlerin önbellek satırına denk gelme farkını azaltır.
        return bagla(once, sonra, saat, *ek, "-mllvm", "-align-all-functions=6")

    def ters(ad, eski):
        return kaynak(ad, not eski)

    sonuc = {}
    try:
        lig.bagla = toplu
        for sira in (kaynak, ters):
            lig.kaynak = sira
            cikti = StringIO()
            with redirect_stdout(cikti):
                olc(d, desen, surec)
            baslik, *veri = cikti.getvalue().splitlines()
            tur = {}
            for satir in veri:
                ad, n, c, e, y, _, _ = satir.split("\t")
                if sira is ters:
                    e, y = y, e
                tur[ad, n] = tuple(map(float, (c, e, y)))
            if not tur or len(tur) != len(veri) or (sonuc and tur.keys() != sonuc.keys()):
                raise ValueError("Eksik ölçüm")
            for k, v in tur.items():
                sonuc[k] = tuple(map(min, v, sonuc.get(k, v)))
    finally:
        lig.bagla, lig.kaynak = bagla, kaynak
    print(baslik)
    for (ad, n), (c, e, y) in sonuc.items():
        print(ad, n, c, e, y, f"{100*c/y:.2f}", f"{e/y:.3f}", sep="\t")


if __name__ == "__main__":
    lig.sinirla()
    lig.TABAN = sys.argv[1] if len(sys.argv) > 1 else TABAN
    desen = sys.argv[2] if len(sys.argv) > 2 else "."
    if hasattr(os, "sched_getaffinity"):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
        print(os.sched_getaffinity(0), os.getloadavg(), file=sys.stderr)
    with tempfile.TemporaryDirectory(dir="build", prefix="olc237-") as dizin:
        iki_sira(Path(dizin), desen, 25)
