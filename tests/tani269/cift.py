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
    yerler = [bek]
    if kod == "T017":
        yerler.append("T012:" + konum(ornek.replace("^", "").replace("Kare { kenra", "^Kare { kenra"), "^"))
    if (re.findall(r"^hata\[(\w+)\]", hata, re.M) != [kod] or f"--> <stdin>:{yer}\n" not in hata
            or dokum.splitlines() != [x.replace(":", "\t") for x in yerler]
            or ret.splitlines() != [x.replace(":", " ") for x in yerler] or ir or yan):
        raise ValueError(f"Konum {bek} {hata} {dokum!r} {ret!r}")
    if kod == "T017" and f"Not: T012 {yeni} eksik ({yerler[1][5:]})." not in hata:
        raise ValueError(f"Artçı tanı kayıp {hata}")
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


AD = {
    "işlev": ("işlev topla() {} işlev f(){ ^tolpa(); }", "tolpa", "topla", "T002"),
    "yerleşik": ("işlev f(){ ^yazdir_tma(2); }", "yazdir_tma", "yazdir_tam", "T002"),
    "alan": ("yapı Kare { genişlik: tam32; } işlev f(k: Kare){ k^.genişlk; }", "genişlk", "genişlik", "T009"),
    "kurulum": ("yapı Kare { kenar: tam32; } işlev f(){ değişken k = Kare { ^kenra: 1 }; }",
                "kenra", "kenar", "T017"),
    "modül": ("modül hesap { genel işlev al() {} } işlev f(){ hespa^::al(); }", "hespa", "hesap", "T016"),
    "tip": ("yapı Kare { n: tam32; } işlev f(s: ^Kere) {}", "Kere", "Kare", "T011"),
    "çeşit": ("çeşit Renk { Mor } işlev f(s: ^Renkx) {}", "Renkx", "Renk", "T011"),
}


def ad(cg, tur):
    s, eski, yeni, kod = AD[tur]
    t = cift(cg, s, eski, yeni, kod)
    if f"`{yeni}`" not in t:
        raise ValueError(f"Öneri eksik {tur} {t}")


def belirsiz(cg):
    for s, kod in [
        ("işlev topla(){} işlev toplu(){} işlev f(){ tople(); }", "T002"),
        ("yapı A { kenar: tam32; kenet: tam32; } işlev f(a:A){ a.kenat; }", "T009"),
        ("yapı Kare {} yapı Kara {} işlev f(x: Kari) {}", "T011"),
        ("modül kitap {} modül katap {} işlev f(){ ketap::al(); }", "T016"),
        ("işlev al(){} işlev f(){ ai(); }", "T002"),
    ]:
        _, hata = kos(cg, "--check", s, 1)
        if not hata.startswith(f"hata[{kod}]") or "`" in hata:
            raise ValueError(f"Belirsiz öneri {hata}")


def sel(cg):
    s = "kullan kayip; işlev f() { kayip::say(); kayip::oku(); yok(); }"
    _, hata = kos(cg, "--check", s, 1)
    dokum, yan = kos(cg, "--checkdump", s, 0)
    yerler = [konum(s.replace(im, "^"+im), "^") for im in ("kullan", "::say", "::oku", "yok")]
    bek = [f"{k}:{y}".replace(":", "\t") for k, y in zip(("T040", "T016", "T016", "T002"), yerler)]
    if (yan or dokum.splitlines() != bek or re.findall(r"^hata\[(\w+)\]", hata, re.M) != ["T040", "T002"]
            or f"T016 kayip::say <stdin>:{yerler[1]}" not in hata
            or f"T016 kayip::oku <stdin>:{yerler[2]}" not in hata or f"--> <stdin>:{yerler[3]}" not in hata):
        raise ValueError(f"Modül seli {hata} {dokum}")
    s = AD["kurulum"][0].replace("^", "").replace("kenar:", "boyut: tam32; kenar:")
    _, hata = kos(cg, "--check", s, 1)
    if re.findall(r"^hata\[(\w+)\]", hata, re.M) != ["T017", "T012"]:
        raise ValueError(f"Bağımsız eksik alan kayıp {hata}")
    _, hata = kos(cg, "--check", s.replace("kenra:", "kenar: 2, kenra:"), 1)
    if "`kenar`" in hata:
        raise ValueError(f"Var olan alan önerildi {hata}")
