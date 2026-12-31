"""IR yapısı: imzalar, bölge sınıfları, sabit süre bariyerleri ve çekirdek birimlerinin değişmezleri."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
import shutil
from tempfile import TemporaryDirectory

from listeler import BIRIMLER, OS_PARCA, PARCALAR
from sonuc import derle, kos, ozet, yaz


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def liste(metin, ad):
    bulunan, = re.findall(r'^' + ad + r'="([^"]*)"', metin, re.M)
    return bulunan.replace("\\\n", " ")


def imzalar(ir):
    # Adlandırılmış düz yapıları aç. SSA adları dışarıda.
    tipler = dict(re.findall(r"^(%[\w.]+) = type (\{[^{}%]*\})", ir, re.M))
    sonuc = []
    for tur, ad in re.findall(r"^define (.+?) @([^ (]+)\(", ir, re.M):
        if not ad.strip('"').startswith("kdl."):
            tur = tur.removeprefix("internal ")   # [D-1603] bağlantı türü imza değildir
        sonuc.append(ad + ":" + re.sub(r"\s+", "", tipler.get(tur, tur)))
    if not sonuc or len(sonuc) != len(re.findall("^define ", ir, re.M)):
        raise ValueError("IR tanımı eksik")
    return sorted(sonuc)


def say(ir, desen):
    return len(re.findall(r"^.*(?:" + desen + r").*$", ir, re.M))


def bolge(ir):
    # bolge_operand: iki sıralı dizi. SSA numarası işlev dışına taşmaz.
    dizi, ortam = [], []
    for govde in re.split("^define ", ir, flags=re.M)[1:]:
        tanim = dict(re.findall(r"(%\w+) = call ptr @kdl_(global_bolge_al|bolge_olustur)\(", govde))
        for deger in re.findall(r"kdl_dizi_olustur\(ptr (%\w+)", govde):
            if deger.startswith("%rho"):
                dizi.append("C")
            elif deger in tanim:
                dizi.append("G" if tanim[deger] == "global_bolge_al" else "Y")
            else:
                raise ValueError(f"bilinmeyen dizi bölgesi {deger}")
        ortam.extend("H" if t == "malloc" else "B" for t in
                     re.findall(r"call ptr @(malloc|kdl_bolge_ayir)", govde))
    return {"dizi": "".join(dizi), "ortam": "".join(ortam)}


def yapi(ikili, yol, kip):
    if kip == "bariyer":
        x = derle(ikili, yol, "--mimari", "x86_64")
        if x is None:
            return "ret"
        arm = derle(ikili, yol, "--mimari", "arm64")
        if not arm:
            raise ValueError(f"{yol}: ARM64 bariyeri ölçülemedi")
        lf, cs, sizma = say(x, 'asm sideeffect "lfence"'), say(arm, "csdb"), say(arm, "lfence")
        if lf != cs or sizma:
            raise ValueError(f"{yol} lfence={lf} csdb={cs} sızma={sizma}")
        sonuc = {"lfence": lf, "csdb": cs, "arm_lfence": sizma}
        if yol.as_posix() == "test/cg_korpus/cg_sabitsure.kem":
            ir = derle(ikili, yol, "--mimari", "x86_64-none")
            if not ir or not lf or say(ir, 'asm sideeffect "lfence"') != lf:
                raise ValueError("çıplak hedefte bariyer eksik")
            with TemporaryDirectory(dir="build") as d:
                obj = Path(d, "bariyer.o")
                bayrak = ["clang", "-target", "x86_64-unknown-none", "-ffreestanding",
                          "-nostdlib", "-mgeneral-regs-only", "-O2", "-x", "ir", "-"]
                kos(*bayrak, "-c", "-o", obj, input=ir.encode("utf-8"))
                if shutil.which("llvm-objdump"):
                    asm = kos("llvm-objdump", "-d", obj).stdout
                else:
                    print("llvm-objdump yok, bariyerler clang -S çıktısında sayılıyor")
                    asm = kos(*bayrak, "-S", "-o", "-", input=ir.encode("utf-8")).stdout
                sonuc["makine_lfence"] = sum(b"lfence" in s for s in asm.splitlines())
                if sonuc["makine_lfence"] < lf:
                    raise ValueError("makine kodunda bariyer kaybı")
        return sonuc
    # Konaktan bağımsız ölçüm. Mimari etiketli asm kendi hedefinde ölçülür.
    etiket = set(re.findall(r"mimari:\s*(arm64|x86_64)", oku(yol)))
    hedef = next(iter(etiket)) if len(etiket) == 1 else "arm64"
    bayrak = ["--tip-atla"] if kip == "yapı" else []
    ir = derle(ikili, yol, *bayrak, "--mimari", hedef)
    if ir is None:
        return "ret"
    if kip == "bölge":
        return bolge(ir) if "kdl_dizi_olustur(ptr" in ir else "dizi yok"
    if not re.search("^define ", ir, re.M):
        return "tanım yok"
    return {"volatile": say(ir, "load volatile|store volatile"), "imza": imzalar(ir)}


def kucukler():
    for yol in sorted(Path("test/cg_korpus").glob("*.kem")):
        yield yol, "yapı"
        yield yol, "bölge"
    for yol in sorted(Path("test/perf").glob("*.kem")):
        yield yol, "bölge"
    for kok in ("test", "stdlib", "kütüphane"):
        for yol in sorted(Path(kok).rglob("*.kem")):
            if re.search(r"sabitsüre_olustur|ifşa\(", oku(yol)):
                yield yol, "bariyer"


def birimler():
    yield "os", OS_PARCA, "aarch64"
    for ad, yollar in BIRIMLER.items():
        yield ad, yollar, "aarch64"
    x86, = re.findall(r"cat (runtime/kem_heap\.kem.*kem_os_x86\.kem) > \$\(BUILD\)/kem_os_x86_comb.kem",
                      oku("Makefile"))
    yield "x86", x86.split(), "x86_64-none"
    uefi = oku("test/bm_x86_uefi_harness.sh")
    rt = liste(uefi, "RT").split()
    for ad in ("kabuk", "blok"):
        ek, = re.findall(r'^ kem_os_x86_' + ad + r'\.kem\) RT="\$RT (.*)" ;;$', uefi, re.M)
        tahliye = ["runtime/kem_tahliye.kem"] if ad == "kabuk" else []
        yield ad, rt + tahliye + ek.split() + [f"test/ornekler/kem_os_x86_{ad}.kem"], "x86_64-none"


def kapsam(ir):
    # ARM OS çekirdeğine tek başına derlenemeyen parçaların girdiklerini doğrula.
    islev = set(re.findall(r"^define [^@\n]*@(\w+)\(", ir, re.M))
    global_ad = set(re.findall(r"^@(\w+) = ", ir, re.M))
    ni = nk = 0
    for yol in PARCALAR:
        kaynak = oku(yol)
        i = set(re.findall(r"^\s*(?:(?:çıplak|genel|gerçekzamanlı)\s+)*işlev\s+([a-zA-Z_0-9]+)", kaynak, re.M))
        k = set(re.findall(r"^\s*küresel\s+değişken\s+([a-zA-Z_0-9]+)", kaynak, re.M))
        if i - islev or k - global_ad:
            raise ValueError(f"{yol} eksik {i-islev} {k-global_ad}")
        ni += len(i)
        nk += len(k)
    return [ni, nk]


def cekirdek(ikili, ad, yol, hedef):
    """Çekirdek kaynakları sık değişir: donuk özet yerine her koşumda geçerli olması gereken kurallar denetlenir."""
    ir = derle(ikili, yol, *(["--tahliye"] if ad == "kabuk" else []), "--mimari", hedef)
    if not ir:
        raise ValueError(f"{ad} derlenmedi")
    uclu, = re.findall('^target triple = "(.*)"', ir, re.M)
    if uclu != ("aarch64-unknown-none-elf" if hedef == "aarch64" else "x86_64-unknown-none-elf"):
        raise ValueError(f"{ad} hedef üçlüsü {uclu}")
    islev = len(imzalar(ir))
    if ad == "os":
        kapsam(ir)
    if ad in ("os", "x86", "kabuk", "blok"):
        olcum = {k: say(ir, d) for k, d in (("asm", "asm sideeffect"), ("volatile", "load volatile|store volatile"),
                                            ("inttoptr", "inttoptr"), ("noredzone", r"\)(?: noinline)? noredzone \{"))}
        # Kırmızı bölge yalnız çıplak x86'da, orada da her işlevde kapalıdır (D-704).
        if olcum["noredzone"] != (0 if ad == "os" else islev) or not (olcum["asm"] and olcum["volatile"]
                                                                       and olcum["inttoptr"]):
            raise ValueError(f"{ad} eksik IR: {olcum}, {islev} işlev")


def buyukler(a):
    sayi = 0
    with TemporaryDirectory(dir="build") as d:
        for ad, yollar, hedef in birimler():
            yol = Path(d, ad + ".kem")
            yol.write_bytes("".join(map(oku, yollar)).encode("utf-8"))
            if ad in ("kabuk", "blok"):
                kos(sys.executable, "test/x86_heap_bagla.py", yol)
            cekirdek(a.derleyici, ad, yol, hedef)
            sayi += 1
    print(f"Çekirdek birimleri: {sayi} derlendi, değişmezler sağlam")


def yapilar(a):
    def bir(girdi):
        yol, kip = girdi
        return [yol.as_posix(), ozet(yol.read_bytes()), kip, "-", "-", "-", yaz(yapi(a.derleyici, yol, kip))]
    buyukler(a)
    with ThreadPoolExecutor(a.isci) as h:
        return list(h.map(bir, kucukler()))
