"""[D-1118] Çekirdek kanalını konakta koşturulur kılar.
kaynak ÇIKTI.kem : `runtime/kem_heap.kem`in kanal bölümü + kanal.kem (malloc, free ve UART yer tutucularıyla)
ir DOSYA.ll      : malloc/free yer tutucularının tanımını (konağın libc'si bağlanır) ve kanal işlevlerinin `declare`ını siler"""
import re
import sys

if sys.argv[1] == "kaynak":
    s = open("runtime/kem_heap.kem", encoding="utf-8").read()
    bas = s.index("çıplak işlev kem_kanal_ileri(")
    son = s.index("\n}\n", s.index("çıplak işlev kdl_kanal_serbest(")) + 3
    yer = ("çıplak işlev kem_uart_bayt(b: tam32) { }\n"
           "çıplak işlev malloc(n: tam64) -> *tam8 { ver n olarak *tam8; }\nçıplak işlev free(p: *tam8) { }\n")
    ana = open("test/bellek_bitti/kanal.kem", encoding="utf-8").read()
    open(sys.argv[2], "w", encoding="utf-8").write(yer + s[bas:son] + ana)
else:
    s = open(sys.argv[2], encoding="utf-8").read()
    for ad, bildirim in (("malloc", "declare ptr @malloc(i64)"), ("free", "declare void @free(ptr)")):
        s, n = re.subn(rf"(?ms)^define [^\n]*@{ad}\([^\n]*\{{\n.*?^\}}\n", "" if bildirim in s else bildirim + "\n", s)
        if n != 1:
            sys.exit(f"{ad}: {n} tanım")
    if "kdl_kanal_olustur" not in (tanimli := set(re.findall(r"(?m)^define [^\n@]*@(\w+)\(", s))):
        sys.exit("çekirdek kanalı IR'de yok")
    s = re.sub(r"(?m)^declare [^\n@]*@(\w+)\([^\n]*\n", lambda e: "" if e[1] in tanimli else e[0], s)
    open(sys.argv[2], "w", encoding="utf-8").write(s)
