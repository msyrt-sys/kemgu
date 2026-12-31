"""[D-1118, D-1142] Çekirdek çalışma zamanının bir bölümünü tek başına bağlanır kılar (konakta ya da `test/bare_metal` örneğinde).
kaynak BÖLÜM ÇIKTI.kem [ANA.kem] : bölüm (kanal | metin) + bağımlılıklarının yer tutucuları + varsa ana program
ir DOSYA.ll                      : yer tutucuların tanımını `declare` yapar, tanımlı işlevlerin `declare`ını siler"""
import re
import sys

YER = {   # ad: (KEMGU yer tutucusu, IR bildirimi)
    "kem_uart_bayt": ("(b: tam32) { }", "void @kem_uart_bayt(i32)"),
    "malloc": ("(n: tam64) -> *tam8 { ver n olarak *tam8; }", "ptr @malloc(i64)"),
    "free": ("(p: *tam8) { }", "void @free(ptr)"),
    "memcpy": ("(h: *tam8, k: *tam8, n: tam64) -> *tam8 { ver h; }", "ptr @memcpy(ptr, ptr, i64)"),
    "kdl_bolge_ayir": ("(b: *tam8, n: tam64) -> *tam8 { ver b; }", "ptr @kdl_bolge_ayir(ptr, i64)"),
    "kdl_global_bolge_al": ("() -> *tam8 { ver 0 olarak *tam8; }", "ptr @kdl_global_bolge_al()"),
}
HEAP, GENIS = "runtime/kem_heap.kem", "runtime/kem_dizi_genis.kem"
BOLUM = {   # ad: (yer tutucular, [(dosya, ilk işlev, son işlev)])
    "kanal": (("kem_uart_bayt", "malloc", "free"), [(HEAP, "kem_kanal_ileri", "kdl_kanal_serbest")]),
    "metin": (("kem_uart_bayt", "memcpy", "kdl_bolge_ayir", "kdl_global_bolge_al"),
              [(HEAP, "kem_panik", "kem_panik"), (HEAP, "kem_nul_ara", "kem_nul_ara"), (GENIS, "kem_strlen", "kdl_metin_birlestir_r")]),
}


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        return f.read()


def kaynak(bolum):
    yer, parcalar = BOLUM[bolum]
    yield from (f"çıplak işlev {ad}{YER[ad][0]}\n" for ad in yer)
    for yol, ilk, son in parcalar:
        s = oku(yol)
        yield s[s.index(f"çıplak işlev {ilk}("):s.index("\n}\n", s.index(f"çıplak işlev {son}(")) + 3]


def ir(s):
    for ad, (_, bildirim) in YER.items():
        s = re.sub(rf"(?ms)^define [^\n]*@{ad}\([^\n]*\{{\n.*?^\}}\n",
                   "" if re.search(rf"(?m)^declare [^\n]*@{ad}\(", s) else f"declare {bildirim}\n", s)
    tanimli = set(re.findall(r"(?m)^define [^\n@]*@(\w+)\(", s))
    if not tanimli & {"kdl_kanal_olustur", "kdl_metin_birlestir"}:
        sys.exit("çekirdek bölümü IR'de yok")
    return re.sub(r"(?m)^declare [^\n@]*@(\w+)\([^\n]*\n", lambda e: "" if e[1] in tanimli else e[0], s)


if sys.argv[1] == "kaynak":
    hedef, metin = sys.argv[3], "".join(kaynak(sys.argv[2])) + "".join(map(oku, sys.argv[4:]))
else:
    hedef, metin = sys.argv[2], ir(oku(sys.argv[2]))
with open(hedef, "w", encoding="utf-8", newline="") as f:
    f.write(metin)
