"""Derleyicinin donuk sonuçları: tanılar, çalışan programların çıkışı ve çıktısı, IR yapısı.

İlk tablo iki bağımsız uygulamanın (C ve KEMGU) ortak sonucudur. Yenilemede her fark elle incelenir:
    python3 -B -X utf8 tools/altin/sonuc.py --derleyici build/codegen --yenile          # farkı göster
    python3 -B -X utf8 tools/altin/sonuc.py --derleyici build/codegen --yenile --onay   # yaz"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from difflib import unified_diff
from hashlib import sha256
from functools import cache
import json
import os
from pathlib import Path
import platform
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from listeler import BM_MUAF

TABLO = Path("test/altin/sonuc.tsv")
BASLIK = "dosya\tkaynak_sha256\tkip\tçıkış\tstdout_sha256\tilk_satırlar_veya_tanılar\tyapı"
ACIK = Path("test/gomulu_korpus/acik.tsv")
KONAK = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "x86_64"
X86 = {"cg_asm_cok_diyez", "cg_asm_sablon_yuzde", "cg_satirici_asm", "cg_asm_bayrak", "cg_satirici_asm_alan"}


def ozet(veri):
    return sha256(veri.replace(b"\r\n", b"\n")).hexdigest()


def yaz(deger):
    return json.dumps(deger, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def kos(*komut, basari=True, **kw):
    p = subprocess.run(komut, capture_output=True, stdin=None if "input" in kw else subprocess.DEVNULL, timeout=90, **kw)
    if basari and p.returncode:
        raise ValueError(f"{komut} rc={p.returncode}: {p.stderr[:300]!r}")
    return p


def derle(ikili, yol, *bayrak):
    p = kos(ikili, "--llvm", *bayrak, yol.as_posix(), basari=False)
    if p.returncode == 1 and p.stderr and (not p.stdout or b"codegen hatasi" in p.stderr):
        return None
    if p.returncode or b"target triple" not in p.stdout:
        raise ValueError(f"{yol} {ikili} {bayrak} rc={p.returncode}: {p.stderr[:240]!r}")
    return p.stdout.decode("utf-8").replace("\r\n", "\n")


def tani(ikili, yol):
    p = kos(ikili, "--checkdump", "--mimari", "arm64", yol.as_posix())
    d = p.stdout.decode("utf-8").splitlines()
    if d != ["OK"] and (not d or any(not re.fullmatch(r"[A-Z]+\d+[a-z]?\t\d+\t\d+", s) for s in d)):
        raise ValueError(f"{yol}: tanı okunamadı {p.stdout[:140]!r}")
    return [s.replace("\t", ":") for s in d]


def x86_kos(dizin, ll):
    # Konakta çalışmayan dört asm sınamasını mevcut PVH girişinden çağır.
    # isa-debug-exit düşük yedi biti taşır, bu örneklerde sonuç 0 veya 42.
    nesne, kopru, elf = (dizin / ad for ad in ("main.o", "don.o", "program.elf"))
    for kaynak, hedef in ((ll, nesne), ("tests/altin/x86.S", kopru)):
        kos("clang", "-target", "x86_64-unknown-none", "-mgeneral-regs-only",
            "-c", kaynak, "-o", hedef)
    kos("ld.lld", "--wrap=main", "-T", "linker/bare-metal-x86_64.ld",
        "build/bm_x86_start.o", kopru, nesne, "-o", elf)
    p = kos("qemu-system-x86_64", "-accel", "tcg", "-nodefaults", "-display", "none",
            "-no-reboot", "-nic", "none", "-kernel", elf, "-device",
            "isa-debug-exit,iobase=0xf4,iosize=4", basari=False)
    if p.returncode not in (1, 85) or p.stderr:
        raise ValueError(f"QEMU rc={p.returncode} {p.stderr[:140]!r}")
    return p.returncode >> 1, p.stdout


def program(yol, ir, yabanci):
    with TemporaryDirectory(dir="build") as d:
        dizin = Path(d)
        ll = dizin / "girdi.ll"
        ll.write_bytes(ir.encode("utf-8"))
        if yabanci:
            return x86_kos(dizin, ll)
        exe = dizin / "program.exe"
        p = kos("clang", "-x", "ir", ll, "-x", "none", "build/kdl_runtime.o",
                "-o", exe, basari=False)
        if p.returncode:
            if yol.stem in BM_MUAF and b"kdl_mmio_" in p.stderr:
                return "MMIO", b""
            if yol.stem == "05_yapi" and b"error:" in p.stderr:
                return "D-419", b""
            raise ValueError(f"{yol} bağlama: {p.stderr[:350]!r}")
        p = kos(exe.resolve(), cwd=dizin, basari=False)
        rc = p.returncode
        # POSIX çıkışın alt baytını verir, Windows 32 bitin tamamını (316; dar main'de üst bitler tanımsız). Çökme
        # kodları (NTSTATUS 0x8000xxxx, 0xC000xxxx) geniş main'de çökme olarak kalır.
        dar = re.search(r"^define i(1|8|16) @main\(", ir, re.M)
        if os.name == "nt" and rc != 127 and (dar or rc >> 16 not in (0x8000, 0xC000)):
            rc &= 0xFF
        # codegen_genis: iki bare-metal örnek konakta eşlenmemiş MMIO okur.
        if yol.stem in ("kem_mmio_ham", "kem_pointer") and rc == (
                0xC0000005 if os.name == "nt" else -signal.SIGSEGV):
            rc = "eşlenmemiş-MMIO"
        elif (os.name == "nt" and rc in (127, 0xC0000409)) or (os.name != "nt" and rc == -signal.SIGABRT):
            # Yeni UCRT'de abort() 127 yerine hızlı düşüş (0xC0000409) verir.
            rc = "abort"
        elif rc < 0 or rc > 255:
            raise ValueError(f"{yol} beklenmeyen çıkış {rc}: {p.stderr[:150]!r}")
        return rc, p.stdout.replace(b"\r\n", b"\n")


def kaynaklar():
    for dizin in ("test/check_korpus", "test/gomulu_korpus", "test/moduller",
                  "test/cg_korpus", "test/ornekler", "stdlib/temel"):
        yollar = sorted(Path(dizin).rglob("*.kem") if dizin in ("test/moduller", "test/check_korpus", "test/gomulu_korpus", "test/cg_korpus")
                        else Path(dizin).glob("*.kem"))
        if not yollar:
            raise ValueError(f"Boş korpus {dizin}")
        for yol in yollar:
            if dizin in ("test/ornekler", "stdlib/temel") and not re.search(r"^(?!\s*//).*işlev main\(\)", yol.read_text(encoding="utf-8"), re.M):
                continue
            yield yol


@cache
def konak_uclusu():
    metin = Path("selfhost/konak.kem").read_text(encoding="utf-8")
    uclu, = re.findall(r'konak_triple\(\).*?ver "([^"]+)"', metin)
    return uclu


def olc(ikili, yol):
    dizin = yol.parts[1]
    if dizin in ("check_korpus", "gomulu_korpus"):
        return ["tanı", "-", "-", yaz(tani(ikili, yol)), "-"]
    metin = yol.read_text(encoding="utf-8")
    if dizin == "moduller" and ("işlev main()" not in metin or len(yol.parts) > 3):
        return ["modül", "-", "-", yaz(tani(ikili, yol)), "-"]
    cg = dizin == "cg_korpus"
    etiket = set(re.findall(r"mimari:\s*(arm64|x86_64)", metin)) if cg else set()
    hedef = next(iter(etiket)) if len(etiket) == 1 else KONAK
    bayrak = ["--tip-atla"] if cg else []
    if hedef != KONAK:
        bayrak += ["--mimari", hedef]
    ir = derle(ikili, yol, *bayrak)
    red = yol.stem.startswith("cg_red_")
    if cg and (ir is None) != red:
        raise ValueError(f"{yol} beklenmeyen kabul/ret")
    if ir is None:
        tanilar = yaz(tani(ikili, yol)) if dizin == "moduller" else "-"
        return ["ret", "1", "-", tanilar, "-"]
    if yol.stem.startswith("cgmodul_"):
        if "@main(" in ir:
            raise ValueError(f"{yol}: artık program")
        return ["modül", "-", "-", yaz(tani(ikili, yol)), "-"]
    if hedef != KONAK and hedef == "arm64":
        # codegen_diff gibi konak ikizini çalıştır. Öbürünün IR'ını da doğrula.
        kos("clang", "-target", "aarch64-unknown-none", "-x", "ir", "-c", "-",
            "-o", os.devnull, input=ir.encode("utf-8"))
        print(f"{yol}: yabancı asm, yalnız nesne ölçüldü")
        return ["yabancı", "-", "-", "-", "-"]
    if hedef != KONAK and yol.stem not in X86:
        raise ValueError(f"Yeni çapraz örnek {yol}")
    yapi = "-"
    if dizin == "moduller":
        uclu, = re.findall('^target triple = "(.*)"', ir, re.M)
        if uclu != konak_uclusu():
            raise ValueError(f"{yol} beklenmeyen hedef üçlüsü {uclu}")
        # `kdl.` derleyicinin kendi iç yardımcılarıdır (dizi erişimi, metin sayacı), modül öneki değil.
        onek = sorted(set(re.findall(r'^define [^@\n]+@"?([^.(\n"]+)\.[^(]+\(', ir, re.M)) - {"kdl"})
        yapi = yaz({"önek": onek, "tanı": tani(ikili, yol)})
    rc, cikti = program(yol, ir, hedef != KONAK)
    ilk = cikti.decode("utf-8", errors="replace").split("\n")[:3] if cikti else []
    return ["çalışma", str(rc), ozet(cikti), yaz([s[:120] for s in ilk]), yapi]


def aciklar():
    sonuc = {s.split("\t")[0]: s.split(" S=")[-1].rstrip(";").split(";")
            for s in ACIK.read_text(encoding="utf-8").splitlines() if s and not s.startswith("#")}


    # Eski listenin bazı ölçüm notları güncel tanı dizisini kısaltıyor.
    for satir in Path("test/c_mirasi/beklenti.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        _, dosya, _, _, _, fark = satir.split("\t")
        if fark != "-" and Path(dosya).name in sonuc:
            sonuc[Path(dosya).name] = json.loads(fark)
    return sonuc


def sonuclar(a):
    acik = aciklar()

    def bir(yol):
        satir = olc(a.derleyici, yol)
        if yol.parent.name == "gomulu_korpus" and yol.name in acik:
            if json.loads(satir[3]) != acik[yol.name]:
                raise ValueError(f"{yol} açık listesi bayat {satir[3]}")
            return None
        return [yol.as_posix(), ozet(yol.read_bytes()), *satir]

    def dene(yol):
        try:
            return bir(yol), None
        except (ValueError, OSError, subprocess.TimeoutExpired) as hata:
            return None, str(hata)

    with ThreadPoolExecutor(a.isci) as h:
        hepsi = list(h.map(dene, kaynaklar()))
    hatalar = [h for _, h in hepsi if h]   # ilkinde durma: uzak koşucuda her tur pahalı
    if hatalar:
        raise ValueError(f"{len(hatalar)} program ölçülemedi:\n" + "\n".join(hatalar))
    return [s for s, _ in hepsi if s]


def metin(veri):
    # Her dosyanın ilk satırında tam karma kalır. Aynı dosyanın diğer
    # kiplerinde = yalnız aynı karmayı, boş yalnız sıfır baytlık stdout'u gösterir.
    satirlar = [BASLIK]
    onceki = None
    bos = ozet(b"")
    for yol, kod, kip, rc, stdout, ilk, yapi in sorted(veri):
        kaynak = "=" if (yol, kod) == onceki else kod
        onceki = (yol, kod)
        cikti = "boş" if stdout == bos else stdout
        satirlar.append("\t".join((yol, kaynak, kip, rc, cikti, ilk, yapi)))
    return "\n".join(satirlar) + "\n"


def karsilastir(eski, yeni, tablo):
    fark = list(unified_diff(eski.splitlines(), yeni.splitlines(),
                             fromfile=str(tablo), tofile="ölçülen", lineterm="", n=0))
    if fark:
        print("\n".join(fark))
    return bool(fark)


def onden_denetle(eski, a):
    # Yeni/değişmiş bir girdiyi derlemeden önce dur.
    from yapi import kucukler
    acik = aciklar()
    ana = set(kaynaklar())
    dis = {ACIK.parent / ad for ad in acik}
    if not dis <= ana:
        raise ValueError(f"silinen açık kaynak, tazele: {dis-ana}")
    beklenen = {(p.as_posix(), "ana") for p in ana - dis}
    beklenen.update((p.as_posix(), k) for p, k in kucukler())
    gorulen = set()
    if not eski.startswith(BASLIK + "\n"):
        raise ValueError("tablo eksik, tazele")
    onceki_yol = None
    for s in eski.splitlines()[1:]:
        yol, kod, kip, rc, stdout, ilk, yapi = s.split("\t")
        if kod == "=":
            if yol != onceki_yol:
                raise ValueError(f"{yol} ilk kaynak karması eksik, tazele")
        elif not Path(yol).is_file() or ozet(Path(yol).read_bytes()) != kod:
            raise ValueError(f"{yol} silindi veya değişti, tazele")
        onceki_yol = yol
        anahtar = (yol, kip if kip in ("yapı", "bölge", "bariyer") else "ana")
        if anahtar in gorulen:
            raise ValueError(f"çift kayıt {anahtar}")
        gorulen.add(anahtar)
    if gorulen != beklenen:
        raise ValueError(f"dosya kümesi değişti, tazele: {sorted(gorulen ^ beklenen)[:10]}")


def calistir(a):
    basla = monotonic()
    eski = a.tablo.read_text(encoding="utf-8") if a.tablo.exists() else ""
    liste = a.tablo.with_name(a.tablo.stem + "_acik_kaynak.tsv")
    once = liste.read_text(encoding="utf-8") if liste.exists() else ""
    acik = "dosya\tkaynak_sha256\n" + "".join(
        f"{ad}\t{ozet((ACIK.parent / ad).read_bytes())}\n" for ad in sorted(aciklar()))
    if not a.yenile and once != acik:
        raise ValueError("açık kaynak listesi değişti, tazele")
    if a.onay and not a.yenile:
        raise ValueError("--onay yalnız --yenile ile kullanılır")
    from yapi import yapilar
    if not a.yenile:
        onden_denetle(eski, a)
    veri = sonuclar(a) + yapilar(a)
    if not a.yenile:
        # x86 konakta yalnız ARM ikizinin yürütme satırı dışarıda.
        yabanci = {s[0] for s in veri if s[2] == "yabancı"}
        veri = [s for s in veri if s[2] != "yabancı"]
        eski = "\n".join(s for s in eski.splitlines()
                         if not (s.split("\t")[0] in yabanci and s.split("\t")[2] == "çalışma")) + "\n"
    elif any(s[2] == "yabancı" for s in veri):
        raise ValueError("Yenileme için ARM64 konak ve x86 QEMU gerekli")
    yeni = metin(veri)
    print(f"Altın {len(veri)} satır {dict(Counter(v[2] for v in veri))} {monotonic()-basla:.2f} sn")
    fark = karsilastir(eski, yeni, a.tablo)
    if karsilastir(once, acik, liste) or fark:
        if not a.yenile:
            raise ValueError("Sonuç veya kaynak değişti, incele ve tazele")
        if not a.onay:
            raise ValueError("Yazılmadı. Farkı inceledikten sonra --yenile --onay kullanın")
        a.tablo.write_bytes(yeni.encode("utf-8"))
        liste.write_bytes(acik.encode("utf-8"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derleyici", required=True)
    p.add_argument("--tablo", type=Path, default=TABLO)
    p.add_argument("--yenile", action="store_true")
    p.add_argument("--onay", action="store_true")
    p.add_argument("--isci", type=int, default=4)
    try:
        calistir(p.parse_args())
    except (ValueError, OSError, subprocess.TimeoutExpired) as hata:
        sys.exit(str(hata))
