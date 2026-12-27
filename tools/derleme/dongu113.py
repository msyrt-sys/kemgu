"""Dalga 113. Bir programda tek ölçüm döngüsü. Derleyici kaynakları salt okunur."""

import argparse
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from deney112 import bagla, ir, kos, oku
from dilsinama110_ortak import RT, SINIR
from dilsinama110_program import c_derle

TIP = dict(tam8="int8_t", tam16="int16_t", tam32="int32_t", tam64="int64_t",
           kesirli32="float", kesirli64="double")
BICIM = ["parametre", "main", "icice", "icin", "sabit", "degisken", "alan",
         "kapanis", "iki", "yaz", "cagri", "parametre_icin"]
N = 65536


def kem(t, b, koru=False):
    ayri = b in ("parametre", "parametre_icin")
    yer = "k.d" if b == "alan" else "d"
    sinir = {"sabit": str(N), "degisken": "uz", "parametre": "uz"}.get(b, f"dizi_boyut({yer})")
    deger = f"{yer}[i] olarak tam64"
    if b == "iki":
        deger += " + (e[i] olarak tam64)"
    if b == "cagri":
        deger = f"kat({deger})"
    ek = f"dizi_yaz(d, i, (i % 61) olarak {t});" if b == "yaz" else ""
    govde = f"""değişken i = 0;
    değişken uz = dizi_boyut({yer});
    iken i < {sinir} {{
        {ek}
        toplam = toplam + ({deger});
        i = i + 1;
    }}"""
    if koru and b in ("iki", "sabit"):
        # İlk eksik elemanda eski erişimi yap. Artımlı sınama yerine
        # LLVM iki üst sınırın küçüğünü döngü öncesinde hesaplayabilir.
        boy = "dizi_boyut(e)" if b == "iki" else "dizi_boyut(d)"
        govde = govde.replace(f"iken i < {sinir}", f"değişken sınır = {sinir}; eğer {boy} < sınır {{ sınır = {boy}; }} iken i < sınır")
        govde += f"\n    eğer i < {sinir} {{ toplam = toplam + ({deger}); }}"
    if b in ("icin", "parametre_icin"):
        govde = "için x: d { toplam = toplam + (x olarak tam64); }"
    on = f"""işlev doldur(n: tam32) -> Dizi<{t}> {{
    değişken v: Dizi<{t}> = dizi_olustur(n);
    değişken j = 0;
    iken j < n {{
        dizi_ekle(v, (j % 97) olarak {t});
        j = j + 1;
    }}
    ver v;
}}
"""
    hazir = ""
    if ayri:
        on += f"""işlev topla(d: &Dizi<{t}>) -> tam64 {{
    değişken toplam: tam64 = 0;
    {govde}
    ver toplam;
}}
"""
        govde = "toplam = toplam + topla(&d);"
    elif b == "kapanis":
        hazir = f"değişken topla = || {{ değişken toplam: tam64 = 0; {govde} ver toplam; }};"
        govde = "toplam = toplam + topla();"
    elif b == "alan":
        on += f"yapı Kutu {{ d: Dizi<{t}>; }}\n"
        hazir = "değişken k = Kutu { d: d };"
    elif b == "iki":
        hazir = "değişken e = doldur(n);"
    elif b == "cagri":
        on += "işlev kat(x: tam64) -> tam64 { ver x * 3 + 1; }\n"
    if b == "icice":
        govde = f"değişken z = 0; iken z < 2 {{ {govde} z = z + 1; }}"
    return on + f"""işlev main() -> tam32 {{
    değişken n = metin_tam(arg_al(1)) olarak tam32;
    değişken tur = metin_tam(arg_al(2)) olarak tam32;
    değişken d = doldur(n);
    {hazir}
    değişken toplam: tam64 = 0;
    değişken j = 0;
    iken j < tur {{
        dizi_yaz(d, j, (j % 71) olarak {t});
        {govde}
        j = j + 1;
    }}
    yazdir_tam64(toplam);
    ver 0;
}}
"""


def c_kodu(t, b):
    ikinci = "T *e=calloc(n,sizeof(T)); for(int i=0;i<n;i++) e[i]=i%97;" if b == "iki" else ""
    ek = "d[i]=i%61;" if b == "yaz" else ""
    x = {"iki": "(int64_t)d[i]+(int64_t)e[i]", "cagri": "3*(int64_t)d[i]+1"}.get(b, "(int64_t)d[i]")
    return f"""#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef {TIP[t]} T;
int main(int argc, char **argv) {{
    int n=atoi(argv[1]), tur=atoi(argv[2]);
    T *d=calloc(n,sizeof(T));
    for(int i=0;i<n;i++) d[i]=i%97;
    {ikinci}
    int64_t toplam=0;
    for(int j=0;j<tur;j++) {{
        d[j]=j%71;
        for(int z=0;z<{2 if b == 'icice' else 1};z++)
            for(int i=0;i<{'65536' if b == 'sabit' else 'n'};i++) {{
                {ek}
                toplam+={x};
            }}
    }}
    printf("%lld\\n",(long long)toplam);
}}
"""


def uzman(ll):
    # Bu deneydeki tüm üreticiler aynı genişlikte. Yalnız okuma/yazma
    # yardımcısındaki genişlik seçimi sabitlenir. Sınır dalı korunur.
    def sec(m):
        return m[0].replace("br i1 %k, label %hiz, label %genel, !prof !905", "br label %hiz")
    return re.sub(r"^define internal .*?@kdl\.(?:al|yaz)\.\w+\([^\n]*\{\n[^}]*}", sec, ll, flags=re.M)


def yonlendir(ll):
    # Toplayıcının geri kenarını bul. doldur ve dış yineleme değişmez.
    ilk = ll.index("@kdl.al.")
    m = re.compile(r"  %\d+ = add i64 [^\n]+\n(?:  (?!br )[^\n]+\n)*  br label %bb\d+$", re.M).search(ll, ilk)
    if not m:
        raise ValueError("Geri kenar bulunamadı")
    return (ll[:m.end()] + ", !llvm.loop !12100" + ll[m.end():]
            + '\n!12100 = distinct !{!12100, !12101}\n!12101 = !{!"llvm.loop.vectorize.width", i32 4}\n')


def rapor(d, ad, ll):
    yol = d / (ad + ".ll")
    yol.write_text(ll, encoding="utf-8")
    opt = d / (ad + "-opt.ll")
    komut = ["clang", "-O2", "-S", "-emit-llvm", "-Rpass=loop-vectorize",
             "-Rpass-analysis=loop-vectorize", "-Rpass-missed=loop-vectorize", yol, "-o", opt]
    mesaj = subprocess.run(komut, check=True, capture_output=True).stderr.decode()
    (d / (ad + ".log")).write_text(mesaj, encoding="utf-8")
    v = "call i64 @llvm.vector.reduce.add" in oku(opt)
    # doldur() ayrı bir döngüdür. Son rapor grubunu oku.
    bol = mesaj.strip().split("[-Rpass-missed=loop-vectorize]")
    son = bol[-1] if bol[-1].strip() else bol[-2]
    neden = list(dict.fromkeys(re.findall(r"(?:loop not vectorized: |:0:0: )(.*?) \[-Rpass-analysis", son)))
    return "evet" if v else "hayır", " | ".join(neden) if not v else "vectorized loop"


def tasir(ll):
    # Aynı toplama erişimini son turda ilk geçersiz indekse kaydır.
    pat = r"(  %\d+ = call \w+ @kdl\.al\.\w+\(ptr %\w+, i32 )(%\d+)(\))"
    m = re.search(pat, ll)
    if not m:
        raise ValueError("okuma bulunamadı")
    return ll[:m.start()] + f"  %ileri = add i32 {m[2]}, 1\n{m[1]}%ileri)" + ll[m.end():]


def panik(d, ll):
    x = bagla(d, "tasma", tasir(ll), RT)
    p = subprocess.run([SINIR, x, str(N), "1"], capture_output=True, timeout=30)
    if not p.returncode or f"(i={N}, boyut={N})".encode() not in p.stderr:
        raise ValueError((p.returncode, p.stdout, p.stderr))
    return p.returncode, p.stdout, p.stderr


def dene(d, t, b, kisa):
    from olcum113 import karsilastir
    ll = ir(d, kem(t, b))
    yeni = uzman(ir(d, kem(t, b, True)) if b in ("sabit", "iki") else ll)
    fark = ["genişlik"] if uzman(ll) != ll else []
    if b in ("sabit", "iki"):
        # Dizi boyları, sabit ve artan i negatif olamaz. Tur sayısı
        # dışarıdan geliyor, dış döngünün işaretli karşılaştırmasını koru.
        yer = yeni.index("call i32 @kdl.boy(", yeni.index("define i32 @main"))
        yeni = yeni[:yer] + yeni[yer:].replace("icmp slt i32", "icmp ult i32", 2)
        fark.append("umin")
    if rapor(d, "ara", yeni)[0] == "hayır":
        yeni = yonlendir(yeni)
        fark.append("VF4")
    c = d / "es.c"
    c.write_text(c_kodu(t, b), encoding="utf-8")
    kos(["clang", "-O2", "-fwrapv", c, "-o", d / "es"])
    once, neden = rapor(d, "once", ll)
    sonra, _ = rapor(d, "sonra", yeni)
    kosular = [d / "es", bagla(d, "once", ll, RT), bagla(d, "sonra", yeni, RT)]
    if panik(d, ll) != panik(d, yeni):
        raise ValueError("panik değişti")
    olcum = karsilastir(d, b, {i: [x, str(N), "2" if kisa else "512"]
                                for i, x in enumerate(kosular)}, 1 if kisa else 3)
    c, k, y = olcum[::2]
    print(t, b, once, sonra, c, k, y, round(k/c, 3), round(k/y, 3),
          "+".join(fark) or "aynı", neden, sep="\t", flush=True)


def ana():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kisa", action="store_true")
    ap.add_argument("--tip", nargs="+", default=TIP)
    ap.add_argument("--bicim", nargs="+", default=BICIM)
    ap.add_argument("--ir", action="store_true", help="IR çiftlerini build/ altında sakla")
    a = ap.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    print("tip\tbiçim\tvektör\tsonra\tC_us\tK_us\tD_us\tK/C\tK/D\tIR\tLLVM")
    with TemporaryDirectory(dir="build", prefix="b113-") as td:
        d = Path(td)
        if a.ir:
            import shutil
            from tempfile import mkdtemp
            hedef = Path(mkdtemp(dir="build", prefix="ir113-"))
            print(hedef, file=sys.stderr)
        c_derle(d, "sure")
        for t in a.tip:
            for b in a.bicim:
                dene(d, t, b, a.kisa)
                if a.ir:
                    for dosya in [*d.glob("*.ll"), *d.glob("*.log")]:
                        shutil.copyfile(dosya, hedef / f"{t}-{b}-{dosya.name}")


if __name__ == "__main__":
    ana()
