"""Çekirdeğin ABI dallarını Türkçe alan sözlüğü ile birleştirip Markdown ile karşılaştır."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qemu"))
import surec_abi

DIZIN = Path(__file__).parent
BELGE = Path("belgeler/KEMGU_OS_Syscall_ABI.md")
ORTAK = "runtime/kem_gorev_cekirdek.kem"
ARM = "runtime/kem_gorev.kem"
C = "runtime/kdl_kesme.c"
ESKI = {
    5: ("eski_yaz", ORTAK), 7: ("eski_satir", ARM), 12: ("eski_spawn", ARM),
    17: ("eski_dosya_yaz", ORTAK), 18: ("eski_dosya_oku", ORTAK),
    24: ("eski_ag_yolla", C), 25: ("eski_ag_oku", C), 26: ("eski_satir_oku", ORTAK),
    27: ("eski_saat", C),
}


def oku(p):
    return Path(p).read_text(encoding="utf-8")


def sozluk(ad, boy):
    d = {}
    for satir in oku(DIZIN / ad).splitlines()[1:]:
        anahtar, *alan = satir.split("\t")
        if anahtar in d or len(alan) != boy:
            raise ValueError(f"Geçersiz ABI açıklaması: {satir}")
        d[anahtar] = alan
    return d


def sira():
    # Salt argüman sayma, iki yazmacın yer değiştirmesine kördür.
    sonuc = {}
    for p in ("runtime/kullanici/x86_64/kem_sis.kem",
              "runtime/mimari/x86_64/kullanici/kem_surec_abi.kem"):
        for (ad, args), govde in surec_abi.islevler(oku(p), r"^çıplak işlev sis_(\w+)\(([^)]*)\)"):
            m = re.search(r"\bsis_cagir\((\d+),\s*([^;\n]+)\);", govde)
            if m:
                adlar = re.findall(r"(\w+):\s*(?:metin|tam64)", args)
                iletilen = re.sub(r"sis_metin_adres\((\w+)\)", r"\1", m[2])
                if [a.strip() for a in iletilen.split(",")] != adlar + ["0"] * (3-len(adlar)):
                    raise ValueError(f"{ad}: argüman sırası veya dolgu farklı: {m[2]}")
                sonuc[ad] = ",".join(adlar)
    return sonuc


def eski(no, yol, dallar):
    s = re.sub(r"/\*.*?\*/|//[^\n]*", "", oku(yol), flags=re.S)
    m = re.search(rf"\bnum\s*==\s*{no}\s*\)?\s*\{{(.*?)^    \}}", s, re.M | re.S)
    if not m:
        raise ValueError(f"{no}: eski çağrı dalı bulunamadı")
    dallar[no] = [(yol, m[1])]
    return len(set(re.findall(r"\barg2?\b", m[1])))


def donusler(dallar, tablo, dizin):
    # Dağıtıcıdan dönen çağrıları iki adım izle. Birden çok hizmetin
    # paylaştığı işlevin başka dallarındaki dönüşler de aday olabilir.
    islev = {}
    for p in ("runtime/mimari/x86_64/kem_gorev_hw.kem",
              "runtime/mimari/x86_64/kem_surec_hw.kem",
              "test/ornekler/kem_os_x86_vfs_ortak.kem",
              "test/ornekler/kem_os_x86_kabuk.kem"):
        for m in re.finditer(r"^(?:(?:çıplak|genel) )*işlev (\w+)\([^\n]*?\{([^\n]*?\}$|.*?^\})", oku(p), re.M | re.S):
            islev[m[1]] = m[2]

    def donus(s, surum=False):
        govde = re.sub(r"//[^\n]*", "", s)
        if surum:
            return set(re.findall(r"\bsonuc\s*=\s*(\d+);", govde))
        return set(re.findall(r"\b(?:ver|return) +([^;\n]+);", govde))

    with (dizin / "donusler.tsv").open("w", encoding="utf-8") as f:
        f.write("no\tad\tdağıtıcı\tdoğrudan dönüşler\thizmetteki dönüş adayları\n")
        for no, ad, _, _, beklenen, _ in tablo:
            tum = set()
            for yol, dal in dallar[int(no)]:
                dogrudan = donus(dal, ad == "abi_surumu")
                aday = set()
                sirada = dogrudan
                for _ in range(2):
                    sonraki = set()
                    for ifade in sirada:
                        m = re.match(r"(\w+)\(", ifade)
                        if m and m[1] in islev:
                            sonraki.update(donus(islev[m[1]]))
                    sirada = sonraki - aday
                    aday.update(sonraki)
                tum.update(dogrudan | aday)
                f.write("\t".join([no, ad, yol, " / ".join(sorted(dogrudan)),
                                   " / ".join(sorted(aday))]) + "\n")
            if not tum or (beklenen.isdecimal() and beklenen not in tum):
                raise ValueError(f"{ad}: beklenen {beklenen}, dönüşler {sorted(tum)}")


def tablo(dallar):
    dagitim = surec_abi.dagitici(dallar)
    if dagitim != surec_abi.sarma():
        raise ValueError("Kullanıcı ve çekirdek ABI'si farklı")
    arm = surec_abi.arm_dosya()
    for no, imza in arm.items():
        if dagitim.get(no) != imza:
            raise ValueError(f"{no}: ARM ve x86 imzaları farklı")
    siralar = sira()
    aciklama = sozluk("cagri.tsv", 3)
    # Sürüm numarası iki dağıtıcıda da yalın sabit olarak dönüyor.
    x86, = re.findall(r"num == KX_SIS_ABI_SURUMU \{ sonuc=(\d+);", oku("runtime/mimari/x86_64/kem_gorev_hw.kem"))
    arm_donus = re.findall(r"num==40 \{ ver (\d+);", oku("runtime/mimari/arm64/kem_fd_hw.kem"))
    if set(arm_donus) != {x86}:
        raise ValueError("ABI sürümü mimarilerde farklı")
    aciklama["abi_surumu"][2] = x86
    for no, (ad, yol) in ESKI.items():
        if no in dagitim:
            raise ValueError(f"Eski çağrı ile çakışma: {no}")
        dagitim[no] = (ad, eski(no, yol, dallar))
    for no, (ad, adet) in sorted(dagitim.items()):
        imza, girdi, donus = aciklama.pop(ad)
        if imza != siralar.get(ad, ""):
            raise ValueError(f"{ad} parametreleri değişti: {siralar[ad]}")
        if no in ESKI:
            mimari = {ORTAK: "x86_64, arm64", ARM: "arm64", C: "arm64 C"}[ESKI[no][1]]
        else:
            mimari = "x86_64, arm64" if no in arm or no < 40 else "x86_64"
        yield [str(no), ad, str(adet), girdi, donus, mimari]
    if aciklama:
        raise ValueError(f"Karşılıksız çağrılar: {list(aciklama)}")


def hatalar():
    kodlar = {}
    for p in ("runtime/mimari/x86_64/kem_gorev_hw.kem", "runtime/mimari/x86_64/kem_surec_hw.kem",
              "test/ornekler/kem_os_vfs_ortak.kem"):
        for ad, no in re.findall(r"^sabit KX_HATA_(\w+): tam64 = (\d+);", oku(p), re.M):
            kodlar[ad] = "-" + no
    # Adlandırılmış sabiti olmayan doğrudan olumsuz dönüşler.
    ham = "\n".join(oku(p) for p in ("runtime/mimari/arm64/kem_surec_hw.kem",
        "runtime/mimari/arm64/kem_fd_hw.kem", "test/ornekler/kem_os_x86_vfs_ortak.kem",
        "test/ornekler/kem_os_x86_kabuk.kem", "runtime/mimari/x86_64/kem_surec_hw.kem"))
    for ad, (deger, anlam) in sozluk("hata.tsv", 2).items():
        if ad in kodlar:
            if deger:
                raise ValueError(f"{ad}: sayı çekirdekten okunmalı")
            deger = kodlar.pop(ad)
        elif not re.search(rf"\b(?:ver|sonuc: tam64=)\s+(?:0\s*)?-\s*{abs(int(deger))}\b", ham):
            raise ValueError(f"{ad}: {deger} dönüşü bulunamadı")
        yield [deger, ad, anlam]
    if kodlar:
        raise ValueError(f"Belgelenmeyen hata kodları: {kodlar}")


def denetle(metin, dizin):
    dallar = {}
    for ad, baslik, uret in [("cagri", "| No | Çağrı |", lambda: tablo(dallar)), ("hata", "| Değer | Ad |", hatalar)]:
        if metin.count(baslik) != 1:
            raise ValueError(f"{baslik} eksik veya yinelendi")
        satirlar = metin.split(baslik)[1].split("\n\n")[0].splitlines()[2:]
        gereken = list(uret())
        if ad == "cagri":
            donusler(dallar, gereken, dizin)
        (dizin / (ad + ".tsv")).write_text("".join("\t".join(s) + "\n" for s in gereken), encoding="utf-8")
        for n, (satir, alan) in enumerate(zip(satirlar, gereken, strict=True), 1):
            if not satir.startswith("| ") or not satir.endswith(" |") or [
                    s.strip() for s in satir[1:-1].split("|")] != alan:
                raise ValueError(f"ABI {ad} satırı {n}: {satir} beklenen {alan}")
        print(f"ABI {ad}: {len(gereken)} satır")
