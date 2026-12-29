#!/usr/bin/env python3
"""Bağımsız ARM64 ve x86_64 kullanıcı ELF derlemesi ve program başlığı denetimi."""

import argparse
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from calisma_dizini import calisma_dizini

KOK = Path(__file__).resolve().parents[2]
sys.path.extend((str(KOK / "test"), str(KOK / "tools/kapi")))
from cekirdek_modulleri import modul_ozeti  # noqa: E402
from kilitli import kilit_al  # noqa: E402

CODEGEN = "build/codegen.exe" if os.name == "nt" else "build/codegen"
PENCERE = 0x54200000
HEAP = 0x54600000
HEAP_SON = 0x54e00000
SAYFA = 4096
ORTAK = (
    "runtime/kem_heap.kem",
    "runtime/kem_dizi_genis.kem",
    "runtime/mimari/x86_64/kullanici/kem_metin_elf.kem",
    "runtime/kullanici/ortak/kem_sis.kem",
    "runtime/kullanici/x86_64/kem_kapi.kem",
    "runtime/kullanici/x86_64/kem_basla.kem",
    "runtime/mimari/x86_64/kullanici/kem_surec_abi.kem",
    "runtime/kullanici/ortak/kem_ag.kem",
    "runtime/kullanici/ortak/kem_basla.kem",
)
KEMGU_LEXER = Path("selfhost/lexer.kem")
KEMGU_SURUCU = Path("selfhost/codegen.kem")
KEMGU_DENETIM = Path("test/kullanici/kemgu_denetim.kem.in")
KEMGU_ARAC_RT = Path("runtime/mimari/x86_64/kullanici/kem_kullanici_arac.kem")
KEMGU_TUTAMAC_RT = Path("runtime/kullanici/ortak/kem_dosya_tutamac.kem")
BELLEK_RT = Path("runtime/kullanici/ortak/kem_dosya_bellek.kem")
TUTAMAC_DENEME = Path("test/kullanici/parcalar/dosya_tutamac.kem")
KEMGU_METIN_ABI = Path("test/kullanici/parcalar/kemgu_arac_metin.kem")
KEMGU_KESIR_ABI = Path("test/kullanici/kemgu_kesir_abi.c")
KEMGU_ONDALIK = Path("test/kullanici/kemgu_ondalik.c")
MASA_YARDIM = Path("boot/masa_yardim.dat")
KEMGU_ARAC_GIRDI = (KEMGU_LEXER, KEMGU_SURUCU, KEMGU_DENETIM, KEMGU_KESIR_ABI,
                   KEMGU_ONDALIK, Path("selfhost/konak.kem"))
# Durana dek çalışan hizmetler. Döngülerinin geçici metinleri --tahliye ile bırakılır, yoksa süreç yığını dolar (D-1203).
# Dosyalar'ın pencere ve panel döngüleri her dizin değişiminde adları ve glifleri yeniler.
# Dalga 151 ölçümünde saat ve oyunlar çizim başına, daha sayfa başına metin biriktirdi.
TAHLIYELI = {"sunucu", "dosyalar", "saat", "yilan", "kelime_avi", "daha"}
TAHLIYE = Path("runtime/kem_tahliye.kem")
METIN_ARACLARI = {"wc", "head", "tail", "sort", "uniq", "grep", "diff", "say", "kes", "cevir", "fark", "degistir", "alanla"}
# Aynı adlar ELF içinde kendi kullanıcı çalışma zamanından çözülebilir.
KULLANICI_SEMBOLLERI = {
    "_start", "__heap_start", "__heap_end", "memset", "memcpy", "memmove", "malloc", "free",
    "kullanici_main", "kem_heap_kur", "kem_panik", "kem_uart_bayt",
    "kdl_panik", "kdl_dizi_oob", "kdl_mimari_dizi_oob",
    "kdl_bolge_olustur", "kdl_bolge_ayir", "kdl_bolge_ayir_dene", "kdl_bolge_serbest", "kdl_global_bolge_al",
    "kdl_dizi_olustur", "kdl_dizi_ekle_tam", "kdl_dizi_al_tam", "kdl_dizi_yaz_tam",
    "kdl_dizi_boyut", "kdl_dizi_kapasite_ayarla", "kdl_metin_uzunluk", "kdl_metin_bayt",
    "kdl_metin_kes", "kdl_metin_kes_r",
    "kdl_metin_baytlari", "kdl_metin_baytlardan",   # [H0]
    "kdl_metin_baytlari_r", "kdl_metin_baytlardan_r",   # [D-986]
    "kdl_metin_esit", "kdl_arg_sayi", "kdl_arg_al", "kdl_dosya_oku", "kdl_dosya_oku_r",
    "kdl_dosya_parca_yaz", "kdl_dosya_parca_oku", "kdl_dosya_sil", "kdl_dosya_gecersiz",
    "kdl_dosya_ac", "kdl_dosya_bayt_oku", "kdl_dosya_boyut", "kdl_dosya_gecerli", "kdl_dosya_kapat",   # [D-1063]
    "kdl_yaz_karakter", "kdl_yaz_tam",
    "kdl_yaz_bayt", "kdl_yazdir_hata", "kdl_dosya_var_mi", "kdl_ondalik_bicimle",
    "kdl_metin_icerir", "kdl_metin_kesirli", "kdl_metin_kesirli_gecerli", "kdl_kesirli_metin",
    "kdl_metin_yer_degistir", "kdl_metin_tam", "kdl_metin_tam_gecerli", "kdl_metin_baslar",
    "kdl_metin_birlestir", "kdl_tam_metin", "kdl_kod_metin",
    # [D-842] metin yerleşiklerinin bölge parametreli gövdesi (_b) ve --tahliye varyantı (_r)
    "kdl_metin_birlestir_b", "kdl_tam_metin_b", "kdl_kod_metin_b",
    "kdl_metin_birlestir_r", "kdl_tam_metin_r", "kdl_kod_metin_r",
    "kdl_dizi_ekle_tam64", "kdl_dizi_al_tam64", "kdl_dizi_yaz_tam64",
    "kdl_dizi_ekle_ptr", "kdl_dizi_al_ptr", "kdl_dizi_yaz_ptr",
    "kdl_dizi_ekle_yapi", "kdl_dizi_al_yapi", "kdl_dizi_yaz_yapi",
}



def arac(ad):
    """[D-771] Araç yolunu PATH(EXT) ile çöz. Windows CreateProcess adında nokta olan programa
    `.exe` eklemez (`ld.lld` → WinError 2, CI); shutil.which PATHEXT'i uygular."""
    return shutil.which(ad) or ad

def cekirdek_sembolleri():
    yollar = [*Path("runtime/mimari/x86_64").glob("*.kem"),
              *Path("test/ornekler").glob("kem_os_x86*.kem"),
              Path("runtime/kem_gorev_cekirdek.kem")]
    adlar = set()
    for yol in yollar:
        adlar.update(re.findall(r"\bişlev\s+(\w+)\s*\(", yol.read_text(encoding="utf-8")))
    asm = Path("boot/start_x86_64.S").read_text(encoding="utf-8")
    adlar.update(re.findall(r"^\s*\.(?:global|weak)\s+(\w+)", asm, re.M))
    return adlar


def _baslik(elf, arm):
    veri = elf.read_bytes()
    if len(veri) < 64:
        raise ValueError("ELF başlığı eksik")
    imza, tur, mimari, _, giris, ph, _, _, eb, pb, adet, *_ = struct.unpack_from(
        "<16sHHIQQQIHHHHHH", veri
    )
    alt, heap = (0x54000000, 0x54100000) if giris == 0x54000000 else (PENCERE, HEAP)
    if (imza[:7], tur, mimari, giris, eb, pb) != (
        b"\x7fELF\x02\x01\x01", 2, 183 if arm else 62, alt, 64, 56
    ) or ph < eb or ph + pb * adet > len(veri):
        raise ValueError("ET_EXEC, makine, giriş veya başlık boyutu geçersiz")
    bolgeler = []
    giris_segmenti = False
    for i in range(adet):
        tip, bayrak, ofset, va, _, dosya_boyu, bellek_boyu, hiza = struct.unpack_from(
            "<IIQQQQQQ", veri, ph + i * pb
        )
        if tip != 1 or not bellek_boyu:
            continue
        son = (va + bellek_boyu + SAYFA - 1) // SAYFA * SAYFA
        if (bayrak not in (4, 5, 6) or not alt <= va < son <= heap
                or hiza != SAYFA or va % SAYFA or ofset % SAYFA
                or dosya_boyu > bellek_boyu or ofset + dosya_boyu > len(veri)
                or any(va < b and a < son for a, b in bolgeler)):
            raise ValueError("PT_LOAD izinleri, hizalama veya sınırları geçersiz")
        bolgeler.append((va, son))
        giris_segmenti |= bayrak == 5 and va <= giris < va + dosya_boyu
    if not giris_segmenti:
        raise ValueError("Giriş, dosyada yer alan R-X segmentinde bulunamadı")
    return len(veri), len(bolgeler)


def yuklemeyi_denetle(elf, arm=False):
    bilgi = _baslik(elf, arm)
    if subprocess.check_output([arac("llvm-nm"), "-u", elf], text=True).strip():
        raise ValueError("Kullanıcı ELF'inde çözümlenmemiş sembol var")
    return bilgi


def denetle(elf, arm=False):
    boy, adet = yuklemeyi_denetle(elf, arm)
    tanimli = subprocess.check_output(
        [arac("llvm-nm"), "--defined-only", elf], text=True
    )
    semboller = {satir.split()[-1] for satir in tanimli.splitlines() if satir.strip()}
    _semboller(semboller)
    _bildir(elf.name, arm, boy, adet)


def _semboller(semboller):
    cekirdek = cekirdek_sembolleri()
    tahliye = set(re.findall(r"işlev\s+(kdl_\w+)\(", TAHLIYE.read_text(encoding="utf-8")))
    yabanci = {s for s in semboller - KULLANICI_SEMBOLLERI - tahliye if s in cekirdek or s.startswith("kdl_")}
    if yabanci:
        raise ValueError(f"Kullanıcı ELF'inde dış semboller var: {sorted(yabanci)}")


def _bildir(ad, arm, boy, adet):
    print(f"✓ {ad}: ET_EXEC {'arm64' if arm else 'x86_64'}, {boy} bayt, {adet} PT_LOAD, çözümsüz veya çekirdek sembolü yok")


def _isabetleri_denetle(isabetler):
    # Soğuk derlemede önbelleğe kabul denetimi yine tek tek yapılır.
    # Sıcak yolda bütün ELF'ler aynı mimariyi ve aynı izinli sembol kümesini paylaşır.
    if not isabetler:
        return
    yollar = list(isabetler)
    bilgiler = [_baslik(yol, False) for yol in yollar]
    nm = [arac("llvm-nm"), "-A"]
    if subprocess.check_output([*nm, "-u", *yollar]).strip():
        raise ValueError("Kullanıcı ELF'inde çözümlenmemiş sembol var")
    tanimli = subprocess.check_output([*nm, "--defined-only", *yollar], text=True)
    satirlar = [s for s in tanimli.splitlines() if s.strip()]
    # -A satır başına girdi adını ekler. Bir girdiyi sessizce atlamak yok.
    gorulen = {Path(satir.rsplit(": ", 1)[0]) for satir in satirlar}
    if gorulen != set(yollar):
        raise ValueError("Toplu ELF sembol listesi eksik")
    _semboller({satir.split()[-1] for satir in satirlar})
    for yol, (boy, adet) in zip(yollar, bilgiler):
        print(isabetler[yol])
        _bildir("u.elf", False, boy, adet)
    isabetler.clear()


def toplu_derle(derleyici, kaynaklar, dizin):
    # Tekli yol gibi yalnız doğrulanmış ürünleri dışarı çıkar.
    with calisma_dizini(prefix="toplu-", dir=dizin, soket=False) as tmp:
        isabetler = {}
        urunler = []
        ortak = ortak_ozet(derleyici) if onbellek_acik() else None
        for kaynak in kaynaklar:
            hedef = Path(tmp) / (kaynak.stem + ".elf")
            if hedef in urunler:
                raise ValueError(f"Aynı ELF iki kez istendi: {hedef.name}")
            derle(derleyici, kaynak, hedef, _isabetler=isabetler, _ortak=ortak)
            urunler.append(hedef)
        _isabetleri_denetle(isabetler)
        for hedef in urunler:
            hedef.replace(dizin / hedef.name)


def ir_parcalari(w, derleyici, kaynak, birlesik, ortak, arm):
    from ir_calisma import hazirla
    with birlesik.open("ab") as f:
        for ad in ("ir_arm64.kem", "ir_x86_64.kem"):
            f.write(Path(kaynak).with_name(ad).read_bytes())
        f.write(hazirla(w, derleyici, ortak, arm, masa=arm))


# Aynı bayrakları anahtar ve gerçek komut paylaşır. Diğer sabit komutları
# (kemgu'nun C parçaları, objcopy ve IR düzeltmeleri) bu dosyanın özeti kapsar.
# Çekirdek tariflerinin BM_X86 ve BM_A64_EL0 kısıtları bağımsızdır.
def kullanici_bayraklari(arm):
    return ("-mgeneral-regs-only",)


IR_BAYRAKLARI = ("-ffreestanding", "-nostdlib", "-O2",
                 "-Wno-override-module", "-ffunction-sections", "-fdata-sections")
LD_BAYRAKLARI = ("--gc-sections", "-z", "max-page-size=4096")
BAGLAYICI = Path("linker/user-x86_64.ld")


def ortak_ozet(derleyici):
    # Toplu derlemede de yalnız bu çağrı boyunca paylaş. Bir sonraki tur
    # aynı yoldaki yeni ikiliyi mtime ve boy değişmese bile görür.
    ozet = hashlib.sha256()
    for yol in (Path(arac(derleyici)), Path("test/strip_defined_declares.awk"),
                Path(__file__), KOK / "test/cekirdek_modulleri.py"):
        ozet.update(hashlib.sha256(yol.read_bytes()).digest())
    for ad in ("clang", "ld.lld", "awk"):
        yol = Path(arac(ad)).resolve(strict=True)
        ozet.update(str(yol).encode("utf-8") + b"\0")
        ozet.update(hashlib.sha256(yol.read_bytes()).digest())
        if ad != "awk":
            ozet.update(hashlib.sha256(subprocess.check_output([arac(ad), "--version"])).digest())
    return ozet


def derleme_anahtari(birlesik, derleyici, baglayici, kaynak, eski, kemgu_araci=False,
                     *, arm=False, ortak=None):
    ozet = (ortak or ortak_ozet(derleyici)).copy()
    veri = birlesik.read_bytes()
    ozet.update(hashlib.sha256(veri).digest())
    ozet.update(hashlib.sha256(baglayici.read_bytes()).digest())
    ozet.update(modul_ozeti(birlesik).encode("ascii"))
    for alan in (kaynak.stem, str(eski), str(arm), str(kaynak.stem in TAHLIYELI),
                 *IR_BAYRAKLARI, *kullanici_bayraklari(arm), *LD_BAYRAKLARI):
        ozet.update(alan.encode("utf-8") + b"\0")
    if kaynak.stem == "ir_elf":
        for ad in ("rt.bin", "paket.o"):
            ozet.update(hashlib.sha256((birlesik.parent / ad).read_bytes()).digest())
    if b'.incbin "boot/masa_yardim.dat"' in veri:
        ozet.update(hashlib.sha256(MASA_YARDIM.read_bytes()).digest())
    if kemgu_araci:
        for yol in (*KEMGU_ARAC_GIRDI, Path(arac("llvm-objcopy"))):
            ozet.update(hashlib.sha256(yol.read_bytes()).digest())
            if yol.suffix == ".kem":
                ozet.update(modul_ozeti(yol).encode("ascii"))
    return ozet.hexdigest()


# Son kullanılanlar kalır. `--toplu` 75 program ister: sınır bundan küçükse sırayla isteyen kapı hiçbir kaydı
# bulamaz. 512 kayıt iki mimariyi ve birkaç kaynak sürümünü birlikte taşır.
KAYIT_SINIRI = 512
BAYT_SINIRI = 512 * 1024 * 1024


def buda(kok):
    kayitlar = [p for p in kok.glob("*.elf") if re.fullmatch(r"[0-9a-f]{64}", p.stem)
                and not p.is_symlink() and p.is_file()]
    toplam = 0
    for i, yol in enumerate(sorted(kayitlar, key=lambda p: p.stat().st_mtime_ns, reverse=True)):
        toplam += yol.stat().st_size
        if i >= KAYIT_SINIRI or toplam > BAYT_SINIRI:
            yol.with_suffix(".sha256").unlink(missing_ok=True)
            yol.unlink()


def atomik_yaz(yol, veri):
    ara = None
    try:
        with NamedTemporaryFile(dir=yol.parent, prefix=".yaz-", delete=False) as dosya:
            ara = Path(dosya.name)
            dosya.write(veri)
        ara.replace(yol)
    finally:
        if ara:
            ara.unlink(missing_ok=True)


def kayit_ozeti(kayit, veri):
    return hashlib.sha256(bytes.fromhex(kayit.stem) + veri).digest()


def derleme_kaydet(elf, kayit):
    veri = elf.read_bytes()
    # Budama yalnız bu kısa kilit altında çalışır. Derleyici çalışırken
    # diğer anahtarlar okunabilir. Son yayınlanan özet kaydı tamamlar.
    with kilit_al(kayit.parent / "depo.lock"):
        atomik_yaz(kayit, veri)
        atomik_yaz(kayit.with_suffix(".sha256"), kayit_ozeti(kayit, veri))
        buda(kayit.parent)


def derleme_oku(kayit, elf):
    with kilit_al(kayit.parent / "depo.lock"):
        try:
            if kayit.stat().st_size > BAYT_SINIRI:
                return False
            veri = kayit.read_bytes()
            if kayit.with_suffix(".sha256").read_bytes() != kayit_ozeti(kayit, veri):
                return False
        except FileNotFoundError:
            return False
        kayit.touch()
    elf.write_bytes(veri)
    return True


def onbellek_acik():
    return os.environ.get("KEMGU_ELF_ONBELLEK", os.environ.get("KEMGU_TAM_TAKIM")) == "1"


def derle(derleyici, kaynak, hedef, eski=False, *, arm=False, ssh_ulasim=None, ssh_kanal=None, ssh_terminal=None, ssh_sftp=None, ssh_kimlik=None, ssh_yon=None, tls=None, kemgu_arac_rt=KEMGU_ARAC_RT, _isabetler=None, _ortak=None):
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.unlink(missing_ok=True)
    with calisma_dizini(prefix="elf-", dir=hedef.parent, soket=False) as tmp:
        w = Path(tmp)
        birlesik, ham, ir, nesne, elf = (w / f"u.{uzanti}" for uzanti in ("kem", "ham.ll", "ll", "o", "elf"))
        ek = ("runtime/kullanici/ortak/kem_http.kem",) if Path(kaynak).stem in {"indir", "sunucu", "paket"} else ()
        if Path(kaynak).stem in {"guven", "tls", "tls_probe", "indir", "sunucu", "paket"}:
            ek += ("runtime/kullanici/ortak/kem_guven.kem",)
        if Path(kaynak).stem in {"tls", "tls_probe", "indir", "sunucu", "paket"}:
            ek += (tls or "runtime/kullanici/ortak/kem_tls.kem",)
        if Path(kaynak).stem in {"paket", "ssh_kex", "ssh", "ssh-anahtar", "tls", "tls_probe", "indir", "sunucu"}:
            ek += (Path("runtime/kullanici", "arm64" if arm else "x86_64", "kem_rastgele.kem"),)
        if Path(kaynak).stem == "paket":
            ek += ("stdlib/kripto/karma.kem",)
        if Path(kaynak).stem in {"ssh", "ssh_kex", "ssh-anahtar"}:
            ek += (ssh_ulasim or "runtime/kullanici/ortak/kem_ssh_ulasim.kem",
                   "runtime/kullanici/ortak/kem_ssh_konak.kem",
                   ssh_kimlik or "runtime/kullanici/ortak/kem_ssh_kimlik.kem")
        if Path(kaynak).stem == "ssh":
            ek += (ssh_kanal or "runtime/kullanici/ortak/kem_ssh_kanal.kem",
                   ssh_terminal or "test/kullanici/ssh_terminal.kem.in",
                   ssh_sftp or "runtime/kullanici/ortak/kem_ssh_sftp.kem",
                   ssh_yon or "runtime/kullanici/ortak/kem_ssh_yon.kem")
        if Path(kaynak).stem in TAHLIYELI:
            ek += (TAHLIYE,)
        # Dalga 173 koşucusu geçici kopyaya mt_ayir ve mt_iade ekler.
        # Hedef taraması aynı programı doğrudan kaynak yolundan derler.
        ham_deney = Path(kaynak).name == "is.kem" and Path(kaynak).resolve().parent == KOK / "tests" / "hizos173"
        if Path(kaynak).stem in METIN_ARACLARI or ham_deney:
            ek += ("runtime/kullanici/ortak/kem_metin_arac.kem",)
        if Path(kaynak).stem in {"diff", "fark"}:
            ek += ("runtime/mimari/x86_64/kullanici/kem_fark.kem",)
        kemgu_araci = Path(kaynak).stem == "kemgu"
        if kemgu_araci:
            ek += (KEMGU_TUTAMAC_RT, BELLEK_RT, kemgu_arac_rt, KEMGU_METIN_ABI)
        elif Path(kaynak).stem == "dosya_tutamac":
            ek += (KEMGU_TUTAMAC_RT, BELLEK_RT, kemgu_arac_rt, KEMGU_METIN_ABI, TUTAMAC_DENEME)
        else:
            ek += (KEMGU_TUTAMAC_RT, "runtime/kullanici/ortak/kem_dosya_parca.kem")
        ortak = tuple(p.replace("kullanici/x86_64/", "kullanici/arm64/") for p in ORTAK) if arm else ORTAK
        ek_asm = Path("runtime/kullanici", "arm64" if arm else "x86_64", "parcalar", Path(kaynak).name)
        if ek_asm.is_file():
            ek += (ek_asm,)
        birlesik.write_bytes(b"\n".join(Path(p).read_bytes() for p in (*ortak, *ek, kaynak)))
        if Path(kaynak).stem == "ir_elf":
            ir_parcalari(w, derleyici, Path(kaynak), birlesik, ortak, arm)
        linker = BAGLAYICI
        if arm and eski:
            raise ValueError("Bu eski ELF yolu yalnız x86 içindir")
        if eski:
            # Dalga 13'ün sabit giriş, heap ve argc adresleriyle bir ET_EXEC üret.
            kod = birlesik.read_text().replace("KUL_ARGC_ADRESI: tam64 = 1426059264", "KUL_ARGC_ADRESI: tam64 = 1411379200")
            birlesik.write_text(kod)
            ld = linker.read_text().replace("0x54200000", "0x54000000").replace("0x54600000", "0x54100000").replace("0x54e00000", "0x541ef000")
            linker = w / "eski.ld"
            linker.write_text(ld)
        if onbellek_acik():
            kok = Path(os.environ.get("KEMGU_ELF_ONBELLEK_KOK", "build/surec_elf_onbellek"))
            kok.mkdir(parents=True, exist_ok=True)
            anahtar = derleme_anahtari(birlesik, derleyici, linker, Path(kaynak), eski, kemgu_araci,
                                       arm=arm, ortak=_ortak)
            kayit = kok / (anahtar + ".elf")
            # Sabit sayıda kilit dosyası. Aynı anahtarı bekleyen ikinci iş
            # kilit açıldığında ilk işin doğrulanmış ürününü okur.
            with kilit_al(kok / (anahtar[:2] + ".lock")):
                if derleme_oku(kayit, elf):
                    mesaj = f"KULLANICI_ELF_ONBELLEK isabet {anahtar[:12]} ({derleyici})"
                    if _isabetler is None:
                        print(mesaj)
                        denetle(elf, arm)
                    else:
                        _isabetler[hedef] = mesaj
                else:
                    _isabetleri_denetle(_isabetler)
                    derlemeyi_yurut(derleyici, kaynak, birlesik, ham, ir, nesne, elf, linker, kemgu_araci, arm)
                    derleme_kaydet(elf, kayit)
                    print(f"KULLANICI_ELF_ONBELLEK derlendi {anahtar[:12]} ({derleyici})")
        else:
            derlemeyi_yurut(derleyici, kaynak, birlesik, ham, ir, nesne, elf, linker, kemgu_araci, arm)
        elf.replace(hedef)


def ir_nesne(ir, nesne, arm=False):
    subprocess.run([
        arac("clang"), "-target", "aarch64-unknown-none" if arm else "x86_64-unknown-none",
        *IR_BAYRAKLARI, *kullanici_bayraklari(arm), "-x", "ir", ir, "-c", "-o", nesne,
    ], check=True)


def kemgu_arac_nesneleri(derleyici, w, arm=False):
    mim = "arm64" if arm else "x86_64-none"
    denetim = w / "kemgu-denetim.kem"
    giris_kodu = KEMGU_DENETIM.read_bytes()
    if giris_kodu.count(b"@MIM@") != 2 or giris_kodu.count(b"@HEDEF@") != 2:
        raise ValueError("Konuk denetim şablonunda hedef yerleri değişti")
    hedef = b"aarch64-unknown-none-elf" if arm else b"x86_64-unknown-none-elf"
    giris_kodu = giris_kodu.replace(b"@MIM@", b"arm64" if arm else b"x86_64")
    giris_kodu = giris_kodu.replace(b"@HEDEF@", hedef)
    denetim.write_bytes(KEMGU_SURUCU.read_bytes() + giris_kodu)
    for ad, kaynak, giris in (("lexer", KEMGU_LEXER, "kemgu_lexer_main"),
                              ("denetim", denetim, "kemgu_denetim_main")):
        ir, nesne = w / f"{ad}.ll", w / f"{ad}.o"
        with ir.open("wb") as cikti:
            subprocess.run([derleyici, "--llvm", "--mimari", mim, kaynak],
                           stdout=cikti, check=True)
        ir_nesne(ir, nesne, arm)
        if ad == "lexer":
            subprocess.run([arac("llvm-objcopy"), "--redefine-sym", f"main={giris}", nesne], check=True)
        subprocess.run([arac("llvm-objcopy"), "--keep-global-symbol", giris, nesne], check=True)
        yield nesne
    for kaynak in (KEMGU_KESIR_ABI, KEMGU_ONDALIK):
        nesne = w / kaynak.with_suffix(".o").name
        subprocess.run([arac("clang"), "-target", "aarch64-unknown-none" if arm else "x86_64-unknown-none", "-ffreestanding",
                        *kullanici_bayraklari(arm), "-Wall", "-Wextra", "-Werror", "-O2",
                        "-ffunction-sections", "-fdata-sections", "-c", kaynak, "-o", nesne],
                       check=True)
        yield nesne


def derlemeyi_yurut(derleyici, kaynak, birlesik, ham, ir, nesne, elf, linker, kemgu_araci=False, arm=False):
    mim = "arm64" if arm else "x86_64-none"
    subprocess.run([derleyici, "--check", "--mimari", mim, birlesik], check=True)
    with ham.open("wb") as cikti:
        tahliye = ["--tahliye"] if Path(kaynak).stem in TAHLIYELI else []
        subprocess.run([derleyici, "--llvm", *tahliye, "--mimari", mim, birlesik], stdout=cikti, check=True)
    with ir.open("wb") as cikti:
        subprocess.run([arac("awk"), "-f", "test/strip_defined_declares.awk", ham], stdout=cikti, check=True)
    if not arm and Path(kaynak).stem in {"paket", "ssh_kex", "ssh", "ssh-anahtar", "tls", "tls_probe", "indir", "sunucu"}:
        # LFENCE genel yazmaçlarla çalışır. LLVM SSE2 içseli -mgeneral-regs-only
        # hedefinde seçilemez, aynı donanım çitini bu hedefte açıkça kodla.
        kod = ir.read_bytes().replace(b"call void @llvm.x86.sse2.lfence()",
                                      b'call void asm sideeffect "lfence", "~{memory}"()')
        ir.write_bytes(kod)
    ir_nesne(ir, nesne, arm)
    nesneler = [nesne]
    if Path(kaynak).stem == "ir_elf":
        nesneler.append(ir.parent / "paket.o")
    if kemgu_araci:
        nesneler.extend(kemgu_arac_nesneleri(derleyici, ir.parent, arm))
    subprocess.run([
        arac("ld.lld"), "-m", "aarch64linux" if arm else "elf_x86_64", *LD_BAYRAKLARI,
        "-T", linker, "-o", elf, *nesneler,
    ], check=True)
    denetle(elf, arm)


if __name__ == "__main__":
    ayr = argparse.ArgumentParser(description=__doc__)
    ayr.add_argument("elf", type=Path)
    ayr.add_argument("--arm", action="store_true")
    ayr.add_argument("--eski", action="store_true")
    ayr.add_argument("--kaynak", type=Path)
    ayr.add_argument("--toplu", nargs="+", type=Path)
    ayr.add_argument("--derleyici", default=CODEGEN)
    args = ayr.parse_args()
    try:
        if args.toplu:
            if args.kaynak or args.arm or args.eski:
                ayr.error("Toplu kip x86_64 kullanıcı dizini ve kaynakları alır")
            if os.name == "nt":
                # Windows'ta llvm-nm -A sürümleri sürücü harfini farklı basabiliyor.
                for kaynak in args.toplu:
                    derle(args.derleyici, kaynak, args.elf / (kaynak.stem + ".elf"))
            else:
                toplu_derle(args.derleyici, args.toplu, args.elf)
        elif args.kaynak:
            derle(args.derleyici, args.kaynak, args.elf, args.eski, arm=args.arm)
        else:
            denetle(args.elf, args.arm)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        ayr.exit(1, f"ELF denetimi: {e}\n")
