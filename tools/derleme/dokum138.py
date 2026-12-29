"""Denetim sonunda arşivin erişebildiği benzersiz taşıyıcıları ölç (Linux, 64 bit)."""
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from olcum138 import bellek, girdiler


def turler(kaynak, ir):
    # Alan sırasını kaynaktan, gerçek türleri ve hizalamayı IR'dan doğrula.
    s = re.sub("//.*", "", kaynak)
    adlar = ["Dzn", "Bel", "Ith", "HamAgac", "Arsiv", "SonArama", "IthalIstegi", "TahDurum", "Ayr"]
    for ad in adlar:
        yield f"static void gez_{ad}(void *p, int g);"
    for ad in adlar:
        m = re.search(r"yapı " + ad + r"\s*\{([^}]+)\}", s)
        alan = [x.strip().split(":") for x in m[1].split(";") if x.strip()]
        satir = re.search(r"%" + ad + r" = type \{ (.*?) \}", ir)[1].split(", ")
        c = []
        gez = []
        for i, ((isim, tip), bekle) in enumerate(zip(alan, satir, strict=True)):
            tip = tip.strip()
            yer = f"a->u{i}"
            grup = {"agac": "0", "imza": "1"}.get(isim, "g") if ad == "Arsiv" else "g"
            if tip in ("tam32", "mantıksal"):
                t, ct = "i32", "int"
            elif tip == "metin":
                t, ct = "ptr", "char *"
                gez.append(f"metin({yer});")
            elif tip.startswith("Dizi<"):
                t, ct = "ptr", "Dizi *"
                eleman = tip[5:-1]
                fn = "NULL" if eleman in ("tam8", "tam32") else (
                    "dizi_sayi" if eleman == "Dizi<tam32>" else
                    "dizi_metin" if eleman == "Dizi<metin>" else "gez_" + eleman)
                gez.append(f"dizi({yer}, {grup}, {fn});")
            else:
                t, ct = "%" + tip, tip
                gez.append(f"gez_{tip}(&{yer}, {grup});")
            if t != bekle:
                raise ValueError((ad, isim, t, bekle))
            c.append(f"{ct} u{i};")
            if ad == "Ayr" and isim in ("alt_modul", "arsiv"):
                yield f"#define {isim} u{i}"
        yield f"typedef struct {{ {' '.join(c)} }} {ad};"
        yield f"static void gez_{ad}(void *p, int g) {{ {ad} *a = p; {' '.join(gez)} }}"


def kur(d, kaynak, ll):
    ir = ll.read_text(encoding="utf-8")
    c = d / "gez.h"
    c.write_text("\n".join(turler(kaynak.read_text(encoding="utf-8"), ir)) + "\n",
                 encoding="utf-8", newline="")
    ir, n = re.subn(r"(^define (?:internal )?i32 @kontrol_program\(ptr %rho, ptr %a0, .*?^})",
                    lambda m: m[0].replace("  ret i32 ", "  call void @dokum138(ptr %a0)\n  ret i32 "),
                    ir, flags=re.M | re.S)
    if n != 1 or ir.count("call void @dokum138") < 1:
        raise ValueError("denetim dönüşü yok")
    yol = d / "dokum.ll"
    yol.write_text(ir + "\ndeclare void @dokum138(ptr)\n", encoding="utf-8", newline="")
    bellek()
    x = d / "dokum"
    subprocess.run(["clang", "-O0", "-I", d, yol, Path(__file__).with_suffix(".c"),
                    "build/kdl_runtime.o", "-lm", "-lpthread", "-o", x], check=True)
    return x


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        x = kur(d, Path(sys.argv[1]), Path(sys.argv[2]))
        print("girdi", "kip", "ağaç", "imza", "dizin", "metin", "boş_kapasite", "yinelenen_metin", sep="\t")
        for ad, p, ek in girdiler(d):
            for kip in ("--check", "--llvm"):
                arg = [kip, *ek, p]
                bellek()
                a = subprocess.run([sys.argv[3], *arg], check=True, capture_output=True)
                bellek()
                b = subprocess.run([x, *arg], check=True, capture_output=True)
                if not a.stdout or a.stderr or a.stdout != b.stdout:
                    raise ValueError((ad, kip))
                v = [list(map(int, l.split())) for l in b.stderr.splitlines()]
                if not v or any(len(t) != 6 for t in v):
                    raise ValueError(v)
                print(ad, kip, *max(v, key=lambda t: sum(t[:4])), sep="\t", flush=True)
