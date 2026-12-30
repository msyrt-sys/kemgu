"""Sözlüğü derleyici kaynağına, ilk tanıya ve düzeltmenin ara koduna bağla."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path("tools/belge").resolve()))
from ornek_denetle import kaynaklari_yaz
from tani_dizini import tani_metinleri

# Her birinin ayrı tanığı ve açıklaması C220 bulgularında.
ONCE = {"P000": "P071", "L011": "L013", "T015": "P013", "T023": "P001"}
KOD = r"[A-Z]+[0-9]{2,3}[a-z]?"
BASLIK = re.compile(rf"^### ({KOD})\n", re.M)
KUTU = re.compile(r"\*\*Yanlış\*\*\n\n```text\n(.*?)^```\n\n"
                  r"\*\*Düzeltilmiş\*\*\n\n```text\n(.*?)^```$", re.M | re.S)


def oku(s, kaynak):
    # Tabloya eklenmemiş sabit kod da görünmeli. Yorum içindeki kod tanı değildir.
    kodlar = set(re.findall(rf'"({KOD})"', re.sub(r"//.*", "", kaynak))) | tani_metinleri().keys()
    d = {}
    parcalar = BASLIK.split(s)
    for k, bolum in zip(parcalar[1::2], parcalar[2::2]):
        kutu, = KUTU.finditer(bolum)
        neden = bolum[:kutu.start()].strip()
        if k in d or not neden or neden.startswith("**"):
            raise ValueError(f"{k} yinelenmiş veya neden yok")
        if re.findall(r"\*\*İlk tanı\*\* `(\w+)`", neden) != ([ONCE[k]] if k in ONCE else []):
            raise ValueError(f"{k} ilk tanı notu farklı")
        d[k] = kutu.groups()
    if kodlar != d.keys() or s.count("```text") != 2 * len(kodlar):
        raise ValueError(f"Sözlük kapsamı farklı {sorted(kodlar ^ d.keys())}")
    return d


def tek_tani(k, konum, satirlar):
    # C220-006 · Kaybolan ikinci farklı tanıya veya değişen konuma izin verme.
    if len(konum) != 3 or konum[0] != ONCE.get(k, k) or not all(n.isdigit() for n in konum[1:]):
        raise ValueError(f"{k} tek tanı bekleniyor {konum}")
    if satirlar != [konum] * (2 if k == "T040" else 1):
        raise ValueError(f"{k} konum farklı {konum} {satirlar}")


def nesne(k, ir, dizin):
    # Örnekteki satır içi komutlar yalnız derlenir. Aygıt kodunu çalıştırma.
    hedef = dizin / "deneme.o"
    p = subprocess.run(["clang", "-target", "aarch64-unknown-linux-gnu", "-x", "ir",
                        "-c", "-o", hedef, "-"], input=ir, encoding="utf-8",
                       timeout=20, capture_output=True)
    if p.returncode or not hedef.stat().st_size:
        raise ValueError(f"{k} nesne üretilemedi {p.stderr[:160]}")


def derle(k, yanlis, dogru):
    for ret, metin in [(True, yanlis), (False, dogru)]:
        with tempfile.TemporaryDirectory(dir="build") as td:
            # İçe aktarma testinde girişin adı da önemlidir.
            if "// dosya:" not in metin:
                metin = "// dosya: deneme.kem\n" + metin
            yol = kaynaklari_yaz(metin, Path(td))
            for kip in ["--check", "--llvm", "--checkdump"]:
                p = subprocess.run([shutil.which("build/codegen"), kip, "--mimari", "arm64", yol],
                                   timeout=10, capture_output=True, encoding="utf-8")
                if kip == "--checkdump":
                    if p.returncode or (not ret and p.stdout != "OK\n"):
                        raise ValueError(f"{k} döküm farklı {p.stdout[:120]}")
                    if ret:
                        tek_tani(k, p.stdout.split(), satirlar)
                elif ret:
                    kod = ONCE.get(k, k)
                    iz = f"hata[{kod}]:" if kip == "--check" else kod + " "
                    if p.returncode != 1 or not p.stderr.startswith(iz):
                        raise ValueError(f"{k} beklenen ret {iz} {kip} rc={p.returncode} {p.stderr[:120]}")
                    if kip == "--llvm":
                        satirlar = [s.split() for s in p.stderr.splitlines()]
                    elif p.stderr.count("hata[") != 1:
                        raise ValueError(f"{k} tek tanı bekleniyor")
                elif p.returncode or (kip == "--llvm" and not p.stdout.startswith("target triple")):
                    raise ValueError(f"{k} düzeltme geçersiz {kip} {p.stderr[:120]}")
                elif kip == "--llvm":
                    nesne(k, p.stdout, Path(td))


def sinirlar(d):
    # Her iki ret sınırında bir öğe eksiltmek kabul için yeterli olmalı.
    for k, oge in [("P073", "1+"), ("T052", ", A256")]:
        yanlis, _ = d[k]
        derle(k, yanlis, yanlis.replace(oge, "", 1))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from kitap import kirmizi
    s = Path("belgeler/Hata_Sozlugu.md").read_text(encoding="utf-8")
    kaynak = Path("selfhost/codegen.kem").read_text(encoding="utf-8")
    d = oku(s, kaynak)
    for k, cift in d.items():
        derle(k, *cift)
    sinirlar(d)
    print(f"{len(d)} çift · {len(d)-len(ONCE)} doğrudan · {len(ONCE)} ayrı ilk tanı · üç kip · tek tanı · ARM64 nesneleri")
    kirmizi(lambda: oku(s, kaynak + '\nsekil_hata(p, idx, "YENI999");'), "Sözlük kapsamı")
    kirmizi(lambda: oku(s.replace("### T001", "### T002"), kaynak), "yinelenmiş")
    kirmizi(lambda: oku(s.replace("`P071`", "`P070`"), kaynak), "ilk tanı notu")
    a, b = d["T001"]
    kirmizi(lambda: derle("T001", d["T002"][0], b), "beklenen ret")
    kirmizi(lambda: derle("T001", a, a), "düzeltme geçersiz")
    kirmizi(lambda: derle("E003", "işlev f(x: tekkez<tam32>){ x olarak tam32; }\n",
                         d["E003"][1]), "tek tanı")
    kirmizi(lambda: tek_tani("T040", ["T040", "1", "1"],
                             [["T040", "1", "1"], ["T040", "2", "1"]]), "konum farklı")
    a, b = d["P263"]
    kirmizi(lambda: derle("P263", a, b.replace("~{x0}", "x0")), "nesne üretilemedi")
    fazla = d["P073"][0].replace("1+", "1+1+", 1)
    kirmizi(lambda: sinirlar({**d, "P073": (fazla, d["P073"][1])}), "düzeltme geçersiz")
