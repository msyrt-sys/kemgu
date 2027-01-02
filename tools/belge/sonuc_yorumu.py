"""Kütüphane belgelerindeki `// sonuç` yorumlarını koşulan örnekle karşılaştır."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

# Derleyici kusuru yüzünden bugün yanlış sonuç veren satırlar. Kusur kapanınca kapı "bayat istisna" diye
# kırmızı olur ve satır buradan silinir.
ISTISNA = {("sonuc", 'k_hata_secimlik(k_hata("x"))'): "G754"}
SATIR = re.compile(r"^(\s*)(\S.*?);\s*//\s*(.*?)\s*$")
BILDIRIM = re.compile(r"(değişken (\w+)(?:: [^=]+)?) = .+")
PARCA = re.compile(r'\s*([+-]?\d+|"[^"]*"|KSonuc|[a-zçğıöşü_]+|[][(){},:=])')
# Dosya örneklerinin beklediği hazır dosyalar.
DOSYALAR = {"not.txt": "ilk", "gecici.txt": "x", "eski.txt": "x", "kaynak.txt": "elma"}
TIP = {"sayı": "tam32", "metin": "metin", "mantık": "mantıksal"}
say = {"satır": 0, "istisna": 0}


class Okur:
    """`değer([1, 2])` gibi bir yazımı ağaca çevirir. Arkasında yalnız parantezli not kalabilir."""

    def __init__(self, s):
        self.s, self.i = s, 0

    def al(self, *beklenen):
        m = PARCA.match(self.s, self.i)
        if not m or (beklenen and m[1] not in beklenen):
            raise ValueError(f"sonuç yorumu okunamadı: {self.s}")
        self.i = m.end()
        return m[1]

    def bak(self, s):
        m = PARCA.match(self.s, self.i)
        return bool(m) and m[1] == s

    def deger(self):
        p = self.al()
        if re.fullmatch(r"[+-]?\d+", p):
            return "sayı", int(p)
        if p[0] == '"':
            return "metin", p[1:-1]
        if p in ("doğru", "yanlış"):
            return "mantık", p
        if p == "hiç":
            return "seçimlik", None
        if p in ("değer", "tamam", "hata", "k_tamam", "k_hata"):
            self.al("(")
            ic = self.deger()
            self.al(")")
            if p == "değer":
                return "seçimlik", ic
            if p[0] == "k" and p[1] == "_":
                hic = ("seçimlik", None)
                return ("ksonuc", ("seçimlik", ic), hic) if p == "k_tamam" else ("ksonuc", hic, ("seçimlik", ic))
            return "sonuç", p, ic
        if p == "KSonuc":
            alanlar = []
            for ayrac, ad in (("{", "deger_d"), (",", "hata_d")):
                self.al(ayrac)
                self.al(ad)
                self.al(":")
                alanlar.append(self.deger())
            self.al("}")
            return "ksonuc", *alanlar
        if p == "[":
            ogeler = []
            while not self.bak("]"):
                if ogeler:
                    self.al(",")
                ogeler.append(self.deger())
            self.al("]")
            return "dizi", ogeler
        raise ValueError(f"sonuç yorumu okunamadı: {self.s}")


def oku(yorum, ad=None):
    """Yorumdaki değeri verir. `değişken d = …;` satırında `d = 7` de yazılabilir."""
    o = Okur(yorum.removeprefix("-> "))
    if ad and o.bak(ad):
        o.al(ad)
        o.al("=")
    v = o.deger()
    kalan = o.s[o.i:]
    if kalan and not re.fullmatch(r"\s+\(.*\)", kalan):
        raise ValueError(f"sonuç yorumu okunamadı: {yorum}")
    return v


def bas(ifade, v, d=0):
    """Beklenen değerin biçimine göre ifadeyi yazdıran KEMGU metni."""
    tur, q = v[0], f"q{d}"
    if tur == "sayı":
        return f"yazdir_tam64(({ifade}) olarak tam64);"
    if tur == "metin":
        return f"yazdir_metin({ifade});"
    if tur == "mantık":
        return f'eğer {ifade} {{ yazdir_metin("doğru"); }} değilse {{ yazdir_metin("yanlış"); }}'
    if tur == "seçimlik":
        ic = bas(q, v[1], d + 1) if v[1] else ""
        return f'eşleş {ifade} {{ değer({q}) => {{ yazdir_metin("değer"); {ic} }} hiç => {{ yazdir_metin("hiç"); }} }}'
    if tur == "sonuç":
        kol = {k: bas(q, v[2], d + 1) if k == v[1] else "" for k in ("tamam", "hata")}
        return f"eşleş {ifade} {{ " + " ".join(
            f'{k}({q}) => {{ yazdir_metin("{k}"); {ic} }}' for k, ic in kol.items()) + " }"
    if tur == "ksonuc":
        # Yorum boş tarafın tipini söylemez. Belgedeki KSonuc örnekleri tam32 değer, metin hata taşır.
        tipler = ", ".join(TIP[alan[1][0]] if alan[1] else bos for alan, bos in zip(v[1:], ("tam32", "metin")))
        return (f"eğer doğru {{ değişken k{d}: KSonuc<{tipler}> = {ifade}; "
                f"{bas(f'k{d}.deger_d', v[1], d)} {bas(f'k{d}.hata_d', v[2], d)} }}")
    ic = bas(q, v[1][0], d + 1) if v[1] else ""
    return f'için {q}: {ifade} {{ yazdir_metin("öğe"); {ic} }} yazdir_metin("son");'


def beklenen(v):
    tur = v[0]
    if tur in ("sayı", "metin", "mantık"):
        return [str(v[1])]
    if tur == "seçimlik":
        return ["değer", *beklenen(v[1])] if v[1] else ["hiç"]
    if tur == "sonuç":
        return [v[1], *beklenen(v[2])]
    if tur == "ksonuc":
        return beklenen(v[1]) + beklenen(v[2])
    return [s for x in v[1] for s in ("öğe", *beklenen(x))] + ["son"]


def cevir(kod, modul, istisna=False):
    """Yorumlu satırları yazdırmaya çevir. `istisna` açıkken yalnız kayıtlı istisna satırları kalır."""
    satirlar, bekle = [], []
    for satir in kod.splitlines():
        m = SATIR.match(satir)
        if not m:
            satirlar.append(satir)
            continue
        girinti, deyim, yorum = m.groups()
        b = BILDIRIM.fullmatch(deyim)
        v = oku(yorum, b and b[2])
        if ((modul, deyim) in ISTISNA) != istisna:
            satirlar.append(f"{deyim};" if b else "")
            continue
        no = f"#{len(bekle)}"
        satirlar.append(f'{girinti}{deyim + "; " if b else ""}yazdir_metin("{no}"); {bas(b[2] if b else deyim, v)}')
        bekle.append((deyim, yorum, [no, *beklenen(v)]))
    return "\n".join(satirlar), bekle


def kos(kaynak):
    """Programın çıkış kodu ve çıktısı. Derlenemeyen program da bir sonuçtur."""
    with TemporaryDirectory(dir="build", prefix="yorum-") as td:
        d = Path(td).resolve()
        for ad, metin in DOSYALAR.items():
            (d / ad).write_text(metin, encoding="utf-8")
        (d / "a.kem").write_text(kaynak, encoding="utf-8")
        with (d / "a.ll").open("wb") as f:
            r = subprocess.run([Path("build/kemgu"), "--llvm", d / "a.kem"], stdout=f, stderr=subprocess.PIPE, timeout=60)
        if r.returncode:
            return r.returncode, r.stderr.decode(errors="replace")
        r = subprocess.run(["clang", "-w", "-x", "ir", d / "a.ll", "-x", "none", "build/kdl_runtime.o", "-lm", "-lpthread",
                            "-o", d / "a.exe"], capture_output=True, timeout=120)
        if r.returncode:
            return r.returncode, r.stderr.decode(errors="replace")
        r = subprocess.run([d / "a.exe"], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        return r.returncode, r.stdout.decode(errors="replace").replace("\r\n", "\n")


def program(kutuphane, kod, tur):
    if tur == "kemgu-govde":
        kod = "işlev ornek() {\n" + kod + "\n}"
    return f"{kutuphane}\n{kod}\nişlev main() -> tam32 {{ ornek(); ver 0; }}\n"


def denetle(modul, kutuphane, kod, tur):
    """Uyuşmazlığı anlatan metni, her şey tutuyorsa None verir."""
    try:
        yeni, bekle = cevir(kod, modul)
        muaf, muaf_bekle = cevir(kod, modul, istisna=True)
    except ValueError as h:
        return str(h)
    if bekle:
        kod_, cikti = kos(program(kutuphane, yeni, tur))
        gelen = cikti.splitlines()
        for deyim, yorum, satirlar in bekle:
            if gelen[:len(satirlar)] != satirlar:
                return f"{deyim} için belgede {yorum!r}, gelen {gelen[1:6]}, rc={kod_}"
            gelen = gelen[len(satirlar):]
        if kod_ or gelen:
            return f"örnek sonu beklenmiyor, rc={kod_} {gelen[:3]}"
        say["satır"] += len(bekle)
    if muaf_bekle:
        kod_, cikti = kos(program(kutuphane, muaf, tur))
        if kod_ == 0 and cikti.splitlines() == [s for _, _, x in muaf_bekle for s in x]:
            return f"bayat istisna, kusur kapanmış: {muaf_bekle[0][0]} satırını ISTISNA tablosundan sil"
        say["istisna"] += len(muaf_bekle)
