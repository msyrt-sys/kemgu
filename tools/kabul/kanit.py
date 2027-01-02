"""Kapı çalıştırmadan zaman kayıtlarını ve gerçek tarif çıktılarını oku."""
from dataclasses import dataclass
from datetime import date, datetime, timezone
import json
import lzma
import math
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from atlama import atlamalar

UST = re.compile(r"commit=([0-9a-f]{7,40}) tarih=(\d{4}-\d\d-\d\d)")
KAPI = re.compile(r"KAPI (calistir_\w+|dalga\d+-[\w-]+) rc=(\d+)")
# Yeşil kapı da "kırmızı", "hata[T001]", "atlandi 235" yazar. Karar sözcükten değil, yalnız makinenin yazdığı
# işaretten çıkar: çıkış kodu (Kanit.kod), make'in durma satırı ve raporların 🔴 işareti.
KIRMIZI = re.compile(r"^.*🔴.*|^\S*make(?:\.exe)?(?:\[\d+\])?: \*\*\* .*", re.M)


@dataclass(frozen=True)
class Kanit:
    tarih: str
    commit: str
    kaynak: str
    gunluk: str
    kod: int


def oku(yol):
    return yol.read_text(encoding="utf-8")


def kimlik(satir):
    m = UST.fullmatch(satir)
    if not m or date.fromisoformat(m[2]) > date.today():
        raise ValueError(f"Geçersiz kanıt başlığı {satir!r}")
    return m[2], m[1]


def takim(yol):
    """KAPI satırı arkadan gelen günlüğün kapsamını belirler."""
    satirlar = oku(yol).splitlines()
    if not satirlar:
        raise ValueError(f"Boş takım çıktısı {yol}")
    tarih, commit = kimlik(satirlar[0])
    sonuc = {}
    bas = 1
    while bas < len(satirlar):
        m = KAPI.fullmatch(satirlar[bas])
        if not m or m[1] in sonuc:
            raise ValueError(f"{yol}:{bas+1} eksik veya yinelenen kapı")
        son = bas + 1
        while son < len(satirlar) and not satirlar[son].startswith(("KAPI ", "commit=")):
            son += 1
        sonuc[m[1]] = Kanit(tarih, commit, yol.name, "\n".join(satirlar[bas+1:son]), int(m[2]))
        bas = son
    if not sonuc:
        raise ValueError(f"Kapısız takım çıktısı {yol}")
    return sonuc


def zaman(yol, kapilar, ortak=None):
    """Tek tarif birden fazla satır verebilir. Bir tanesinin hatası yeter."""
    kayit = {}
    for no, satir in enumerate(oku(yol).splitlines(), 1):
        if not satir:
            continue
        alan = satir.split("\t")
        if len(alan) not in (4, 5) or (len(alan) == 5 and alan[-1] not in
                                       {"x86-qemu", "arm-qemu", "derleyici", "diger"}):
            raise ValueError(f"{yol}:{no} bozuk zaman kaydı")
        ad, bas, son, kod = alan[:4]
        bas, son, kod = float(bas), float(son), int(kod)
        if not ad or not (0 < bas <= son and math.isfinite(son)) or not 0 <= kod <= 255:
            raise ValueError(f"{yol}:{no} bozuk zaman veya çıkış kodu")
        if ad in kapilar:
            once, hata = kayit.get(ad, (bas, 0))
            kayit[ad] = min(bas, once), hata or kod
    sonuc = {}
    ortak_metin = oku(ortak) if ortak else ""
    for ad, (bas, kod) in kayit.items():
        tarih = str(datetime.fromtimestamp(bas, timezone.utc).date())
        dosyalar = [p for d in ("kapilar", "gunlukler", ".")
                    if (p := yol.parent / d / f"{ad}.log").is_file()]
        if len(dosyalar) > 1:
            raise ValueError(f"Çakışan günlükler {ad}")
        commit, metin, kaynak = "", "", yol.name
        if dosyalar or ortak:
            log = dosyalar[0] if dosyalar else ortak
            kaynak += " + " + log.name
            ilk, _, metin = (oku(log) if dosyalar else ortak_metin).partition("\n")
            if UST.fullmatch(ilk):
                gun, commit = kimlik(ilk)
                if gun != tarih:
                    raise ValueError(f"{ad} zaman ve günlük tarihleri farklı (UTC)")
            else:
                metin = ilk + "\n" + metin
        sonuc[ad] = Kanit(tarih, commit, kaynak, metin, kod)
    return sonuc


def otomatik(yol, kapilar):
    if yol.suffix == ".tsv":
        ortak = yol.with_name("make.log")
        return zaman(yol, kapilar, ortak if ortak.is_file() else None)
    # Ham make çıktısı kapı sınırlarını ve rc değerlerini taşımaz.
    # Aynı dizindeki zaman kaydını kullan. Ortak günlükteki hata herkesi etkiler.
    with yol.open(encoding="utf-8") as f:
        f.readline()
        ikinci = f.readline()
    if ikinci.startswith("KAPI "):
        return takim(yol)
    iz = yol.with_name("zaman.tsv")
    if not iz.is_file():
        iz = yol.with_name("zaman.ham.tsv")
    if not iz.is_file():
        raise ValueError("Ham takım günlüğünün yanında zaman.tsv veya zaman.ham.tsv gerekli")
    return zaman(iz, kapilar, yol)


def hata(k):
    if k.kod:
        return f"çıkış kodu {k.kod}"
    if not k.gunluk.strip():
        return "kapı günlüğü yok"
    if m := KIRMIZI.search(k.gunluk):
        return f"günlükte kırmızı · {m[0].strip()}"
    if atlanan := atlamalar(k.gunluk):
        return f"{len(atlanan)} atlama · {atlanan[0]}"
    if not k.commit:
        return "ölçüm commit’i yok"
    return ""


def satir(ad):
    return len(oku(KOK / ad).splitlines()) - 1


def sayac(desen, metin):
    eslesme = re.findall(desen, metin, re.M)
    return eslesme[0] if len(eslesme) == 1 else None


def sozcuk_sayisi(metin):
    return sayac(r"^=== anahtar kelime kapısı: (\d+) sözcüğün tamamı gramerde geçiyor ===$", metin)


def dogrula(m, metin):
    """Her kapının başarı imzasını kendi çıktısından al. Sayıyı kaynağa bağla."""
    ad = m["kapi"].removeprefix("calistir_")
    if ad == "derleme_olcum":
        if "DERLEME OK build/derleme_olcum.json" not in metin.splitlines():
            return False
        sinir = float(m["esik"].split("≤ ")[1].split()[0].replace(",", "."))
        if "MB" in m["esik"]:
            kb = sayac(r"^kabuk --llvm rss_kib (\d+) \(tohum \d+\)$", metin)
            return kb and 0 < int(kb)*1024 <= sinir*1_000_000
        for kip in ("llvm", "check"):
            x = sayac(rf"^ölçek --{kip} 20000/5000: ([0-9]+\.[0-9]+) \(tavan ([0-9.]+); .+\)$", metin)
            if not x or not 0 < float(x[0]) <= float(x[1]) <= sinir:
                return False
        return True
    if ad == "anahtar_kelime_kapisi":
        n = sozcuk_sayisi(metin)
        dizin = oku(KOK / "belgeler/dil/anahtar.md")
        kayit = len(re.findall(r"^\| \S+ \| [A-Z_]+ \|$", dizin, re.M))
        return n == m["esik"].removeprefix("= ") == str(kayit)
    if ad == "dil_tanimi":
        belge = oku(KOK / "belgeler/dil/KEMGU_Dil_Tanimi_1.0.md")
        kurallar = len(re.findall(r"^### DT-", belge, re.M))
        sayi = len(re.findall(r"^<!-- (?:kos cikis=|ret )", belge, re.M))
        return (kurallar > 0 and sayi >= 2*kurallar and
                sayac(r"^Dil tanımı geçti\. (\d+) kural, (\d+) doğrulama\.$", metin)
                == (str(kurallar), str(sayi)) and
                sayac(r"^Kural korpusu geçti\. [1-9]\d* çift, [1-9]\d* tam hüküm\.$", metin))
    if ad == "garanti":
        tablo = oku(KOK / "test/garanti/beklenen.tsv").splitlines()
        a, b, c = (sum(s.startswith(x+"\t") for s in tablo) for x in ("ihlal", "modul", "gecerli"))
        return (min(a, b, c) > 0 and not any(s.endswith("\tACIK") for s in tablo)
                and sayac(rf"^GARANTI OK: {a+b+c} program \({a} ihlal, {b} modul, {c} gecerli\), "
                          r"[1-9]\d* sargili, 0 bilinen acik, 0 hata$", metin))
    if ad == "bozma_taramasi":
        with lzma.open(KOK / "test/altin/bozma.jsonl.xz") as f:
            n = sum(1 for _ in f)
        return (n and sayac(r"^bozma taraması: (\d+) program: .+$", metin) == str(n)
                and "listede olmayan sapma yok" in metin)
    if ad == "cli_kahin":
        n = len(json.loads(oku(KOK / "test/cli_korpus/senaryo.json")))
        return n and sayac(r"^CLI (\d+) senaryo, 0 hata$", metin) == str(n)
    if ad == "lsp_kahin":
        n = len(list((KOK / "test/lsp_korpus").rglob("*.json")))
        return n and sayac(r"^LSP (\d+)/(\d+)$", metin) == (str(n), str(n))
    tablolar = {
        "rt_kahin": ("test/rt_korpus/beklenen.tsv", r"RT beklenen\.tsv (\d+) satır GEÇTİ"),
        "altin_cikti": ("test/altin/cikti.tsv", r"=== sabit çıktı özeti: (\d+) satır, 0 fark ==="),
        "altin_sonuc": ("test/altin/sonuc.tsv", r"Altın (\d+) satır .+ sn"),
        "c_mirasi": ("test/c_mirasi/beklenti.tsv", r"Miras .+: (\d+) sınama .+ kayıtlı tanı farkı"),
    }
    if ad in tablolar:
        yol, desen = tablolar[ad]
        n = satir(yol)
        return n > 0 and sayac("^"+desen+"$", metin) == str(n)
    desenler = {
        "tohum_prova": (r"Sabit nokta GEÇTİ: src yok, .+", r"Depo tohumları GEÇTİ: .+"),
        "codegen_bootstrap": (r"=== kendini derleme sabit noktası: [1-9]\d* IR satırı birebir, .+ ===",),
        "e4k_bellek": (r"E4K OK codegen yerel_buyume ana bölge [0-2] blok", r"E4K OK codegen cagri_sonucu ana bölge [0-2] blok",),
        "bm_x86_kabuk_tahliye": (r"Tahliye: 150 turda (?:[2-9]|[1-9]\d+), kabuk heap .+",),
        "arm_kabuk_tahliye": (r"ARM kabuk tahliye GEÇTİ",),
        "masa_kabul120": (r"1 vCPU 800x600 .+ iç=USB=0 .+", r"6 vCPU 1024x768 .+ iç=USB=0 .+",
                          r"M120 OK [0-9.]+ sn"),
        "kurulum": (r"Temiz klon .+: tohum → ilk.kem → 42, 21 ve LSP", r"Kurulum paketleri CI ve CLAUDE.md ile eşit"),
        "kurulum_qemu": (r"ARM64 kemgu> merhaba", r"x86_64 USB KABUK_HAZIR merhaba",
                         r"PXE KABUK_HAZIR, MASAUSTU HAZIR \d+x\d+"),
        "kitap": (r"Kitap geçti: [1-9]\d* koşum, [1-9]\d* ret, \d+ parça",),
        "kilavuz": (r"QEMU kılavuz: [1-9]\d* komut ve çıktı eşit",),
        "belge_baglari": (r"Belge envanteri: [1-9]\d* belge, .+",),
        "belge_kapisi": (r"=== belge/ölçüm kapısı: ([1-9]\d*)/\1 kaçış kolu ölçülüyor ===",),
        "kabul155": (r"KABUL155 OK", r"KABUL156 OK", r"SABOTAJ156 OK 22"),
        "kural156": (r"KURAL156 OK 9",),
    }
    return ad in desenler and all(re.search("^"+d+"$", metin, re.M) for d in desenler[ad])


def tum_takim(gerekli, kayit, fizik):
    """Tüm şemsiyelerdeki çalıştırılabilir tarifler ve fiziksel kabul aynı sürümden gelmeli."""
    if not gerekli:
        return "takım grafı boş"
    eksik = gerekli - kayit.keys()
    if eksik:
        return f"{len(eksik)} kapı eksik, ilk {min(eksik)}"
    for ad in sorted(gerekli):
        k = kayit[ad]
        if sorun := hata(k):
            return f"{ad} · {sorun}"
        if k.commit != fizik.commit:
            return f"{ad} ve G6 farklı commit"
    for ad in ("calistir_tohum_prova", "calistir_codegen_bootstrap", "calistir_kabul155"):
        if ad not in gerekli or not dogrula({"kapi": ad}, kayit[ad].gunluk):
            return f"{ad} başarı imzası eksik"
    kabul = kayit["calistir_kabul155"].gunluk
    if not sayac(r"^DERLEYICI build/kemgu=build/codegen sha256=([0-9a-f]{64})$", kabul):
        return "tek derleyici doğrulanmadı"
    return ""
