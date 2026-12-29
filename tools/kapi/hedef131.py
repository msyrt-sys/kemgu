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
# clang öznitelikleri ayraç ve virgül taşır: captures(address, provenance).
ARG = r"\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)"
BASLIK = re.compile(r"^(declare|define) (.+?) @(" + AD + ")" + ARG, re.M)
CAGRI = re.compile(r"\bcall (\w+) @(" + AD + ")" + ARG)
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
    while "(" in arg:
        arg = re.sub(r"\([^()]*\)", "", arg)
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
    konuk_dizini: str = ""

    @property
    def dosya_adi(self):
        # Kullanıcı ve sınama konuğu adaş olabilir. ABI kuralları asıl adı kullanır.
        return "-".join(filter(None, (self.hedef, self.konuk_dizini, self.ad))) + ".kem"

    def ir(self, dizin):
        bellek()
        yol = dizin / self.dosya_adi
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


def konuklar(dizin):
    # Test koşucularının hazırladığı bağımsız ELF'ler de aynı ABI ile derlenir.
    # Mimariye özel asm varsa yalnız o mimaride geçerli bir programdır.
    for yol in sorted(Path("tests").rglob("*.kem")):
        kod = oku(yol)
        if not re.search(r"^\s*işlev\s+kullanici_main\s*\(", kod, re.M):
            continue
        if yol == Path("tests/hizos173/is.kem"):
            # tools/hizos/hazirla.program aynı kitaplığı mt_ayir ve mt_iade için ekler.
            kod = oku("runtime/kullanici/ortak/kem_metin_arac.kem") + "\n" + kod
            yol = dizin / yol.name
            yol.write_text(kod, encoding="utf-8", newline="")
        elif yol.name == "surec108.kem":
            # surec108.zincir_elf, ortak yordamları main'den önce birleştirir.
            taban = yol.with_name("kaynak_omru.kem")
            kod = oku(taban).split("işlev kullanici_main(")[0] + kod
            yol = dizin / yol.name
            yol.write_text(kod, encoding="utf-8", newline="")
        yield yol, set(re.findall(r"mimari:\s*(arm64|x86_64)\b", kod))


def ir_ortami(dizin):
    import ir_calisma
    from dalga52_arm_token import ORTAK as arm_ortak

    class Kaynak(Exception):
        pass

    def yakala(derleyici, *args):
        if args[0] != "--llvm":
            raise ValueError("IR çalışma zamanı tarifi değişti")
        raise Kaynak(oku(args[-1]), list(args[1:-1]))

    # ir.elf içine gömülen ikinci çalışma zamanı. İlk derleyici çağrısında
    # kesildiği için hiçbir nesne, paket veya ELF üretilmez.
    with patch.object(ir_calisma, "calistir", yakala):
        for arm in (False, True):
            try:
                ir_calisma.hazirla(dizin, KEM, arm_ortak if arm else elf.ORTAK, arm)
            except Kaynak as k:
                yield Birim(AELF if arm else XELF, "ir_calisma", *k.args, {})
            else:
                raise ValueError("IR çalışma zamanı derleme sınırı değişti")


def kullanici(tarif, dizin, tum):
    # ELF tarifinin kendisi ortak/ek/asm seçimini yapar. Bağlamadan hemen önce dur.
    desen = tarif["build/kullanici/%.elf"]
    if elf.__file__ and Path(elf.__file__).name not in desen.komut:
        raise ValueError("Kullanıcı ELF tarifi değişti")
    dosyalar = sorted(Path().glob(desen.onkosullar[0].replace("%", "*")))
    if not dosyalar:
        raise ValueError("Kullanıcı ELF kaynağı bulunamadı")

    katilan = [(p, set()) for p in dosyalar]
    if tum:
        katilan.extend(konuklar(dizin))
        yield from ir_ortami(dizin)

    class Hazir(Exception):
        pass

    def al(derleyici, kaynak, birlesik, *args):
        raise Hazir(oku(birlesik))

    def gecici(**kwargs):
        return TemporaryDirectory(dir=dizin)

    okunan = []
    oku_bayt = Path.read_bytes

    def izle(yol):
        if yol.name.endswith((".kem", ".kem.in")):
            okunan.append(str(yol))
        return oku_bayt(yol)

    with patch.object(Path, "read_bytes", izle), patch.dict(os.environ, KEMGU_ELF_ONBELLEK="0"), patch.object(elf, "derlemeyi_yurut", al), \
            patch.object(elf, "calisma_dizini", gecici):
        for arm in (False, True):
            for p, mimariler in katilan:
                if mimariler and ("arm64" if arm else "x86_64") not in mimariler:
                    continue
                if not tum and p.stem not in {"merhaba", *elf.TAHLIYELI}:
                    continue
                okunan.clear()
                try:
                    elf.derle(KEM, p, dizin / "gecici.elf", arm=arm)
                except Hazir as kaynak:
                    bayrak = ["--tahliye"] if p.stem in elf.TAHLIYELI else []
                    yield Birim(AELF if arm else XELF, p.stem, kaynak.args[0],
                                bayrak + ["--mimari", "arm64" if arm else "x86_64-none"], {}, tuple(okunan),
                                konuk_dizini="-".join(p.parent.parts) if p.is_relative_to("tests") else "")
                else:
                    raise ValueError("ELF derleme sınırı değişti")


def temel(tarif, dizin, tum=False):
    yield cekirdek(tarif, ARM)
    yield cekirdek(tarif, BIOS)
    uefi_birimleri = {b.ad: b for b in uefi(tarif)}
    yield from uefi_birimleri.values()
    if tum:
        for p in re.findall(r'cat (\S+\.kem) >> "\$W/comb.kem"', oku("test/bm_x86_uefi_harness.sh")):
            ana = next(b for b in uefi_birimleri.values() if ("--tahliye" in b.bayrak) == ("saglamlik" in p))
            yield birlestir(UEFI, Path(p).stem, [*ana.yollar, p], ana.bayrak, ana.dis, True)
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
        "İmzalar derleyici bildirimleridir. Konakta V yalnız simgenin varlığını gösterir. "
        "Yetki devri ve ELF bağlama sonrası izin listesi için "
        "[C132-004 ve C132-003](../../otomasyon/chatgpt/codex132_bulgular.md) geçerlidir.", "",
        "## Çalışma zamanı", "", *tablo("Simge ve LLVM imzası")]
    for ad, d in satirlar.items():
        satirlar_md.append(satir(f"`{ad}` `{abi[ad]}`", d))
    satirlar_md += ["", "Yalnız hatalı kod üretiminin tanı işaretleri (altı hedefte de "
                    "tanımsız, bildirimsiz çağrı oluşursa kapı kırmızı) " +
                    ", ".join(f"`{ad}`" for ad in sorted(hata)) + ".", ""]
    from matris131 import dil, moduller
    return satirlar_md + dil(hedef, abi, dizin) + moduller(hedef, dizin), hedef, abi


def arm_deneyleri(tarif):
    from arm_paralel_kahin import asal_kodu

    # Bu deneylerin tümü arm_deney_derle üzerinden aynı ARM64 tarifini
    # genişletir. Bağımsız main'leri ayırıp çekirdeği bir kez daha derle.
    kok = Path("tests/qemu")
    desen = r"""deney_derle\([^,\n]+,\s*['"]([\w.]+\.kem)['"]"""
    yollar = sorted({kok / ad for p in kok.glob("*.py") for ad in re.findall(desen, oku(p))})
    if not yollar or "işlev kas_os_giris()" not in oku(kok / "arm_deney_derle.py"):
        raise ValueError("ARM64 deney tarifi değişti")
    b = cekirdek(tarif, ARM)
    b.ad = "deneyler"
    # Kâhinlerin yalnız değerini değiştirdiği sabitler. Ham IR'da iki
    # dal da bulunur. Port için yalnız türü gereklidir.
    ek = [asal_kodu(), "sabit KAT_YEREL: tam64 = 0;", "sabit AO_DOSYA: mantıksal = doğru;",
          "sabit AO_TUR: tam64 = 1;", "sabit AO_TCP_PORT: tam32 = 1;"]
    for p in yollar:
        kod = oku(p)
        if kod.count("işlev main()") != 1 or re.search(r"işlev\s+" + AD + r"\b", kod):
            raise ValueError(f"{p} ayrı çalışma zamanı gerektiriyor")
        ek.append(kod.replace("işlev main()", f"işlev deney_{p.stem}()"))
    b.kaynak = b.kaynak.replace("işlev main()", "işlev kas_os_giris()")
    b.kaynak += "\n" + "\n".join(ek) + "\nişlev main() -> tam32 { ver 0; }"
    b.yollar += tuple(map(str, yollar))
    return b


def ekler(tarif):
    yield arm_deneyleri(tarif)
    # CAT kullanan diğer BIOS deneyleri de kendi RT ve OBJ kümeleriyle ölçülür.
    komut = "\n".join(t.komut for t in tarif.values())
    for p in sorted(set(re.findall(r"test/bm_x86_\w+_harness.sh", komut))):
        kod = oku(p).replace("\\\n", " ")
        if "cat $RT " not in kod or "UEFI_KAYNAK" in kod:
            continue
        if 'RT=$(python3' in kod:
            rt = oku(re.search(r'Path\("(test/[^"]+\.sh)"\)', kod)[1])
        else:
            rt = kod
        yollar = []
        for parca in re.findall(r'^RT="([^"]+)"', rt, re.M):
            yollar.extend(parca.replace("$RT", "").split())
        if not yollar:
            raise ValueError(f"{p} RT okunamadı")
        obj = re.search(r"^(?:OBJ=|ld\.lld ).*", kod, re.M)
        dis = nesneler(tarif, obj[0])
        for ek in re.findall(r'cat \$RT (.+?) >', kod):
            if '"$KAYNAK"' in ek:
                ek = re.search(r'^KAYNAK=".*?(test/[^"}]+\.kem)', kod, re.M)[1]
            bayrak = ["--mimari", "x86_64-none"]
            yield birlestir(BIOS, Path(p).stem, yollar + ek.split(), bayrak, dis, "x86_heap_bagla.py" in kod)
            if '"--tahliye"' in kod:
                yield birlestir(BIOS, Path(p).stem + "_tah", yollar + ek.split(),
                                 bayrak + ["--tahliye"], dis, False)

    # Diğer doğrudan LLVM tarifleri, küçük C çalışma zamanlı çekirdekler
    # ve ana kaynağı genişleten ölçüm çekirdekleri.
    for ad, t in tarif.items():
        if ad in ("calistir_kem_os_arm", "_kem_os_x86_derle"):
            continue
        kod = t.komut.replace("\\\n", " ")
        ld = re.search(r"^\s*ld\.lld .*", kod, re.M)
        if not ld or "linker/" not in ld[0]:
            continue
        for bayrak, yol, cikti in re.findall(r"--llvm (.*?)(\S+\.kem) > (\S+)\.ll", kod):
            hedef = BIOS if "elf_x86_64" in ld[0] else ARM
            if "linker/user-" in ld[0]:
                hedef = XELF if hedef == BIOS else AELF
            if yol.startswith("build/"):
                ek = re.findall(r"\bcat (.+?) >> " + re.escape(yol), kod)
                if not ek or "kem_os_comb.kem" not in kod:
                    raise ValueError(f"{ad} birleşimi çözülemedi")
                ana = cekirdek(tarif, ARM)
                ad_yeni = re.search(r'sub\(/main/, "(\w+)"\)', kod)[1]
                ana.kaynak = ana.kaynak.replace("işlev main()", f"işlev {ad_yeni}()")
                ana.yollar += tuple(ek)
                ana.kaynak += "".join(map(oku, ek))
                ana.ad = Path(yol).stem
                ana.bayrak = shlex.split(bayrak)
                yield ana
                continue
            satir = ld[0].replace(cikti+".o", "")
            dis = {}
            for komut, kaynak, nesne in re.findall(r"^\s*(clang .*?-c (\S+\.c)\s+-o (\S+\.o))$", kod, re.M):
                if nesne in satir:
                    dis.update(c_tanimlari(komut, kaynak))
                    satir = satir.replace(nesne, "")
            for nesne in re.findall(r"\.S -o (\S+\.o)", kod):
                satir = satir.replace(nesne, "")
            dis.update(nesneler(tarif, satir))
            yield birlestir(hedef, Path(yol).stem, [yol], shlex.split(bayrak), dis, False)


def cagiran(b, ad):
    ad = ad.strip('"')
    if "." in ad:
        aday = Path(*ad.split(".")[:-1]).with_suffix(".kem")
        if aday.exists():
            return str(aday)
    for p in b.yollar:
        if b.ad == "deneyler" and ad == "deney_" + Path(p).stem:
            return p
        if re.search(r"\bişlev\s+" + re.escape(ad) + r"\s*[(<]", oku(p)):
            return p
    return b.yollar[-1] if b.yollar else b.ad


def istekler(ir):
    # Dize sabitlerinde gömülü örnek IR olabilir. Sadece komutları ve işlev
    # adreslerini işle. ptrtoint(getelementptr(...)) içindeki virgüller argüman değil.
    simdi = ""
    for sat in ir.splitlines():
        if sat.startswith("define "):
            simdi = sat.split("@", 1)[1].split("(", 1)[0]
        elif sat == "}":
            simdi = ""
        elif simdi and "@" in sat and sat.startswith("  "):
            if "@kdl_" not in sat and not any(x in sat for x in ("@malloc(", "@free(", "@memcpy(", "@puts(")):
                continue
            if "ptrtoint (" in sat:
                sat = re.sub(r"ptrtoint \(.* to i\d+\)", "0", sat)
            es = CAGRI.search(sat)
            if es:
                yield es[2], imza(es[1], es[3]), simdi
            for ad in re.findall(r"ptr @(kdl_\w+)\b", sat):
                yield ad, None, simdi


def denetle(b, ir, abi):
    bildirim, tanim = tablolar(ir)
    for ad, tip in b.dis.items():
        if ad in tanim:
            raise ValueError(f"{b.hedef}/{b.ad} çift güçlü tanım {ad}")
        tanim[ad] = tip
    sorun = set()
    # Dalga 132. Kullanılmayan girişin kaybolması da gerilemedir.
    beklenen = {}
    if (b.hedef in (ARM, BIOS) and b.ad == "ana") or b.hedef == UEFI:
        beklenen = {"kdl_kesirli_metin": "ptr(double)", "kdl_kesirli_metin_r": "ptr(ptr,double)",
                    "kdl_metin_kesirli": "double(ptr)", "kdl_metin_kesirli_gecerli": "i1(ptr)",
                    "kdl_ondalik_bicimle": "ptr(ptr)", "kdl_yazdir_kesirli": "void(double)",
                    "kdl_os_rastgele": "i64()"}
    elif b.hedef in (XELF, AELF) and b.ad in ("merhaba", *elf.TAHLIYELI):
        beklenen = {"kdl_kesirli_metin_r": "ptr(ptr,double)"}
    for ad, tip in beklenen.items():
        if tanim.get(ad) != tip:
            sorun.add(f"{b.hedef}/{b.ad} {ad} beklenen {tip}, ölçülen {tanim.get(ad)}")
    istek = set()
    for ad, tip, kim in istekler(ir):
        if (ad, tip, kim) in istek:
            continue
        istek.add((ad, tip, kim))
        neden = ""
        if ad not in tanim:
            neden = "güçlü tanım yok"
        elif tip and tip != tanim[ad]:
            neden = f"çağrı imzası {tip} ≠ {tanim[ad]}"
        if neden:
            sorun.add(f"{b.hedef}/{b.ad} {cagiran(b, kim)} ({kim}) → {ad} {neden}")
    for ad in (bildirim.keys() | abi.keys()) & tanim.keys():
        for tip in {bildirim.get(ad), abi.get(ad)} - {None}:
            if tip != tanim[ad]:
                sorun.add(f"{b.hedef}/{b.ad} {cagiran(b, ad)} {ad} imza {tip} ≠ {tanim[ad]}")
    # Dışarıda kaydı kaldırılırsa istisna da biter. Tek bir bilinen tanı
    # dışındaki hiçbir eksik veya imza değişikliği bu sınamayı geçemez.
    eski = "ARM64/uart_echo test/ornekler/uart_echo.kem (main) → kdl_global_bolge_al güçlü tanım yok"
    if b.hedef == ARM and b.ad == "uart_echo" and re.search(
            r"^calistir_uart_echo_bare_metal\t.*rc 2", oku("test/olcum/kapi_disarida.tsv"), re.M):
        if eski not in sorun:
            raise ValueError("C131-002 yeniden ölçülmeli, beklenen eksik görünmedi")
        print("C131-002 takım dışı bilinen kırmızı", eski, flush=True)
        sorun.remove(eski)
    if sorun:
        raise ValueError("\n".join(sorted(sorun)))
    return len(istek)


def arac_istekleri(b, dizin, tanim, abi):
    # surec_elf.kemgu_arac_nesneleri iki ayrı KEMGU birimi bağlar. --gc-sections
    # yüzünden yalnız korunan girişlerden erişilebilen işlevleri izle.
    from dataclasses import replace
    mim = "aarch64" if b.hedef == AELF else "x86_64"
    dis = tanim.copy()
    for p in (elf.KEMGU_KESIR_ABI, elf.KEMGU_ONDALIK):
        dis.update(c_tanimlari(f"clang -target {mim}-unknown-none -ffreestanding -mgeneral-regs-only -c -o $@", str(p)))
    # Konuk derleyicisinin C köprüsü binary64 bitlerini genel yazmaçta taşır.
    for ad, c, kem in (("kdl_metin_kesirli", "i64(ptr)", "double(ptr)"),
                       ("kdl_kesirli_metin", "ptr(i64)", "ptr(double)"),
                       ("kdl_metin_kesirli_gecerli", "i32(ptr)", "i1(ptr)")):
        if dis.get(ad) != c:
            raise ValueError(f"{b.hedef} konuk C köprüsü {ad} {dis.get(ad)} ≠ {c}")
        dis[ad] = kem
    toplam = 0
    for p, kok, ek in ((elf.KEMGU_LEXER, "main", ""), (elf.KEMGU_SURUCU, "kemgu_denetim_main", oku(elf.KEMGU_DENETIM))):
        parca = replace(b, ad=p.stem, kaynak=oku(p)+ek, yollar=(str(p),), dis=dis)
        ir = parca.ir(dizin)
        gorev = {ad: govde for govde, ad in re.findall(r'^(define [^@\n]+@([^ (]+)\(.*?^})', ir, re.M | re.S)}
        bekleyen = [kok]
        gorulen = set()
        while bekleyen:
            ad = bekleyen.pop()
            if ad not in gorulen:
                gorulen.add(ad)
                bekleyen.extend(x for x in re.findall(r'@([^\s(),]+)', gorev[ad]) if x in gorev)
        toplam += denetle(parca, "\n".join(gorev[x] for x in sorted(gorulen)), abi)
    return toplam


def olc(b, dizin, abi):
    try:
        ir = b.ir(dizin)
    except ValueError as hata:
        # Silinen tanımı başka bir çıplak sarmal da çağırıyorsa T002 önce
        # gelir. İkinci geçiş yalnız tanı içindir, ilk hata asla yutulmaz.
        if "T002" in str(hata):
            from dataclasses import replace
            try:
                tani = replace(b, bayrak=b.bayrak + ["--tip-atla"]).ir(dizin)
                denetle(b, tani, abi)
            except ValueError as ayrinti:
                raise ValueError(f"{hata}\n{ayrinti}") from None
        raise
    toplam = denetle(b, ir, abi)
    if b.ad == "kemgu" and b.hedef in (AELF, XELF):
        toplam += arac_istekleri(b, dizin, tablolar(ir)[1], abi)
    return toplam


def kapi(tarif, dizin):
    abi, _ = sozlesme()
    birimler = [*temel(tarif, dizin, True), *ekler(tarif)]
    from collections import Counter
    sayi = Counter(b.hedef for b in birimler)
    if set(sayi) != set(HEDEFLER[1:]) or len({b.dosya_adi for b in birimler}) != len(birimler):
        raise ValueError(f"Eksik hedef veya çift birim {sayi}")
    with ThreadPoolExecutor(2) as havuz:
        gorevler = [havuz.submit(olc, b, dizin, abi) for b in birimler]
        try:
            toplam = sum(g.result() for g in gorevler)
        finally:
            for g in gorevler:
                g.cancel()
    print(f"HEDEF131 OK {dict(sayi)} · {len(birimler)} birim · {toplam} işlev/simge/imza")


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
            kapi(tarif, dizin)
    print(f"hedef131 {time.monotonic()-bas:.2f} s", file=sys.stderr)


if __name__ == "__main__":
    try:
        ana()
    except (ValueError, OSError) as hata:
        sys.exit(f"HEDEF131 HATA {hata}")
