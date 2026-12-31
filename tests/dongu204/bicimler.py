"""Aynı başlıklar ve sayaçlarla KEMGU ve C gövdelerini üret."""
from dataclasses import dataclass

TIP = dict(tam32="int", tam64="int64_t", tam8="int8_t", dtam8="uint8_t",
           tam16="int16_t", kesirli32="float", kesirli64="double", Oge="Oge")
ON = """yapı Oge { x: tam32; y: tam32; z: tam32; w: tam32; }
yapı Kutu { d: Dizi<tam32>; n: tam32; }
işlev kare204(x: tam32) -> tam32 { ver x*x; }
"""


@dataclass
class Bicim:
    ad: str
    kem: str
    c: str
    tur: str
    kip: str


def kur(ad, k, c, *, sinir="boy", adim=1, ilk=0, tur="tam32", toplam="tam32", kip="duz"):
    eleman = "Dizi<tam32>" if kip == "ic" else tur
    param = {"alan": "s: &Kutu", "ref": "a: &Dizi<tam32>"}.get(kip, f"a: Dizi<{eleman}>")
    bas = "0.0" if toplam.startswith("kesirli") else "0"
    kem = (f"işlev d204_{ad}({param}, b: Dizi<tam32>, c: Dizi<tam32>, n: tam32) -> {toplam} {{ "
           f"değişken t: {toplam} = {bas}; ")
    ct = TIP[toplam]
    kaynak = f"static __attribute__((noinline)) {ct} c_{ad}(PARAM) {{ {ct} t=0; "
    if kip == "alan":
        kaynak += "Kutu *s=g; D *d=s->d; "
    else:
        kaynak += "D *d=" + ("*(D**)g; " if kip == "ref" else "g; ")
    kaynak += ("D **a=d->v; " if kip == "ic" else f"{TIP[tur]} *a=d->v; ")
    kaynak += "int *b=h->v,*c=l->v,boy=d->n; "
    if kip in ("ic", "matris"):
        kem += "değişken i=0; iken i<dizi_boyut(b) { değişken j=0; iken j<n { "
        kem += k+" j=j+1; } i=i+1; }"
        kaynak += "for(int i=0;i<h->n;i++) for(int j=0;j<n;j++) { "+c+" }"
    elif sinir == "icin":
        kem += "için x: a { "+k+" }"
        kaynak += f"for(int i=0;i<d->n;i++) {{ {TIP[tur]} x=a[i]; "+c+" }"
    else:
        if sinir == "yerel":
            kem += "değişken m=dizi_boyut(a); "
            kaynak += "int m=d->n; "
        ks, cs = {"yerel": ("m","m"), "param": ("n","n"), "alan": ("s.n","s->n"),
                  "dizi": ("dizi_boyut(s.d)","d->n"), "boy": ("dizi_boyut(a)","boy")}[sinir]
        if adim < 0:
            ks, cs = f"{ks}-1; iken i>=0", f"{cs}-1;i>=0"
        else:
            ks, cs = f"{ilk}; iken i<{ks}", f"{ilk};i<{cs}"
        ek = "+ "+str(adim) if adim > 0 else "- 1"
        kem += f"değişken i={ks} {{ {k} i=i {ek}; }}"
        kaynak += f"for(int i={cs};i=i {ek}) {{ {c} }}"
    return Bicim(ad, kem+" ver t; }", kaynak+" return t; }", tur, kip)


def liste():
    for sinir in ("boy", "yerel", "param"):
        for ad, k, c in [
            ("topla", "t=t+a[i];", "t+=a[i];"),
            ("tek_alan", "t=t+a[i].x;", "t+=a[i].x;"),
            ("cok_alan", "t=t+a[i].x+a[i].z;", "t+=a[i].x+a[i].z;"),
            ("iki", "t=t+a[i]*b[i];", "t+=a[i]*b[i];"),
            ("uc", "c[i]=a[i]+b[i];", "c[i]=a[i]+b[i];"),
            ("kopyala", "b[i]=a[i];", "b[i]=a[i];"),
        ]:
            yield kur(ad+"_"+sinir, k, c, sinir=sinir, tur="Oge" if "alan" in ad else "tam32")
    yield kur("doldur", "a[i]=i;", "a[i]=i;")
    yield kur("yerinde", "a[i]=a[i]+1;", "a[i]++;")
    yield kur("alan_yaz", "a[i].y=a[i].x;", "a[i].y=a[i].x;", tur="Oge")
    yield kur("iki_adim", "t=t+a[i];", "t+=a[i];", adim=2)
    yield kur("atla_iki", "b[i]=a[i];", "b[i]=a[i];", adim=2)
    yield kur("ters", "t=t+a[i];", "t+=a[i];", adim=-1)
    yield kur("ters_yaz", "b[i]=a[i];", "b[i]=a[i];", adim=-1)
    yield kur("komsu", "t=t+a[i]-a[i-1];", "t+=a[i]-a[i-1];", ilk=1)
    yield kur("suz", "eğer a[i]>3 { t=t+a[i]; }", "if(a[i]>3)t+=a[i];")
    yield kur("say", "eğer a[i]>3 { t=t+1; }", "if(a[i]>3)t++;")
    yield kur("ara", "eğer a[i]==99 { ver i; }", "if(a[i]==99)return i;")
    yield kur("en_buyuk", "eğer a[i]>t { t=a[i]; }", "if(a[i]>t)t=a[i];")
    yield kur("en_kucuk", "eğer a[i]<t { t=a[i]; }", "if(a[i]<t)t=a[i];")
    yield kur("kare", "t=t+kare204(a[i]);", "t+=a[i]*a[i];")
    yield kur("basvuru", "t=t+a[i];", "t+=a[i];", kip="ref")
    for s in ("alan", "dizi"):
        yield kur("kutu_"+s, "t=t+s.d[i];", "t+=a[i];", kip="alan", sinir=s)
    yield kur("genis", "t=t+(a[i] olarak tam64);", "t+=a[i];", toplam="tam64")
    for tur in ("tam8","dtam8","tam16","tam32","tam64","kesirli32","kesirli64"):
        dar = tur in ("tam8","dtam8","tam16")
        for sinir in ("boy","icin"):
            if tur == "tam32" and sinir == "boy":
                continue
            x = "x" if sinir == "icin" else "a[i]"
            y = f"({x} olarak tam32)" if dar else x
            yield kur(tur+"_"+sinir, f"t=t+{y};", f"t+={x};", sinir=sinir,
                      tur=tur, toplam="tam32" if dar else tur)
    yield kur("ic_ice", "t=t+a[i][j];", "t+=((int*)a[i]->v)[j];", kip="ic")
    yield kur("duz_matris", "t=t+a[i*n+j];", "t+=a[i*n+j];", kip="matris")


ISLER = list(liste())
assert len(set(x.ad for x in ISLER)) == len(ISLER) >= 40


def kaynak():
    return ON+"\n".join(x.kem for x in ISLER)+"\n"


def baslik():
    satir, kod = [], []
    for x in ISLER:
        ad, ct = x.ad, TIP[x.tur]
        don = x.kem.split(" -> ")[1].split()[0]
        kod.extend([f"extern {TIP[don]} d204_{ad}(PARAM);", x.c])
        for on in ("c", "d204"):
            kod.append(f"static double f{on}_{ad}(PARAM){{return {on}_{ad}(ARG);}}")
        satir.append(f'{{"{ad}", {x.kip}, T_{x.tur}, sizeof({ct}), fc_{ad}, fd204_{ad}}},')
    return "\n".join(kod+["static Is isler[]={"]+satir+["};",""])
