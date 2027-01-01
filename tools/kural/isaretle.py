"""Kural noktalarını yalnız geçici KEMGU kaynağında işaretle (H2/H3)."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import zlib

KAYNAK = Path("selfhost/codegen.kem")
# Yardımcıya çağıranın numarası da gider. Başarılı bekle_k çağrısı tanı sayılmaz.
YARDIM = {
    "bekle_ileti": "P", "kaydet_ileti": "P", "vek_ileti": "V",
    "hatali_ekle": "L", "ph_ekle": "P", "bekle_buyuk": "P", "bekle_k": "P",
    "parse_hata_konum": "P", "parse_hata_kaydet": "P", "parse_disa_govde": "P",
    "govde_ac": "P", "kapanis_bekle": "P",
    "sekil_hata": "T", "vek_hata": "V", "th_ekle": "T", "cast_hata": "E",
    "yon_ters_ekle": "T", "drf_arg_tipi": "DRF", "py_bildir": "DRF",
    "g001_hata": "G001", "g005_yaz": "G005", "t020_ekle": "T020",
    "l005_yaz": "L005", "m001_yaz": "M001", "t043_raporla": "T043",
    "rt_tani": "RT", "rt_isaretle": "RT", "bag_tani": "T", "om_bildir": "G006",
}
# Belleğe erişimin önkoşulu, döngü kesicisi ve AST türüne göre dağıtım
# birer muafiyet değildir. Geçerli bir değeri tanıdan bağışık tutan dönüşler.
MUAF = {
    "odunc_kacis": ("odunc_tip_mi",), "lin_tuketilmis": ("dizi_al(p.lin_tuk",),
    "tf_on_kontrol": ("tf_fg",), "vek_ikili_kontrol": ("metin_esit(op,",),
    "t001_kontrol_ic": ("gizli_sizinti_mi", "tip_adi_bilinir_mi"),
    "yon_ters_ekle": ("metin_esit",), "t021_kontrol": ("sabitsure_",),
    "t001_ikili_kontrol": ("metin_uzunluk(ayni_skaler", "bm ve", "metin_baslar",
                            "(metin_baslar", "metin_esit(st"),
    "uygunluk_kontrol": ("dizi_al(p.a_tk, on)",),
    "ct_arg_sizinti": ("hk ==", "ayrilmis_", "metin_esit(ad,", "metin_baslar(ht"),
    "drf_arg_tipi": ("metin_baslar", "(bilinen_tip", "islev_adi"),
    "g003_kontrol": ("(yerlesik",), "kuresel_kisit_kontrol": ("(dizi_al(p.a_tk, tn)",),
    "bolge_al_kontrol": ("(bt >=",), "dizi_eleman_kontrol": ("lit_uyumsuz",),
    "t007_kontrol": ("metin_uzunluk", "(idx ==",),
    "t006_kontrol": ("metin_esit", "metin_baslar", "(yapi_var", "bilinen_tip"),
    "m001_kontrol": ("kollar_kapsar",), "yetki_canli_kontrol": ("p.tuk_kapali",),
    "lin_atama": ("p.tuk_kapali",), "lin_tuket_dugum": ("p.tuk_kapali",),
    "modul_yukle": ("metin_esit(kaynak_oku",),
}
KORUMA = {"(lane > 0) ve (sg == yanlış)": "SERIT",
          "serit_say >= 2": "YUKLE",
          "sabit_sifirsiz == yanlış": "BOLME",
          "sabit_guvenli == yanlış": "KAYDIRMA"}
SATIR_ICI = (("ici_sinir", "dis", (("DIZI_AL", "okur"), ("DIZI_YAZ", "okur == yanlış"))),
             ("ici_ekle_yaz", "yavas", (("DIZI_EKLE", "doğru"),)))
EK = """
işlev k95acik(n: tam32) -> mantıksal {
    eğer n < 0 { ver yanlış; }
    eğer (arg_sayi() < 5) veya (metin_esit(arg_al(1), "--kural") == yanlış) { ver doğru; }
    değişken kip95: metin = arg_al(2);
    değişken ad95: metin = tam64_str(n olarak tam64);
    eğer metin_esit(kip95, "iz") { yazdir_hata(metin_birlestir("K95=", ad95)); }
    ver metin_icerir(kip95, metin_birlestir(metin_birlestir(",", ad95), ",")) == yanlış;
}
işlev k95aktar(n: tam32, ust: tam32) -> tam32 {
    eğer ust == 0 { ver n; }
    eğer k95acik(ust) { ver n; }
    ver 0 - 1;
}
işlev k95konum(v: tam32, eksen: metin) -> tam32 {
    eğer arg_sayi() >= 5 { eğer metin_esit(arg_al(1), "--kural") ve metin_esit(arg_al(2), eksen) { ver v + 1; } }
    ver v;
}
"""


@dataclass(frozen=True)
class Nokta:
    no: int
    kod: str
    islev: str
    sira: int
    tur: str
    yer: str


def maskele(s):
    # KEMGU dizgilerinde ters eğik çizgi kaçış değildir.
    return re.sub(r'//[^\n]*|"[^"\n]*"|/\*.*?\*/',
                  lambda m: re.sub(r'[^\n]', ' ', m[0]), s, flags=re.S)


def tek_yer(maske, metin, ad):
    adet = maske.count(metin)
    if adet != 1:
        raise ValueError(f"{ad} için tek işaretleme noktası bekleniyor, bulunan {adet}")
    return maske.index(metin)


def alan_yeri(maske, yapi, alan):
    # Yorum ve dizgiler maskeli. Başka yapılardaki adaşları sayma.
    yapilar = list(re.finditer(r"\byapı\s+" + re.escape(yapi) + r"\s*\{([^{}]*)\}", maske))
    if len(yapilar) != 1:
        raise ValueError(f"Tek yapı bekleniyor {yapi}, bulunan {len(yapilar)}")
    govde, = yapilar
    esler = list(re.finditer(r"\b" + re.escape(alan), govde[1]))
    if len(esler) != 1:
        raise ValueError(f"{yapi}.{alan} için tek işaretleme noktası bekleniyor, bulunan {len(esler)}")
    return govde.start(1) + esler[0].start()


def isaretle(s):
    maske = maskele(s)
    yamalar, noktalar, say = [], {}, Counter()
    def ek(i, metin):
        yamalar.append((i, metin))

    def nokta(i, kod, tur="tanı"):
        say[f, kod] += 1
        sira = say[f, kod]
        no = zlib.crc32(f"{f}/{kod}/{sira}".encode()) & 0x7fffffff
        if not no or no in noktalar:
            raise ValueError(f"Numara çakışması {f} {kod}")
        yer = s[i:s.find("\n", i)].split("//")[0].strip()
        noktalar[no] = Nokta(no, kod, f, sira, tur, yer)
        return str(no)

    # D-799: 100 tanıda kesilen ayrıştırma döngüsü, susturulanları da saymalı.
    ek(alan_yeri(maske, "Ayr", "hata_say: tam32;"), "k95say: tam32; ")
    ek(tek_yer(maske, "hata_say: 0,", "Ayr ilk değeri"), "k95say: 0, ")
    ek(s.index(" >= 100", s.index("işlev parse_hata_konum(")), " + p.k95say")
    fonksiyonlar = list(re.finditer(r'^işlev (\w+)\(', maske, re.M))
    cagrilar = re.compile(r'\b(' + '|'.join(YARDIM) + r'|parse_tek_arg)\(')
    uclu = re.compile(r'dizi_ekle\(p\.([pt]h)_kod,([^;]+)\);\s*'
                      r'dizi_ekle\(p\.\1_sat,([^;]+)\);\s*dizi_ekle\(p\.\1_sut,([^;]+)\);')
    for j, im in enumerate(fonksiyonlar):
        f = im[1]
        son = fonksiyonlar[j+1].start() if j+1 < len(fonksiyonlar) else len(s)
        if f in YARDIM:
            ek(im.end(), "k95n: tam32, ")
        if f in ("bekle_k", "bekle_buyuk"):
            ek(im.end(), "k95ust: tam32, ")
        if f == "parse_tek_arg":
            ek(im.end(), "k95a: tam32, k95b: tam32, ")
        for m in cagrilar.finditer(maske, im.end(), son):
            ad = m[1]
            d = 1
            i = m.end()
            while d:
                d += (maske[i] == '(') - (maske[i] == ')')
                i += 1
            arg = s[m.end():i-1]
            kodlar = re.findall(r'"([A-Z]+\d{3}[a-z]?)"', arg)
            if ad == "parse_tek_arg":
                if len(kodlar) != 2:
                    raise ValueError(arg)
                for k in kodlar:
                    ek(m.end(), nokta(m.start(), k) + ", ")
                continue
            # İleti sarmalayıcısı denetim eklemez. Çağıranın noktasını asıl denetime taşı.
            if (f, ad) in {("bekle_ileti", "bekle_k"), ("kaydet_ileti", "parse_hata_kaydet"),
                           ("vek_ileti", "vek_hata")}:
                ek(m.end(), "k95n, 0, " if ad == "bekle_k" else "k95n, ")
                continue
            kod = kodlar[0] if kodlar else YARDIM[ad]
            n = nokta(m.start(), kod if any(c.isdigit() for c in kod) else ad)
            if ad in ("bekle_k", "bekle_buyuk"):
                ust = ("k95a" if "kod_ac" in arg else "k95b") if f == "parse_tek_arg" else \
                    "k95n" if f in ("govde_ac", "kapanis_bekle") else "0"
                n += ", " + ust
            elif f in ("bekle_k", "bekle_buyuk") and "kod" in arg:
                n = f"k95aktar(k95aktar({n}, k95n), k95ust)"
            elif f == "om_bildir" or f in YARDIM and re.search(r'\bkod\b', arg):
                n = f"k95aktar({n}, k95n)"
            ek(m.end(), n + ", ")
        for m in uclu.finditer(maske, im.end(), son):
            arg = s[slice(*m.span(2))]
            kod = re.search(r'"([A-Z]+\d{3}[a-z]?)"', arg)
            n = nokta(m.start(), kod[1] if kod else arg.strip().split('(')[0])
            kosul = f"k95acik({n})"
            if f in YARDIM:
                kosul += " ve k95acik(k95n)"
            bas = m.start()
            if f == "parse_hata_konum":
                bas = s.rindex("p.hata_say = ", im.end(), bas)
            ek(bas, f"eğer {kosul} {{ ")
            ek(m.end(), " }")
            if f == "parse_hata_konum":
                ek(m.end(), " değilse { p.k95say = p.k95say + 1; }")
        # RT005 konumu kayıt sonrasında yeniden yazılabiliyor. Kaydırmayı
        # tekilleştirme bittikten sonra yalnız çıktı işlemlerine uygula.
        if f in ("tani_listesi_yaz", "tani_insan_listesi"):
            bas = re.compile(r"eğer (değil tekrar|tani_tekrar\()").search(maske, im.end(), son).start()
            for m in re.compile(r"dizi_al\((sat|sut), i\)").finditer(maske, bas, son):
                ek(m.start(), "k95konum(")
                ek(m.end(), ', "satir")' if m[1] == "sat" else ', "sutun")')
        if f == "hatali_ekle":
            a = s.index("dizi_ekle(p.lh_tok,", im.end(), son)
            ek(a, "eğer k95acik(k95n) { ")
            # Normal tekil deney HATALI belirtecini korur. Ek çağrı deneyi
            # yalnız seçili hatali_ekle çağrısının bütün etkisini kaldırır.
            ek(s.index("ver tok_ekle", a, son),
               '} değilse eğer metin_baslar(arg_al(2), "cagri,") { ver 0; } ')
        if f == "bag_tani":
            ek(s.index("yazdir_hata(", im.end(), son), "eğer k95acik(k95n) == yanlış { ver 0; } ")
        if f == "rt_isaretle":
            ek(s.index("{", im.end(), son)+1, " eğer k95acik(k95n) == yanlış { ver 0; }")
        if f in MUAF:
            for m in re.compile(r'eğer\s+([^{};]+?)\s*\{\s*ver (?:0|yanlış);\s*\}').finditer(maske, im.end(), son):
                if m[1].startswith(MUAF[f]):
                    n = nokta(m.start(), "MUAF", "muafiyet")
                    ek(m.start(1), "(")
                    ek(m.end(1), f") ve k95acik({n})")
        for m in re.compile(r'\bt14_muaf_mi\(p, idx\)').finditer(maske, im.end(), son):
            ek(m.start(), "(")
            ek(m.end(), f" ve k95acik({nokta(m.start(), 'T014', 'muafiyet')}))")
        for kosul, kod in KORUMA.items():
            for m in re.compile(re.escape("eğer " + kosul + " {")).finditer(maske, im.end(), son):
                ek(m.end()-1, f"ve k95acik({nokta(m.start(), kod, 'çalışma')}) ")
        # Dizi ve Unicode denetimini çalışma zamanı yapar. Sadece ölçüm IR'ında
        # denetimli çağrıyı nötr bir test işlevine yönlendir. Bellek erişimi yok.
        for m in re.compile(r'yaz_str\("([^"]*@)kdl_(dizi_(al|yaz)_\w*)(?:\(ptr )?"\);').finditer(s, im.end(), son):
            if "declare" in m[1] or not maske.startswith("yaz_str", m.start()):
                continue
            n = nokta(m.start(), "DIZI_" + m[3].upper(), "çalışma")
            ek(m.start(), f'eğer k95acik({n}) {{ ')
            ek(m.end(), f' }} değilse {{ yaz_str("{m[1]}k95_{m[2]}{"(ptr " if m[2].endswith("yapi") else ""}"); }}')
        # Çıplak hedefte öğe erişimi çalışma zamanı çağrısıdır; adı burada seçilir.
        if f == "dizi_islem_ad":
            a = s.index("ver ici_calisma(islem, et);", im.end(), son)
            for kod, islem in (("DIZI_AL", "al"), ("DIZI_YAZ", "yaz")):
                ek(a, f'eğer metin_esit(islem, "{islem}") ve (k95acik({nokta(a, kod, "çalışma")}) == yanlış) {{ '
                      'değişken k95ad: metin = ici_calisma(islem, et); '
                      'ver metin_birlestir("k95_", metin_kes(k95ad, 4, metin_uzunluk(k95ad) - 4)); } ')
        # Satır içi dizi erişiminin sınırı üretilen yardımcının dalıdır (D-1120). Sabotaj dalı koşulsuz yapar.
        for ad, hedef, kosullar in SATIR_ICI:
            if f == ad:
                dal = f'ysat("  br i1 %u, label %ic, label %{hedef}, !prof !905");'
                a = s.index(dal, im.end(), son)
                kapali = [f"(({kosul}) ve (k95acik({nokta(a, kod, 'çalışma')}) == yanlış))" for kod, kosul in kosullar]
                ek(a, f'eğer {" veya ".join(kapali)} {{ ysat("  br label %ic"); }} değilse {{ ')
                ek(a+len(dal), " }")
        if f == "derleyici_ana":
            a = s.index('eğer (np == 0) ve (p.hata_say > 0) {', im.end(), son)
            ek(s.index("{", a), f"ve k95acik({nokta(a, 'P000')}) ")
            ek(s.index("iken ai < arg_sayi()", im.end(), son),
               'eğer arg_sayi() >= 5 { eğer metin_esit(arg_al(1), "--kural") { ai = 3; } }\n    ')
        m = re.compile(r"eğer kullanici == 1 \{[^{}]*(?:\{[^{}]*\}[^{}]*)*?\bfname = islev_simgesi\(p, fname\);").search(s, im.end(), son)
        if m:
            a = m.start()
            for ad in ("kod_gecerli", "kod_metin"):
                n = nokta(a, ad.upper(), "çalışma")
                ek(a, f'eğer metin_esit(fname, "kdl_{ad}") ve (k95acik({n}) == yanlış) {{ fname = "k95_{ad}"; }}\n        ')
    # Asıl çağrıların imzalarını koruyan, yalnız sabotaj açıkken görünen IR.
    bildirim = re.findall(r'yaz_str\("declare (\w+) @kdl_((?:dizi_(?:al|yaz)_\w+|kod_metin|kod_gecerli)\([^"]+\))"\)', s)
    if len(bildirim) != 10:
        raise ValueError("Çalışma zamanı imzaları değişti")
    a = s.index('yaz_str("declare void @kdl_panik(ptr)")')
    ek(a, 'eğer arg_sayi() >= 5 { eğer metin_esit(arg_al(1), "--kural") ve metin_baslar(arg_al(2), ",") { ')
    for tip, imza in bildirim:
        don = {"void": "", "ptr": " null", "i1": " true"}.get(tip, " 0")
        ek(a, f'yaz_str("define internal {tip} @k95_{imza} {{ ret {tip}{don} }}"); yb(10); ')
    ek(a, "} } ")
    if len(list(uclu.finditer(maske))) != len(re.findall(r'dizi_ekle\(\w+\.[pt]h_kod,', maske)):
        raise ValueError("Kapsanmayan tanı kaydı")
    if sum(p.tur == "çalışma" for p in noktalar.values()) != 13:
        raise ValueError("Çalışma zamanı noktaları değişti")
    parcalar, once = [], 0
    for i, yama in sorted(yamalar, key=lambda x: x[0]):
        parcalar.extend([s[once:i], yama])
        once = i
    return "".join(parcalar) + s[once:] + EK, noktalar


def kur(dizin, asli):
    kaynak, noktalar = isaretle(KAYNAK.read_text(encoding="utf-8"))
    kem, ir, ikili = (dizin / ad for ad in ("codegen.kem", "codegen.ll", "codegen.exe"))
    kem.write_text(kaynak, encoding="utf-8")
    with ir.open("wb") as cikti:
        subprocess.run([asli, "--llvm", "--tahliye", kem], stdout=cikti, check=True, timeout=180)
    subprocess.run(["clang", "-O0", ir, "build/kdl_runtime.o", "-o", ikili], check=True, timeout=240)
    print(f"İşaretlenen {len(noktalar)} nokta {dict(Counter(p.tur for p in noktalar.values()))}", flush=True)
    return ikili, noktalar
