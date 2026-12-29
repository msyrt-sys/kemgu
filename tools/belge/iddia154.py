"""Markdown içindeki sınanabilir adları ve örnekleri konumlarıyla çıkar."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import re
import subprocess
import sys
from tempfile import mkdtemp

import dil_uret
from ornek154 import RET, bloklar, kontrol

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
from make_tarifleri import tarifleri_oku

DIZIN = Path("belgeler")
ENVANTER = Path("docs/drivers/codex154_envanter.tsv")
BAYRAK = re.compile(r"(?<![\w-])--[a-zA-Z][\w-]*")
KOMUT = re.compile(r"(?:^|[`$]|&&|\|)\s*((?:[A-Z_0-9]+=\S+ +)*(?:make|mingw32-make|python3?|bash|sh|git|clang|"
                   r"(?:\./)?(?:build/)?(?:kemgu|codegen)(?:\.exe)?|qemu-system-[\w-]+)\b[^`#|;&]*)")
YOL = re.compile(r"(?<![\w/])(?:\.{1,2}/)*(?:[\w.-]+/)+[\w.-]+\."
                 r"(?:kem|py|sh|md|c|h|mk|tsv|lean|ld|S|json|toml|yml|png|txt|dat|asm|gz|ll|o|elf|img|exe)\b")
TANI = re.compile(r"(?<![\w-])[A-Z]+\d{3}[a-z]?\b")
SAYI = re.compile(r"\b(?:0[xX][a-fA-F0-9]+|\d+(?:[.,]\d+)*)\b")
HEDEF = re.compile(r"(?<![\w:])(?:calistir_\w+|dalga\d+-[\w-]+)\b")
DERLEYICI = re.compile(r"\b(?:kemgu|codegen)(?:\.exe)?\s+-")
KOKLER = set("belgeler boot docs drivers editor linker otomasyon proofs runtime selfhost src stdlib test tests tohum tools".split())


def oku(yol):
    with yol.open(encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def envanter():
    with ENVANTER.open(encoding="utf-8", newline="") as f:
        return {Path(r["yol"]): r for r in csv.DictReader(f, delimiter="\t")}


def belgeler():
    return [Path("README.md"), *sorted(DIZIN.rglob("*.md"))]


class Kaynak:
    def __init__(self):
        self.anahtar = dict(dil_uret.anahtarlar())
        self.sozcuk = re.compile(r"\b(?:" + "|".join(self.anahtar) + r")\b")
        self.tani = {satir[0] for satir in dil_uret.tanilar()}
        self.on_ek = {re.match("[A-Z]+", t)[0] for t in self.tani}
        yardim = subprocess.check_output(["build/kemgu", "--help"], stderr=subprocess.STDOUT,
                                         encoding="utf-8", timeout=10)
        self.bayrak = set(BAYRAK.findall(yardim))
        # --tahliye-uret gibi yalnız iç kullanımda olan seçenekler.
        ana = oku(Path("selfhost/codegen.kem")).split("işlev main(")[-1]
        self.bayrak.update(re.findall(r'metin_esit\(a, "(--[\w-]+)"\)', ana))
        self.hedef = set(tarifleri_oku(Path.cwd())) | set(tarifleri_oku(Path.cwd(), "tests/drivers/Makefile.drivers"))
        if not {"--check", "--llvm"} <= self.bayrak or "calistir_kitap" not in self.hedef:
            raise ValueError("Derleyici veya make veritabanı okunamadı")


def iddialar(yol, metin, k):
    for no, s in enumerate(metin.splitlines(), 1):
        for m in KOMUT.finditer(s):
            komut = m[1].strip()
            yield no, "komut", komut, "statik"
            # Bağ kapısı tek başına yazılmış make komutlarını sınar.
            if re.match(r"^(?:mingw32-)?make ", komut):
                for i, ad in enumerate(komut.split()[1:]):
                    if re.fullmatch(r"[a-zA-Z][\w.-]*", ad) and komut.split()[i] != "-f":
                        yield no, "hedef", ad, "var" if ad in k.hedef else "yok"
        for a in HEDEF.findall(s):
            yield no, "hedef", a, "var" if a in k.hedef else "yok"
        for a in BAYRAK.findall(s):
            if DERLEYICI.search(s) or a in k.bayrak:
                yield no, "bayrak", a, "var" if a in k.bayrak else "yok"
            else:
                yield no, "bayrak", a, "diğer araç"
        for a in YOL.findall(s):
            p = Path(a)
            if p.parts[0] in KOKLER or a.startswith("../"):
                durum = "var" if any(q.resolve().is_relative_to(Path.cwd()) and q.is_file()
                                    for q in (p, yol.parent / p)) else "yok"
            else:
                durum = "ürün veya dış yol"
            yield no, "yol", a, durum
        for a in TANI.findall(s):
            if re.match("[A-Z]+", a)[0] in k.on_ek or "tanı" in s:
                yield no, "tanı", a, "var" if a in k.tani else "yok"
        for a in k.sozcuk.findall(s):
            yield no, "anahtar", a, k.anahtar[a]
        for a in SAYI.findall(s):
            yield no, "sayı", a, "bağlam"
        for a in re.findall(r"`(\w+)` (?:bir )?anahtar sözcü", s):
            if a not in k.anahtar:
                yield no, "anahtar", a, "yok"


def ornekler(yol, metin):
    for no, tur, kod, once in bloklar(yol, metin):
        if tur in ("kemgu", "kem", "kemgu-govde", "imza") or (not tur and yol.parent == DIZIN / "stdlib"):
            hata = kontrol(yol, kod, once, tur)
            ret = RET.fullmatch(once)
            yield no, "imza" if tur == "imza" else "örnek", ret[1] if ret else "kabul", hata or "geçti"


def rapor():
    k = Kaynak()
    say = Counter()
    with (Path(mkdtemp(dir="build", prefix="iddia154-")) / "iddialar.tsv").open(
            "w", encoding="utf-8", newline="") as f:
        print(f.name, flush=True)
        t = csv.writer(f, delimiter="\t", lineterminator="\n")
        t.writerow(("yol", "satır", "tür", "iddia", "denetim"))
        for p in belgeler():
            s = oku(p)
            for liste in (iddialar(p, s, k), ornekler(p, s)):
                for n, tur, ad, durum in liste:
                    t.writerow((p.as_posix(), n, tur, ad, durum.replace("\n", " / ")))
                    say[tur] += 1
    print(dict(say))


if __name__ == "__main__":
    rapor()
