"""Dalga 112. Yalnız geçici dizinde derlenen, tek değişkenli deneyler."""

import re
from pathlib import Path

from dilsinama110_ortak import DER, EK, kos, oku
from dilsinama110_program import KOK, c_derle

EKLER = Path("test/dilsinama")
RT = Path("runtime/kdl_runtime.c")


def degistir(s, once, sonra):
    if s.count(once) != 1:
        raise ValueError((once, s.count(once)))
    return s.replace(once, sonra)


def nesne(d, ad, metin):
    c = d / (ad + ".c")
    o = c.with_suffix(".o")
    c.write_text(metin, encoding="utf-8")
    kos(["clang", "-O2", "-g", "-Iruntime", "-c", c, "-o", o])
    return o


def okuma_deneyi(ll, ad):
    # İlk blok okuması yerine deney dosyanın tamamını okur ve EOF/hata döner.
    # SSA numaralarına bağlı kalma. Satır kipini ve döngünün devamını değiştirme.
    bas = re.search(r"^define .* @stdlib\.dosya\.ikili_oku\(", ll, re.M).start()
    son = ll.index("\n}", bas)
    cagri = re.search(r"@kdl_dosya_parca_oku\(ptr (%\w+), i64 (%\w+), ptr (%\w+), i32 \d+, i32 0\)",
                      ll[bas:son])
    if not cagri:
        raise ValueError("ikili_oku blok çağrısı bulunamadı")
    rho, h, dizi = cagri.groups()
    tur, arg = ("i64", h) if ad == "oku112" else ("ptr", "%a0")
    yeni = f"@{ad}({tur} {arg}, ptr {rho}, ptr {dizi})"
    return (ll[:bas] + degistir(ll[bas:son], cagri[0], yeni) + ll[son:]
            + f"\ndeclare i32 @{ad}({tur}, ptr, ptr)\n")


def deney(d, ad, ll, rt):
    # Derleyici dışarıdan çağrılmayan işlevi `internal` yazar, deney gövdeyi adıyla bulur.
    ll = re.sub(r"^define internal ", "define ", ll, flags=re.M)
    if ad == "ifade":
        s = oku(RT)
        for imza, don in (("int32_t kdl_metin_tam_gecerli", "1"), ("int64_t kdl_metin_tam", "v")):
            bas = imza + "(const char *s) {"
            ek = oku(EKLER / "sayi112.inc") if don == "1" else ""
            s = degistir(s, bas, ek + bas + f"\n    int64_t v; if (kisa112(s, &v)) return {don};")
        rt = nesne(d, "sayi", s)
    elif ad in ("renk", "bicim"):
        bas = ll.index("define void @bas(")
        son = ll.index("\n}", bas)
        ll = ll[:bas] + """declare void @kdl_yaz_metin(ptr)
define void @bas(ptr %rho, ptr %a0) {
  call void @kdl_yaz_metin(ptr %a0)
  ret void""" + ll[son:]
    elif ad == "depo":
        # Bu programın iki çağrısında da ayraç tek boşluktur.
        ll = degistir(ll, "define ptr @stdlib.metin.bol_metin", "declare ptr @bol112(ptr, ptr, ptr)\ndefine ptr @stdlib.metin.bol_metin")
        ll = ll.replace("call ptr @stdlib.metin.bol_metin(", "call ptr @bol112(")
        if "call ptr @bol112(" not in ll:
            raise ValueError(ad)
    elif ad == "sikistir":
        ll = okuma_deneyi(ll, "oku112")
    elif ad == "zamanlayici":
        # Puan dizisini bir kere seç. Her erişim hâlâ kdl.al.i32 ile.
        a = ll.index('define i32 @"seç"')
        b = ll.index("\n}", a)
        govde = ll[a:b]
        # Dizge sırası derleyiciyle değişir, bu yüzden adı içeriğinden bul.
        no = {}
        for kip in ("SJF", "PRI", "EDF"):
            m = re.search(rf'^@\.str\.(\d+) = .*"{kip}\\00"', ll, re.M)
            if not m:
                raise ValueError(kip)
            no[kip] = m[1]
        govde = degistir(govde, "entry:", """entry:
  %sjf = call i1 @kdl.esit(ptr %a2, ptr @.str.{SJF})
  %pri = call i1 @kdl.esit(ptr %a2, ptr @.str.{PRI})
  %edf = call i1 @kdl.esit(ptr %a2, ptr @.str.{EDF})
  %su = getelementptr %Isler, ptr %a0, i32 0, i32 1
  %on = getelementptr %Isler, ptr %a0, i32 0, i32 2
  %si = getelementptr %Isler, ptr %a0, i32 0, i32 3
  %sr = getelementptr %Durum, ptr %a1, i32 0, i32 3
  %x = select i1 %edf, ptr %si, ptr %sr
  %y = select i1 %pri, ptr %on, ptr %x
  %z = select i1 %sjf, ptr %su, ptr %y
  %puanlar = load ptr, ptr %z""".replace("{SJF}", no["SJF"]).replace("{PRI}", no["PRI"]).replace("{EDF}", no["EDF"]))
        # Yazmaç numaraları derleyiciyle değişir, son argüman sıradır.
        govde, kez = re.subn(r"call i32 @puan\((?:ptr %[\w.]+, )+i32 (%[\w.]+)\)",
                             r"call i32 @kdl.al.i32(ptr %puanlar, i32 \1)", govde)
        if kez != 1:
            raise ValueError((ad, kez))
        ll = ll[:a] + govde + ll[b:]
    else:
        raise ValueError(ad)
    return ll, rt


def ikinci_c(d, ad):
    kaynak = oku(KOK / (ad + ".c"))
    if ad == "sikistir":
        kaynak = degistir(kaynak, "if (fread(d, 1, n, f) != n)", """for (size_t i = 0; i < n; i++) {
        int b = fgetc(f);
        if (b == EOF) return 1;
        d[i] = b;
    }
    if (fgetc(f) != EOF || ferror(f))""")
        kaynak = degistir(kaynak, "if (fwrite(y, 1, m, f) != m || fclose(f))", """for (size_t i = 0; i < m; i++)
        if (fputc(y[i], f) == EOF) return 1;
    if (fclose(f))""")
    else:
        kaynak = degistir(kaynak, '#include "ortak.h"', '#include "satir112.h"')
    if ad == "zamanlayici":
        kaynak = degistir(kaynak, "!= 4)", """!= 4 ||
            a->sure < 1 || a->sure > 100000 || a->gel < 0 || a->gel > 100000 ||
            a->onem < 0 || a->onem > 100000 || a->sinir < 0 || a->sinir > 100000 ||
            (n > 1 && a->gel < d[n-2].gel))""")
    c = d / "es.c"
    c.write_text(kaynak, encoding="utf-8")
    x = d / ("es" + EK)
    kos(["clang", "-O2", "-fwrapv", "-fsanitize=bounds,object-size", "-fsanitize-trap=all",
         "-I", KOK, "-I", EKLER, c, "-o", x])
    return x


def ir(d, kaynak):
    yol = d / "ana.kem"
    yol.write_text(kaynak, encoding="utf-8")
    kos([DER, "--check", yol])
    return kos([DER, "--llvm", yol]).decode("utf-8")


def bagla(d, ad, ll, rt, *ek):
    yol = d / (ad + ".ll")
    yol.write_text(ll, encoding="utf-8")
    x = d / (ad + EK)
    kos(["clang", "-O2", yol, rt, *ek, "-lm", "-lpthread", "-o", x])
    return x


def hazirla(d, ad, rt):
    c = c_derle(d, ad)
    ll = ir(d, oku(KOK / (ad + ".kem")))
    return {"C": c, "K": bagla(d, "temel", ll, rt), "C2": ikinci_c(d, ad),
            "D": bagla(d, "deney", *deney(d, ad, ll, rt))}
