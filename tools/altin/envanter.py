"""H1(e) arşiv ölçümü. Linux, depo kökü, make KEMGU_TEK=1 build/kemgu öncesinde.

C dizgilerini ayrıştırmak yerine yalnız build altında derlenen kopyada, gerçek
lexer girdisini ve çalıştırılan her onayın adını yakala. Makrolar ve snprintf
ile kurulan kaynaklar da böylece sayılır. Üretim derleyicisine kanca konmaz.
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

TABLO = Path("docs/drivers/codex82_c_testleri.tsv")
IC = {
    "arena": "C arena ayırıcısı",
    "ast": "C düğüm kurucuları ve gösterimi",
    "bolge": "C bölge nesnesi ve birleşimi",
    "bolge_atama": "C düğümüne bağlı bölge sınıfı",
    "escape": "C kaçış tablosu ve gezinti durumu",
    "sembol": "C kapsam ve sembol nesnesi",
    "tip": "C TipBilgisi nesnesi",
    "json": "C JSON ağacı ve kodlayıcısı",
    "llvm_dogrula": "C doğrulayıcısına doğrudan ham IR veriliyor",
    "lsp": "C LSP oturum API’si, ayrı protokol sınaması gerekli",
    "bench": "C aşamasının süre ölçümü",
    "fuzz": "C ayrıştırıcı dayanıklılık döngüsü",
    "fuzz_advanced": "C aşamasının üretimli dayanıklılık döngüsü",
}
KOMUT = set("llvm simd_llvm snapshot otp_cli dizi_perf".split())
CALISMA = set("""bolge_kirpma dizi_uzat gorev_baslatma gorev_rt kdl_bolge
kdl_bolge_eszamanli panik runtime_link tahliye_dongu tahliye_uret
uart_16550 uart_pl011 uart_vtable yazdir_bare""".split())

KANCA = r"""
static char iz_kaynak[65536];
static void iz_al(const char *s) {
    if (snprintf(iz_kaynak, sizeof iz_kaynak, "%s", s) >= sizeof iz_kaynak) exit(2);
}
#define lexer_baslat(l,s,d) (iz_al(s), lexer_baslat(l,s,d))
static void iz_yaz(int satir, const char *islev, const char *ad, int basari) {
    if (!basari) exit(3);
    printf("\nIZ82\t%d\t%s\t%s\t", satir, islev, ad);
    for (unsigned char *p=(unsigned char *)iz_kaynak; *p; p++) printf("%02x", *p);
    puts("");
}
#define ONAY(ad,ok) do { int sonuc82=(ok); iz_yaz(__LINE__,__func__,ad,sonuc82); ONAY(ad,sonuc82); } while(0)
"""


def izle(dosya, dizin, nesneler):
    metin = dosya.read_text(encoding="utf-8")
    ad = dosya.stem[5:]
    if ad in ("bench", "fuzz", "fuzz_advanced"):
        for no, s in enumerate(metin.splitlines(), 1):
            m = re.search(r"= (bench_\w+|mod_\w_calistir|parser_calistir)\(", s)
            if m and m[1].startswith({"bench": "bench_", "fuzz": "parser_", "fuzz_advanced": "mod_"}[ad]):
                yield no, m[1], m[1].replace("_", " "), ""
        return
    onay = "onayla" if ad == "llvm_dogrula" else "test_sonuc"
    son = metin.index("\n}", metin.index("static void " + onay + "(")) + 2
    if ad == "lsp":
        imza = "static void mesaj_yaz(FILE *f, const char *govde) {"
        metin = metin.replace(imza, imza + r' printf("\nLSP82\t%s\n", govde);')
    kopya = dizin / dosya.name
    kopya.write_text('#include <stdlib.h>\n' + metin[:son] + KANCA.replace("ONAY", onay)
                      + '#line %d' % (metin.count("\n", 0, son) + 2) + metin[son:], encoding="utf-8")
    exe = dizin / dosya.stem
    subprocess.run(["gcc", "-std=c11", "-Isrc", kopya, *nesneler, "-o", exe], check=True)
    veri = subprocess.check_output([exe], timeout=30)
    iletiler = []
    onceki = 0
    sayi = 0
    for s in veri.splitlines():
        if s.startswith(b"LSP82\t"):
            iletiler.append(json.loads(s[6:]))
        if not s.startswith(b"IZ82\t"):
            continue
        _, no, islev, aciklama, kaynak = s.decode().split("\t")
        no = int(no)
        if islev in ("tek_token_test", "odunc_ornek", "ornek_dosya_test"):
            # Yardımcının içindeki ortak satır yerine her çağrının kendi konumu.
            for i, satir in enumerate(metin.splitlines(), 1):
                if satir.strip().startswith(islev + "(") and i > onceki:
                    yield i, islev, aciklama, bytes.fromhex(kaynak).decode()
                    break
            else:
                raise ValueError(aciklama)
            onceki = i
        else:
            girdi = json.dumps(iletiler, ensure_ascii=False) if ad == "lsp" else bytes.fromhex(kaynak).decode()
            yield no, islev, aciklama, girdi
            iletiler.clear()
        sayi += 1
    if not sayi:
        raise ValueError(dosya)


def tara(dizin):
    nesneler = [Path("build", p.stem + ".o") for p in sorted(Path("src").glob("*.c")) if p.stem != "ana"]
    for dosya in sorted(Path("test").glob("test_*.c")):
        ad = dosya.stem[5:]
        if ad in CALISMA | KOMUT:
            continue
        for no, islev, aciklama, kaynak in izle(dosya, dizin, nesneler):
            yield ad, no, islev, aciklama, kaynak


# Korpusun aynı davranışı yokladığı protokol örnekleri. Salt ad benzerliği
# (ör. ASCII rename ile Türkçe yeni ad) yeterli sayılmaz.
LSP = dict(zip((124, 163, 206, 247, 289, 333, 369, 409, 471, 521, 579, 717,
                891, 924, 967, 1023, 1111, 1136, 1190, 1242, 1298),
               """baslat ac_kapat tani_parse tani_tip duzelt hover_var tamamlama
               definition_var yapi varyant references_var references_yok hover_var
               definition_var references_var yapi tani_utf16 baslat anlamsal
               tum_belgeler tum_belgeler""".split()))


def baglananlar():
    tarif = Path("Makefile").read_text(encoding="utf-8").replace("\\\n", " ")
    return {m[1] for m in re.finditer(r"^\$\(BUILD\)/test_(\w+)\$\(EXE\): (.*)$", tarif, re.M)
            if "$(SRCDIR)/" in m[2] or "$(OBJS)" in m[2]}


def karsilik(kayit, korpus):
    ad, no, islev, aciklama, kaynak = kayit
    neden = IC.get(ad)
    kip = "--checkdump"
    if ad == "lexer" or (ad == "simd" and no == 106):
        kip = "--token"
    if ad == "parser":
        kip = "--ast"
    if ad == "lsp" and no in LSP:
        return "çalışma", f"test/lsp_korpus/{LSP[no]}.json", "calistir_lsp_kahin"
    if ad == "lsp":
        return "çalışma", "YOK", "--lsp"
    if ad == "wcet" and no in (397, 410, 423, 474, 483, 497, 510, 589):
        neden = "çevrim sayacı CLI çıktısında yok"
    if (ad == "escape" and no not in (373, 385, 399, 524, 551)
            or ad == "bolge_atama" and no in (245, 298, 331)):
        return "IR", "YOK", "bölge operandı"
    if neden:
        return "iç yapı", "YOK", "taşınmaz — " + neden
    if ad == "tip_kontrol" and no < 675:
        return "denetim", "YOK", "ifade_tipi için C kapsamı ve beklenen tür gerekli"
    # Gömülü programın --checkdump karşılığı token, ağaç veya IR kanıtı değildir.
    yol = korpus.get((kip, kaynak.strip()))
    if yol:
        sonuc = []
        for ikili in ("build/kemgu_c", "build/codegen"):
            p = subprocess.run([ikili, kip, yol], capture_output=True, timeout=15)
            if p.returncode not in (0, 1) or not p.stdout:
                raise ValueError((ikili, yol, p.returncode))
            sonuc.append((p.returncode, p.stdout))
        if sonuc[0] == sonuc[1]:
            return "denetim", yol.as_posix(), kip
        return "denetim", "YOK", "açık fark — " + yol.as_posix()
    return "denetim", "YOK", kip


def envanter(kayit):
    bagli = baglananlar()
    if bagli != {r[0] for r in kayit} or bagli | KOMUT | CALISMA != {
            p.stem[5:] for p in Path("test").glob("test_*.c")}:
        raise ValueError("C bağlama listesi değişti")
    subprocess.run(["python3", "-B", "tools/lsp/kos.py", "--derleyici", "build/codegen", "--self"], check=True)
    korpus = {}
    for kip, dizin in (("--checkdump", "gomulu"), ("--checkdump", "check"),
                       ("--ast", "parse"), ("--token", "lex")):
        for p in sorted(Path(f"test/{dizin}_korpus").glob("*.kem")):
            korpus[kip, p.read_text(encoding="utf-8").strip()] = p
    satirlar = ["dosya\tsatır\tad\tdavranış\ttür\tkarşılık\tnot"]
    with ThreadPoolExecutor(4) as h:
        for r, sonuc in zip(kayit, h.map(lambda r: karsilik(r, korpus), kayit)):
            ad, no, islev, aciklama, _ = r
            satirlar.append("\t".join([f"test/test_{ad}.c", str(no), islev,
                                       " ".join(aciklama.split()), *sonuc]))
    for ad in sorted(KOMUT | CALISMA):
        tur = "CLI / derlenmiş program" if ad in KOMUT else "çalışma zamanı / sürücü"
        satirlar.append(f"test/test_{ad}.c\t-\t-\t{tur}\tçalışma\tETKİLENMEZ\tsrc bağlamaz")
    return "\n".join(satirlar) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tablo", type=Path, default=TABLO)
    p.add_argument("--yaz", action="store_true")
    p.add_argument("--iz", type=Path, help="ölçülen girdileri de build altına yaz")
    a = p.parse_args()
    with TemporaryDirectory(dir="build") as d:
        kayit = sorted(tara(Path(d)))
    if a.iz:
        a.iz.write_text(json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    sonuc = envanter(kayit)
    if a.yaz:
        a.tablo.write_text(sonuc, encoding="utf-8")
    elif a.tablo.read_text(encoding="utf-8") != sonuc:
        raise SystemExit("Envanter farklı: " + str(a.tablo))
    print(f"Envanter: {len(kayit)} onay/ölçüm, {len(KOMUT | CALISMA)} bağımsız dosya")


if __name__ == "__main__":
    main()
