"""C derleyicisine doğrudan bağımlılıkları iki ayrı yoldan sayar."""
import argparse
from collections import defaultdict
import os
from pathlib import Path
import re
import subprocess

MAKE = [Path("Makefile"), *sorted(Path("tests").rglob("*.mk"))]
IKILI = re.compile(r"\bbuild/kemgu(?:_o2)?(?:\.exe)?(?![\w.-])")
KAYNAK = re.compile(r"\bsrc/[\w%*.-]+\.c\b|\$\((?:SRCS|OBJS)\)")
BETIK = re.compile(r"\b(?:test|tests|tools|otomasyon)/[\w./-]+\.(?:py|sh|c)\b")
GECIS = {
    "üretim aracı": "Doğrulanmış tohumdan üretilen sürücüye geçir",
    "fark kâhini": "C çıktısını sabitle, adayı altın tabloyla karşılaştır",
    "birim testi": "Sözleşmeyi kara kutu örneğine taşı, C testini arşivle",
    "yalnız ad": "Yol veya örnek adını geçişte güncelle",
}


def oku(p):
    return p.read_text(encoding="utf-8", errors="replace")


def tur(ad, metin):
    if ad.startswith("test/test_") and ad.endswith(".c"):
        return "birim testi"
    if re.search(r"(^|/)test_\w+\.c\b|\bbuild/test_\w+\b", metin) or ad.startswith("build/test_"):
        return "birim testi"
    if ad.startswith("build/") or ad == "all":
        return "üretim aracı"
    if re.search(r"diff|k[aâ]hin|parite|oracle|kar[sş][iı]la[sş]t[iı]r|codegen|\bSELF\b", ad+" "+metin):
        return "fark kâhini"
    return "üretim aracı"


def betikler():
    yollar = subprocess.check_output(["git", "ls-files", "-z", "*.sh", "*.py", "*.ps1",
                                      "*.bat", "*.cmd", "test/test_*.c"]).decode("utf-8").split("\0")
    sonuc = {}
    for ad in filter(None, yollar):
        if ad == "tools/tohum/envanter.py":
            continue
        metin = oku(Path(ad))
        yer = []
        etkin = False
        for i, sat in enumerate(metin.splitlines(), 1):
            if (IKILI.search(sat) or "kemgu codegen" in sat or re.search(r"""\bbuild["']\s*/\s*\(?["']kemgu\b|\bsrc/[\w*.-]+\.c\b|["']kemgu["'],\s*["']codegen["']""", sat)):
                yer.append(str(i))
                etkin |= not sat.lstrip().startswith("#")
        if yer:
            sonuc[ad] = (ad+":"+",".join(yer), tur(ad, metin) if etkin else "yalnız ad")
    return sonuc


def ac(metin, degisken):
    for _ in range(8):
        yeni = re.sub(r"\$\(([\w.-]+)\)", lambda m: degisken.get(m[1], m[0]), metin)
        if yeni == metin:
            break
        metin = yeni
    return metin


def metin_tarama():
    # Fiziksel satır numarasını devam satırları birleştirilmeden önce al.
    degisken = {"BUILD": "build", "SRCDIR": "src", "EXE": "", "TESTDIR": "test"}
    kayit = defaultdict(list)
    for p in MAKE:
        hedef = ""
        metin = oku(p)
        for m in re.finditer(r"^(?:.*\\\n)*.*$", metin, re.M):
            sat = m[0].replace("\\\n", " ")
            if not sat.strip() or sat.lstrip().startswith("#"):
                continue
            if not sat.startswith("\t"):
                atama = re.match(r"^([\w.-]+)\s*[:?+]?=\s*(.*)", sat)
                if atama:
                    if atama[1] not in {"EXE", "BUILD", "SRCDIR", "TESTDIR", "SRCS", "OBJS"}:
                        degisken[atama[1]] = atama[2].partition("#")[0].strip()
                    continue
                hedef, ayir, sat = sat.partition(":")
                if not ayir or hedef.startswith(".") or any(x in hedef for x in ("$(foreach", "$(patsubst", "$(addprefix", "$(call")):
                    hedef = ""
            if hedef:
                no = metin.count("\n", 0, m.start())+1
                kayit[hedef].append((f"{p}:{no}", sat))
    for ad, satirlar in kayit.items():
        acik = ac(ad, degisken)
        if "$(" in acik:
            continue
        for hedef in acik.split():
            yield hedef, [(yer, ac(s, degisken)) for yer, s in satirlar]


def make_tarama():
    yol = "tests/drivers/Makefile.drivers"
    cikti = subprocess.check_output(["make", "-pn", "-f", "Makefile", "-f", yol, "--eval=__liste: ;", "__liste"],
        env={**os.environ, "LC_ALL": "C", "MAKEFLAGS": "", "MFLAGS": ""}).decode("utf-8", "replace")
    once, _, dosyalar = cikti.partition("# Files\n")
    degisken = dict(re.findall(r"^([\w.-]+)\s*:?=\s*([^\n]*)$", once, re.M))
    for blok in dosyalar.split("\n\n"):
        m = re.search(r"^([^#\s:]+):([^\n]*)", blok, re.M)
        if not m or m[1].startswith(".") or "#  recipe to execute" not in blok:
            continue
        yer = re.search(r"recipe to execute \(from '([^']+)', line (\d+)", blok)
        if yer:
            tarif = m[2]+" "+" ".join(s for s in blok.splitlines() if s.startswith("\t"))
            yield m[1], [(f"{yer[1]}:{yer[2]}", ac(tarif, degisken))]


def sec(kaynak, betik):
    sonuc = {}
    kaynak = list(kaynak)
    # Yalnız çalışma zamanı veya sürücü sınayan C birimlerini dışarıda bırak.
    birimler = {ad for ad, satirlar in kaynak if ad.startswith("build/test_")
                and any(KAYNAK.search(s) or set(BETIK.findall(s)) & betik.keys()
                        for _, s in satirlar)}
    for ad, satirlar in kaynak:
        if not re.fullmatch(r"[a-zA-Z_][\w./%-]+", ad):
            continue
        yerler = []
        for yer, s in satirlar:
            if (IKILI.search(s) or KAYNAK.search(s) or set(BETIK.findall(s)) & betik.keys()
                    or set(re.findall(r"\bbuild/test_\w+", s)) & birimler):
                yerler.append(yer)
        if yerler:
            sonuc[ad] = (",".join(dict.fromkeys(yerler)), tur(ad, " ".join(s for _,s in satirlar)))
    return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cikti", type=Path, required=True)
    dosya = p.parse_args().cikti
    betik = betikler()
    metin = sec(metin_tarama(), betik)
    make = sec(make_tarama(), betik)
    print("Metin", len(metin), "make -pn", len(make), "ortak", len(make.keys() & metin.keys()), "betik", len(betik))
    print("Yalnız metin", sorted(metin.keys()-make.keys()))
    print("Yalnız make", sorted(make.keys()-metin.keys()))
    satirlar = ["hedef\tkullanım yeri\ttür\tönerilen geçiş"]
    for ad, (yer, tip) in sorted((make | metin | betik).items()):
        satirlar.append("\t".join([ad, yer, tip, GECIS[tip]]))
    dosya.write_text("\n".join(satirlar)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
