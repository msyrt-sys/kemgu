"""^ ilk hata, @ aynı dosyada beklenen tipin bildirimi. Sütunlar UTF-8 baytıdır."""
import re
import subprocess

TIP = {
    "parametre": ("işlev al(x: @Dizi<tam32>) {}\nişlev f(a: Dizi<metin>) { al(^a); }",
                  "Dizi<tam32>", "Dizi<metin>", "T001", "Dizi<tam32>", "Dizi<metin>"),
    "dönüş": ("işlev f(a: Dizi<metin>) -> @Dizi<tam32> {\n ^ver a; }",
              "Dizi<tam32>", "Dizi<metin>", "T020", "Dizi<tam32>", "Dizi<metin>"),
    "atama": ('işlev f(){ değişken x: @tam32 = 1;\n ^x = "a"; }',
              '"a"', "2", "T001", "tam32", "metin"),
    "alan": ('yapı K { sayı: @tam32; }\nişlev f(){ değişken k = K { ^sayı: "x" }; }',
             '"x"', "2", "T001", "tam32", "metin"),
    "yük": ('işlev f() -> seçimlik<@tam32> { ^ver değer("x"); }',
            '"x"', "2", "T020", "tam32", "metin"),
    "sarmal": ("işlev f(a: seçimlik<tam32>){\n ^değişken x: @seçimlik<tam64> = a; }",
               "tam64", "tam32", "T001", "seçimlik<tam64>", "seçimlik<tam32>"),
}


def kos(cg, kip, s, rc):
    r = subprocess.run([cg, kip, "-"], input=s+"\n", capture_output=True, timeout=6, encoding="utf-8")
    if r.returncode != rc:
        raise ValueError(f"{s} {kip} rc={r.returncode} {r.stderr[:300]}")
    return r.stdout, r.stderr


def konum(s, im):
    if s.count(im) != 1:
        raise ValueError(s)
    on = s.split(im)[0].replace("^", "").replace("@", "")
    return f"{on.count(chr(10))+1}:{len(on.split(chr(10))[-1].encode())+1}"


def cift(cg, ornek, eski, yeni, kod):
    yer = konum(ornek, "^")
    s = ornek.replace("^", "").replace("@", "")
    _, hata = kos(cg, "--check", s, 1)
    dokum, yan = kos(cg, "--checkdump", s, 0)
    ir, ret = kos(cg, "--llvm", s, 1)
    bek = kod + ":" + yer
    if (re.findall(r"^hata\[(\w+)\]", hata, re.M) != [kod] or f"--> <stdin>:{yer}\n" not in hata
            or dokum != bek.replace(":", "\t")+"\n" or ret != bek.replace(":", " ")+"\n" or ir or yan):
        raise ValueError(f"Konum {bek} {hata} {dokum!r} {ret!r}")
    if s.count(eski) != 1:
        raise ValueError(f"Onarım belirsiz {s} {eski}")
    duz = s.replace(eski, yeni)
    ok, uyari = kos(cg, "--check", duz, 0)
    ir, yan = kos(cg, "--llvm", duz, 0)
    if not ok.startswith("OK:") or "define " not in ir or yan or uyari:
        raise ValueError(f"Onarım {duz} {uyari} {yan}")
    return "\n".join(line for line in hata.splitlines() if "|" not in line)


def tip(cg, ad):
    s, eski, yeni, kod, bek, bul = TIP[ad]
    t = cift(cg, s, eski, yeni, kod)
    if f"beklenen {bek}, bulunan {bul}" not in t or re.findall(r"^  Bildirim: (.*)$", t, re.M) != [konum(s, "@")]:
        raise ValueError(f"Tip veya bildirim eksik {ad} {t}")
