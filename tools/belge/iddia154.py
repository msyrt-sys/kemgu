"""Markdown içindeki sınanabilir adları ve örnekleri konumlarıyla çıkar."""
from collections import Counter
import ast
import csv
from functools import cache
from pathlib import Path
import re
import subprocess
import sys
from tempfile import mkdtemp

import dil_uret
import secenekler
from ornek154 import RET, bloklar, kontrol
from tani_dizini import KOD

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
from belge_baglari import komutlar
from make_tarifleri import tarifleri_oku

DIZIN = Path("belgeler")
ENVANTER = Path("docs/drivers/codex154_envanter.tsv")
BAYRAK = re.compile(r"(?<![\w-])--[a-zA-Z][\w-]*")
KOMUT = re.compile(r"(?:^(?!`)|(?<!`)`(?=[\w.])|\$ |&&|\| )\s*((?:[A-Z_0-9]+=\S+ +)*(?:make|mingw32-make|python3?|bash|sh|git|clang|"
                   r"(?:\./)?(?:build/)?(?:kemgu|codegen)(?:\.exe)?|qemu-system-[\w-]+)\b[^`#|;&]*)")
YOL = re.compile(r"(?<![\w/])(?:\.{1,2}/)*(?:[\w.-]+/)+[\w.-]+\."
                 r"(?:kem|py|sh|md|c|h|mk|tsv|lean|ld|S|json|toml|yml|png|txt|dat|asm|gz|ll|o|elf|img|exe)\b")
TANI = re.compile(rf"(?<![\w-]){KOD}\b")
SAYI = re.compile(r"\b(?:0[xX][a-fA-F0-9]+|\d+(?:[.,]\d+)*)\b")
HEDEF = re.compile(r"(?<![\w:])(?:calistir_\w+|dalga\d+-[\w-]+)\b")
DERLEYICI = re.compile(r"\b(?:kemgu|codegen)(?:\.exe)?\s+-")
KOKLER = set("belgeler boot docs drivers editor examples kütüphane linker otomasyon proofs runtime selfhost src stdlib test tests tohum tools".split())
DEPO = re.compile(r"`((?:" + "|".join(sorted(KOKLER)) + r")/[\w./-]+)`")


def oku(yol):
    with yol.open(encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


@cache
def envanter():
    with ENVANTER.open(encoding="utf-8", newline="") as f:
        satirlar = list(csv.DictReader(f, delimiter="\t"))
    kayit = {Path(r["yol"]): r for r in satirlar}
    if not kayit or len(kayit) != len(satirlar):
        raise ValueError("Envanter boş veya yinelenen yol var")
    for p, r in kayit.items():
        if not all(r.values()) or r["sınıf"] not in {"geçerli", "düzeltilmeli", "tarihî", "tekrar"}:
            raise ValueError(f"{p}: eksik veya hatalı envanter kaydı")
    return kayit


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
        self.konuk = set().union(*secenekler.kaynak().values())
        self.komut = set(dict(secenekler.kullanici.yardim.tablo())) | {"ayir"}
        self.kok = set(tarifleri_oku(Path.cwd()))
        self.surucu = set(tarifleri_oku(Path.cwd(), "tests/drivers/Makefile.drivers"))
        self.hedef = self.kok | self.surucu
        if not {"--check", "--llvm"} <= self.bayrak or "calistir_kitap" not in self.hedef:
            raise ValueError("Derleyici veya make veritabanı okunamadı")


# Konuk seçeneklerinin komut başına tam eşlemesini belge_baglari yapar.
# Burada konak seçeneklerini ve betiklere iletilen seçenekleri ayır.
DIS_ARAC = {"--tags", "--defsym", "--version", "--no-hardlinks", "--needed", "--output-sync", "--shutdown", "--now", "--quiet"}
EK_KAYNAK = {
    "Dosya_Sistemi_Yazma_Sirasi.md": ["tests/drivers/fs/dalga49_kesinti.py"],
    "Test_Kosucu.md": ["tests/qemu/dalga48_yuk.py"],
    "Kurulum_Paket.md": ["tools/surum/kur.sh"],
    "16-programlar.md": ["test/ornekler/programlar"],
}
MODEL = {"KEMGU_DRF_Teoremi.md", "KEMGU_Operasyonel_Semantik.md"}


@cache
def betik_bayraklari(p):
    metin = oku(p)
    sonuc = set(BAYRAK.findall(metin))
    # Örneğin dongu.py seçenekleri bir ad demetinden oluşturur.
    if p.suffix == ".py" and "add_argument" in metin:
        for dongu in ast.walk(ast.parse(metin)):
            if (isinstance(dongu, ast.For) and isinstance(dongu.target, ast.Name)
                    and isinstance(dongu.iter, (ast.Tuple, ast.List))
                    and f"add_argument('--'+{dongu.target.id}," in metin.replace('"', "'")):
                sonuc.update("--" + a.value for a in dongu.iter.elts
                             if isinstance(a, ast.Constant) and isinstance(a.value, str))
    return sonuc


def diger_bayraklar(yol, metin, k):
    adlar = set(EK_KAYNAK.get(yol.name, ()))
    # Yalnız atölye kılavuzu bu okuyucuyu kullanır. Öteki README
    # dosyalarına aynı seçenekleri açma.
    if yol == DIZIN / "ornekler/README.md":
        adlar.add("test/ornekler/programlar/ortak.kem")
    adlar.update(re.findall(r"\b(?:tools|tests|examples)/[\w./-]+\.(?:py|sh|kem)\b", metin))
    secenekler = k.konuk | DIS_ARAC
    for ad in adlar:
        p = Path(ad)
        if ".." in p.parts:
            continue
        for q in ([p] if p.is_file() else p.glob("*.kem")):
            secenekler.update(betik_bayraklari(q))
    return secenekler


@cache
def eski_yollar():
    # Aynı tarihsel dosya istisnalarını ikinci bir listede saklama.
    eski = set()
    for liste in Path("docs/drivers").glob("codex[0-9]*_belgeler.tsv"):
        for satir in oku(liste).splitlines()[1:]:
            p, *_, adlar = satir.split("\t")
            eski.update((Path(p), ad) for ad in adlar.split() if ad != "-")
    return eski


@cache
def sayfa_urunleri(yol, metin):
    # Alıştırma sayfası kendi dizinini ve arşivini kurar. Yalnız kabuk kutusundaki
    # mkdir ve tar -c sayılır, düz metinde anılan ad kabul edilmez.
    kabuk = [s for _, s in kabuk_satirlari(yol, metin)]
    dizinler = {a for s in kabuk for a in re.findall(r"(?:^|&& )mkdir (?:-p )?([\w-]+)(?=$|[ )])", s)}
    arsivler = {Path(a).name for s in kabuk for a in re.findall(r"tar -c\w* (\S+)", s)}
    return dizinler - KOKLER, arsivler


def yol_durumu(yol, ad, satir, metin=""):
    p = Path(ad)
    dizinler, arsivler = sayfa_urunleri(yol, metin)
    if p.parts[0] in dizinler or p.name in arsivler:
        return "sayfa ürünü"
    if (yol, ad) in eski_yollar():
        return "tarihî veya dış ad"
    if "$" + ad in satir:
        return "betik değişkeni"
    if p.parts[0] == "build" or yol.name == "Kurulum_Paket.md" and ("linux/" in ad or ad == "editor/kemgu.vsix"):
        return "ürün"
    if p.parts[0] not in KOKLER and not ad.startswith("../") and p.suffix in (".img", ".elf", ".png", ".txt", ".sh"):
        return "konuk veya paket"
    kokler = [Path.cwd(), yol.parent]
    if "(cd build &&" in satir:
        kokler = [Path("build")]
    for kok in kokler:
        q = (kok / p).resolve()
        if q.is_relative_to(Path.cwd()) and (q.is_file() or (q.is_dir() and not p.suffix)):
            return "var"
    if any(ad in u for u in re.findall(r"https?://[^ )]+", satir)):
        return "dış bağlantı"
    return "yok"


def oturumlar(yol, metin, k):
    for n, tur, kod, _ in bloklar(yol, metin):
        if tur != "oturum":
            continue
        adlar = k.komut.copy()
        for no, satir in enumerate(kod.splitlines(), n + 1):
            if not satir.startswith("> "):
                continue
            komut = satir[2:].strip()
            ad = komut.partition(" ")[0]
            yield no, "konuk komutu", komut, "var" if ad in adlar else "yok"
            # Takma ad yalnız tanımlandığı oturumda geçerlidir.
            takma = re.fullmatch(r"takma (\w+)=(\w+)", komut)
            if takma and takma[2] in adlar:
                adlar.add(takma[1])


def kabuk_satirlari(yol, metin):
    # Kalıp dışı araçları da raporla. Birden çok satıra yayılmış komutun
    # ilk satırını sakla, gömülü Python programını kabuk komutu sayma.
    for n, tur, kod, _ in bloklar(yol, metin):
        if tur not in ("sh", "bash", "shell", "powershell", "console"):
            continue
        son = None
        devami = ""
        for no, satir in enumerate(kod.splitlines(), n + 1):
            if son:
                if satir.strip() == son:
                    son = None
                continue
            if not devami:
                ilk = no
            s = devami + satir.strip()
            if s.endswith("\\"):
                devami = s[:-1] + " "
                continue
            devami = ""
            if not s or s.startswith("#") or s in ("fi", "done", "}"):
                continue
            sinir = re.search(r"<<\s*['\"]?(\w+)", s)
            if sinir:
                son = sinir[1]
            yield ilk, s


def iddialar(yol, metin, k):
    yield from oturumlar(yol, metin, k)
    kabuk = dict(kabuk_satirlari(yol, metin))
    diger = diger_bayraklar(yol, metin, k)
    for no, s in enumerate(metin.splitlines(), 1):
        hedefler = set(HEDEF.findall(re.sub(r"<!--.*?-->", "", s)))
        if no in kabuk:
            yield no, "komut", kabuk[no], "statik"
        for m in KOMUT.finditer(kabuk.get(no, s)):
            komut = m[1].strip()
            if no not in kabuk:
                yield no, "komut", komut, "statik"
            # Düz metin ve birleşik komutlarda da hedef adını yakala.
            parcali = re.sub(r"^(?:[A-Z_0-9]+=\S+ +)+", "", komut).split()
            if parcali and parcali[0] in ("make", "mingw32-make"):
                # Hedefin hangi makefile'da bulunacağını mevcut bağ denetçisi bilir.
                eksik = set(komutlar(komut, (k.kok, k.surucu)))
                yerel = re.match(r"\(cd ([\w-]+) && make ", kabuk.get(no, ""))
                if yerel and yerel[1] in sayfa_urunleri(yol, metin)[0]:
                    # Hedef deponun değil, sayfanın kurduğu projenin Makefile'ındadır.
                    eksik = set()
                for i, ad in enumerate(parcali[1:]):
                    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_.-]*", ad) and parcali[i] != "-f":
                        hedefler.discard(ad)
                        yield no, "hedef", ad, "yok" if ("hedef", ad) in eksik else "var"
        for a in sorted(hedefler):
            yield no, "hedef", a, "var" if a in k.hedef else "yok"
        for m in BAYRAK.finditer(s):
            a = m[0]
            parca = s[:m.start()].split("`")[-1] + a
            konak = DERLEYICI.match(parca.lstrip("./").removeprefix("build/")) and ("build/" in parca or yol.name not in (
                "komutlar.md", "KEMGU_OS_Kullanici_Kilavuzu.md"))
            if a in k.bayrak:
                durum = "derleyici"
            else:
                durum = "diğer araç" if not konak and a in diger else "yok"
            yield no, "bayrak", a, durum
        yollar = YOL.findall(s)
        for a in yollar + [ad for ad in DEPO.findall(s) if ad not in yollar]:
            yield no, "yol", a, yol_durumu(yol, a, s, metin)
        for a in TANI.findall(s):
            if a in k.tani:
                yield no, "tanı", a, "var"
            elif a == "CP001" and yol.name in MODEL and "CP001..CP005" in s:
                yield no, "tanı", a, "V1 varsayımı"
            elif (re.search(r"\d{3}", a) and re.match("[A-Z]+", a)[0] in k.on_ek and a != "M900" and
                  not re.fullmatch(r"G\d{3}", a)) or re.search(rf"tanı (?:kodu )?`?{a}\b", s, re.I):
                yield no, "tanı", a, "yok"
        for a in k.sozcuk.findall(s):
            yield no, "anahtar", a, k.anahtar[a]
        for a in SAYI.findall(s):
            yield no, "sayı", a, "bağlam"
        for a in re.findall(r"`(\w+)` (?:bir )?anahtar sözcü", s):
            if a not in k.anahtar:
                yield no, "anahtar", a, "yok"
        for adet, ad in re.findall(r"\b(\d+) (anahtar sözcük|anahtar kelime|tanı kodu)\b", s):
            beklenen = len(k.tani if ad == "tanı kodu" else k.anahtar)
            yield no, "sayım", f"{adet} {ad}", "var" if int(adet) == beklenen else "yok"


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
        t.writerow(("yol", "satır", "tür", "iddia", "denetim", "dönem"))
        for p in belgeler():
            s = oku(p)
            donem = "tarihî" if s.startswith("> Tarihî belge") else "güncel"
            for liste in (iddialar(p, s, k), ornekler(p, s)):
                for n, tur, ad, durum in liste:
                    t.writerow((p.as_posix(), n, tur, ad, durum.replace("\n", " / "), donem))
                    say[tur] += 1
    print(dict(say))


if __name__ == "__main__":
    rapor()
