"""KEMGU hedeflerinin gerçek birleşik kaynaklarından çalışma zamanı ABI'sini ölç."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import cache
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from unittest.mock import patch

from make_tarifleri import tarifleri_oku

sys.path[:0] = ["tests/qemu", "test"]
import surec_elf as elf
from x86_heap_bagla import bagla

KEM = Path("build/kemgu.exe" if os.name == "nt" else "build/kemgu")
ARM, BIOS, UEFI, XELF, AELF = "ARM64", "BIOS", "UEFI", "ELF-x86_64", "ELF-ARM64"
HEDEFLER = ("Konak", ARM, BIOS, UEFI, XELF, AELF)
AD = r"(?:kdl_\w+|puts|malloc|free|memcpy)"
BASLIK = re.compile(r"^(declare|define) (.+?) @(" + AD + r")\(([^)]*)\)", re.M)
CAGRI = re.compile(r"\bcall (\w+) @(" + AD + r")\(([^)]*)\)")
ISLEV = re.compile(r"^define [^@\n]+@([^ (]+)\(", re.M)


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def calistir(*komut):
    sonuc = subprocess.run(komut, capture_output=True, encoding="utf-8", errors="replace")
    if sonuc.returncode:
        raise ValueError(f"{komut} rc={sonuc.returncode}\n{sonuc.stderr}\n{sonuc.stdout[:800]}")
    return sonuc.stdout


def bellek():
    if Path("/proc/meminfo").exists():
        kb = int(re.search(r"MemAvailable:\s+(\d+)", oku("/proc/meminfo"))[1])
        if kb < 10 * 1024**2:
            raise ValueError("Derleme için kullanılabilir bellek 10 GiB altında")


def imza(donus, arg):
    return donus.split()[-1] + "(" + ",".join(x.split()[0] for x in arg.split(",") if x.strip()) + ")"


def tablolar(ir):
    bildirim, tanim = {}, {}
    for tur, donus, ad, arg in BASLIK.findall(ir):
        if set(donus.split()) & {"weak", "weak_odr", "extern_weak", "internal", "private", "available_externally"}:
            continue
        tablo = tanim if tur == "define" else bildirim
        if ad in tablo and (tur == "define" or tablo[ad] != imza(donus, arg)):
            raise ValueError(f"Çift {tur} {ad}")
        tablo[ad] = imza(donus, arg)
    return bildirim, tanim


@cache
def c_tanimlari(komut, kaynak):
    # Nesneyi diske yazmadan, gerçek -D ve -target seçenekleriyle ön işlemden geçir.
    bellek()
    secenek = shlex.split(komut.strip().lstrip("@"))[1:]
    del secenek[secenek.index("-o"):secenek.index("-o")+2]
    secenek = [s for s in secenek if s not in ("-MMD", "-MP", "-c", "$<", kaynak)]
    return tablolar(calistir("clang", *secenek, "-S", "-emit-llvm", kaynak, "-o", "-"))[1]


def nesneler(tarif, satir):
    sonuc = {}
    for ad in re.findall(r"build/[\w./-]+\.o\b", satir):
        if ad not in tarif:
            if not ad.startswith("build/kem_os"):
                raise ValueError(f"Nesne tarifi yok {ad}")
            continue
        t = tarif[ad]
        if t.onkosullar[0].endswith(".c"):
            sonuc.update(c_tanimlari(t.komut, t.onkosullar[0]))
    return sonuc


@dataclass
class Birim:
    hedef: str
    ad: str
    kaynak: str
    bayrak: list
    dis: dict
    yollar: tuple = ()
    smp: bool = False

    def ir(self, dizin):
        bellek()
        yol = dizin / (self.hedef + "-" + self.ad + ".kem")
        yol.write_bytes(self.kaynak.encode("utf-8"))
        if self.smp:
            bagla(yol, arm=self.hedef == ARM)
        ir = calistir(KEM, "--llvm", *self.bayrak, yol)
        if not ISLEV.search(ir):
            raise ValueError(f"{self.hedef} {self.ad} boş IR")
        return ir


def birlestir(hedef, ad, yollar, bayrak, dis, smp):
    kaynak = "".join(oku(p) for p in yollar)
    return Birim(hedef, ad, kaynak, bayrak, dis, tuple(yollar), smp)


def cekirdek(tarif, hedef):
    t = tarif["calistir_kem_os_arm" if hedef == ARM else "_kem_os_x86_derle"]
    komut = t.komut.replace("\\\n", " ")
    istek = re.search(r"--llvm (.+?) (\S+_comb.kem) >", komut)
    cat = re.search(r"\bcat (.+?) > " + re.escape(istek[2]), komut)
    ld = re.search(r"^\s*ld\.lld .*", komut, re.M)
    return birlestir(hedef, "ana", shlex.split(cat[1]), shlex.split(istek[1]),
                      nesneler(tarif, ld[0]), "x86_heap_bagla.py" in komut)


def uefi(tarif):
    komut = "\n".join(t.komut for t in tarif.values() if "uefi_harness.sh" in t.komut)
    betik, = set(re.findall(r"bash (\S+uefi_harness.sh)", komut))
    kod = oku(betik)
    # Yalnız RT ve KAYNAK seçimi. Derleme, imaj ve önyükleme bölümlerini çalıştırma.
    secim = kod[kod.index('RT="'):kod.index("esac", kod.index('RT="'))+4]
    if 'cat $RT "$KAYNAK" >' not in kod:
        raise ValueError(f"{betik} birleştirme tarifi değişti")
    dis = nesneler(tarif, re.search(r"^OBJ=.*", kod, re.M)[0])
    for giris in sorted({"", *re.findall(r"UEFI_KAYNAK=(\S+\.kem)", komut),
                         *re.findall(r"^ (\w+\.kem)\)", secim, re.M)}):
        if giris and "/" not in giris:
            giris = "test/ornekler/" + giris
        satir = calistir("bash", "-eu", "-c",
                         'unset KEMGU_TAHLIYE KEMGU_CEKIRDEK_BAYRAK; UEFI_KAYNAK=$1\n' +
                         secim + '\necho "${KEMGU_CEKIRDEK_BAYRAK:-}"\necho "$RT $KAYNAK"', "sec", giris)
        ek, yollar = satir.splitlines()
        yield birlestir(UEFI, Path(yollar.split()[-1]).stem, yollar.split(),
                         [*ek.split(), "--mimari", "x86_64-none"], dis, True)


def kullanici(tarif, dizin, tum):
    # ELF tarifinin kendisi ortak/ek/asm seçimini yapar. Bağlamadan hemen önce dur.
    desen = tarif["build/kullanici/%.elf"]
    if elf.__file__ and Path(elf.__file__).name not in desen.komut:
        raise ValueError("Kullanıcı ELF tarifi değişti")
    dosyalar = sorted(Path().glob(desen.onkosullar[0].replace("%", "*")))
    if not dosyalar:
        raise ValueError("Kullanıcı ELF kaynağı bulunamadı")

    class Hazir(Exception):
        pass

    def al(derleyici, kaynak, birlesik, *args):
        raise Hazir(oku(birlesik))

    def gecici(**kwargs):
        return TemporaryDirectory(dir=dizin)

    with patch.dict(os.environ, KEMGU_ELF_ONBELLEK="0"), patch.object(elf, "derlemeyi_yurut", al), \
            patch.object(elf, "calisma_dizini", gecici):
        for arm in (False, True):
            for p in dosyalar:
                if not tum and p.stem not in {"merhaba", *elf.TAHLIYELI}:
                    continue
                try:
                    elf.derle(KEM, p, dizin / "gecici.elf", arm=arm)
                except Hazir as kaynak:
                    bayrak = ["--tahliye"] if p.stem in elf.TAHLIYELI else []
                    yield Birim(AELF if arm else XELF, p.stem, kaynak.args[0],
                                bayrak + ["--mimari", "arm64" if arm else "x86_64-none"], {}, (str(p),))
                else:
                    raise ValueError("ELF derleme sınırı değişti")


def temel(tarif, dizin, tum=False):
    yield cekirdek(tarif, ARM)
    yield cekirdek(tarif, BIOS)
    yield from {b.ad: b for b in uefi(tarif)}.values()
    yield from kullanici(tarif, dizin, tum)


def sozlesme():
    # Sabit declare'ler yanında --tahliye'nin döngüyle ürettiği _r imzaları da gerekli.
    kaynak = oku("selfhost/codegen.kem")
    metin = "\n".join(re.findall(r'yaz_str\("(declare [^"]+)"\)', kaynak))
    bildirim = tablolar(metin)[0]
    cagrilar = set(re.findall(r'"[^"\n]*\bcall \w+ @(kdl_\w+)\(', kaynak))
    return bildirim, cagrilar


def profil(b, dizin):
    ir = b.ir(dizin)
    bildirim, tanim = tablolar(ir)
    return b, bildirim, tanim | b.dis


def profiller(tarif, dizin):
    sabit, cagrilar = sozlesme()
    konak = nesneler(tarif, "build/kdl_runtime.o build/kdl_runtime_mmio.o")
    konak.update({k: v for k, v in sabit.items() if not k.startswith("kdl_")})
    sonuc = {"Konak": [(sabit.copy(), konak)]}
    birimler = list(temel(tarif, dizin))
    with ThreadPoolExecutor(2) as havuz:
        for b, bildirim, tanim in havuz.map(lambda b: profil(b, dizin), birimler):
            sonuc.setdefault(b.hedef, []).append((bildirim, tanim))
            for ad, tip in bildirim.items():
                if sabit.setdefault(ad, tip) != tip:
                    raise ValueError(f"{b.hedef} {ad} declare çelişkisi")
    sonuc["Konak"] = [(sabit, konak)]
    # Bunlar çalışma zamanı API'si değil, derleyicinin geçersiz IR işaretçileri.
    hata = {ad for ad in cagrilar if ad.startswith("kdl_cg_hata_")}
    if cagrilar - sabit.keys() - hata:
        raise ValueError(f"Bildirimsiz çağrı {cagrilar - sabit.keys() - hata}")
    if set(sonuc) != set(HEDEFLER):
        raise ValueError("Eksik hedef")
    return sonuc, sabit, hata


def durum(profiller, ad):
    if ad in {"kdl_metin_biriktir", "kdl_yazdir_puts"} and all(ad not in f for _, f in profiller):
        return "–"
    # Bir kipte hiç yayılmayan yardımcıyı bağlama kusuru sayma.
    if all(ad in f for _, f in profiller):
        return "V"
    etkin = [ad in f for d, f in profiller if ad in d]
    if not etkin:
        return "–"
    if not all(etkin):
        return "B"
    return "V*"


def satir(ad, hucreler):
    return "| " + " | ".join([ad, *hucreler]) + " |"


def tablo(baslik):
    return [satir(baslik, HEDEFLER), satir("---", ["---"] * len(HEDEFLER))]


def matris(tarif, dizin):
    hedef, abi, hata = profiller(tarif, dizin)
    adlar = sorted(k for k in abi if k.startswith("kdl_"))
    satirlar = {ad: [durum(hedef[h], ad) for h in HEDEFLER] for ad in adlar}
    eksik = sum("B" in d[1:4] for d in satirlar.values())
    sayi = sum(d.count("B") for d in satirlar.values())
    satirlar_md = [
        "# Çalışma zamanı ve hedefler", "",
        f"{len(adlar)} çalışma zamanı simgesinde {sayi} bağlanamayan hücre var. "
        f"Bunların {eksik} ayrı simgesi en az bir çekirdekte eksik.", "",
        "V güçlü tanım, V* yalnız yardımcıyı yayan kipte tanım, B çağrılırsa bağlama hatası, "
        "R derleyici reddi, – bu tarifte üretilmeyen yardımcı. Hedefe özgü ret gözlenmedi. "
        "B, mevcut programın bu çağrıyı yaptığı anlamına gelmez.", "",
        "ARM64 tahliyeli ana çekirdek, BIOS x86_64 PVH, UEFI varsayılan, blok ve tahliyeli kabuk. "
        "ELF sütunları olağan kullanıcı programını ve tahliyeli hizmeti kapsar. "
        "Özel derleyici ELF’inin ekleri başka programa tanım sağlamaz.", "",
        "## Çalışma zamanı", "", *tablo("Simge ve LLVM imzası")]
    for ad, d in satirlar.items():
        satirlar_md.append(satir(f"`{ad}` `{abi[ad]}`", d))
    satirlar_md += ["", "Yalnız hatalı kod üretiminin tanı işaretleri (altı hedefte de "
                    "tanımsız, bildirimsiz çağrı oluşursa kapı kırmızı) " +
                    ", ".join(f"`{ad}`" for ad in sorted(hata)) + ".", ""]
    from matris131 import dil
    return satirlar_md + dil(hedef, abi, dizin), hedef, abi


def ana():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--matris", action="store_true")
    a = p.parse_args()
    bas = time.monotonic()
    with TemporaryDirectory(dir="build", prefix="hedef131-") as td:
        dizin = Path(td)
        tarif = tarifleri_oku(".")
        if a.matris:
            print("\n".join(matris(tarif, dizin)[0]))
        else:
            raise ValueError("--matris gerekli")
    print(f"hedef131 {time.monotonic()-bas:.2f} s", file=sys.stderr)


if __name__ == "__main__":
    ana()
