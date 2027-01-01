"""Dil taahhütlerini kural, korpus ve açık bulgularla birleştir."""
from collections import Counter
import hashlib
import re
import sys

from kanit import KOK, dogrula, hata, oku, sayac

sys.path.insert(0, str(KOK / "tools/belge"))
import dilkural129
from dil_uret import anahtarlar

# D-492 (09053f02), eski kapının yalnız tek sözcüklü yorumları aldığı küme.
ESKI = frozenset("""boş bölge delege değer değil değilse değişken doğru dışa eğer
eşleş geri_al gerçekzamanlı görev güvensiz hata hiç iken imha için
işlev kanal kendin kullan modül olarak sabit sabitsüre seçimlik sonuç
tamam tekkez uygula ve vektör ver veya yanlış yapı yetki
özellik""".split())


def sozcuk_farki():
    gercek = {ad for ad, _ in anahtarlar()}
    dizin = oku(KOK / "belgeler/dil/anahtar.md")
    satirlar = re.findall(r"^\| (\w+) \| [A-Z_]+ \|$", dizin, re.M)
    if len(satirlar) != len(gercek) or set(satirlar) != gercek:
        raise ValueError("anahtar dizini ile derleyici farklı")
    fark = ", ".join(sorted(gercek - ESKI))
    eksik = ", ".join(sorted(ESKI - gercek))
    return f"{len(gercek)} sözcük, eski sayımın kaçırdıkları {fark}" + (f", eksilenler {eksik}" if eksik else "")


TANIM = KOK / dilkural129.TANIM
# İddia, cümle, garanti ihlali ve tanısı, bağımsız inceleme ve hükmü.
# Sınır denetimi çalışma zamanı paniğidir, tip denetimi ihlali değildir.
BAGLAR = (
    ("bellek", "BEL-004.01", "U deref kapanis", "G001", "10/p43_bel_guvensiz_kuresel", "G001:14"),
    ("null yok", "TIP-007.03", "N hic ref", "T001", "10/p26_tip_esles_icice", "M001:11"),
    ("istisna yok", "TIP-007.08", "N sonuc dogrudan", "T003", "8/t04_yarim_sonuc_somut", "42"),
    ("lineer", "BEL-002.01", "L iki generic", "L001", "10/p40_bel_lineer_neg", "L001:13"),
    ("DRF", "ES-001.09", "D ref", "DRF008", "10/p46_es_drf_neg", "DRF008:15"),
    ("sabit süre", "ES-002.02", "C eger alan", "CT001", "10/p48_es_sabitsure_neg", "CT001:6"),
    ("bölge", "BEL-001.22", "G dogrudan", "G006", "10/p39_bel_gecici_g006", "G006:5"),
    ("sınır", "CAL-002.03", "", "", "10/p53_cal_yigin_panik", "panik"),
    ("MMIO/yetki", "BEL-003.05", "Y iki", "CP005", "10/p08_bel_yetki_abi", "CP005:9"),
)
G_KURAL = {"G358": "TIP-010", "G386": "ES-001", "G396": "MOD-002.24", "G399": "TIP-002.08",
           "G367": "TIP-007", "G375": "BEL-001", "G62": "MOD-002", "G500": "MOD-002",
           "G810": "kitaplık", "G811": "kitaplık"}
KAPILAR = ("calistir_dil_tanimi", "calistir_dilkural129", "calistir_garanti",
           "calistir_inceleme", "calistir_kabul155")
KURAL = "calistir_kural156"     # kuralı derleyicinin kopyasında kapatan sabotaj, yalnız H3.2


def kapilar(ad):
    return KAPILAR + (KURAL,) * (ad == "H3.2")


CELISKI = "hem kapalı hem açık yazılı"
GOREV = re.compile(r"^- \[([ x~])\] (?:\(.*?\) )?\W*(G\d+)\b(.*)", re.S)


def aciklar(satirlar):
    # G kayıtları Günlük'te de sürüyor. Yalnız görev satırlarını ve girintili devamlarını ayrıştır.
    # Kapanışın parantezinde başka G numarası olabilir (G373 ve G386).
    acik, kapali, gorevler = {}, set(), []
    for no, s in enumerate(satirlar, 1):
        if s.startswith(("- [ ]", "- [~]", "- [x]")):
            gorevler.append([no, s])
        elif s.startswith("  ") and gorevler and gorevler[-1]:
            gorevler[-1][1] += " " + s
        elif gorevler and gorevler[-1]:
            gorevler.append(None)     # başka madde ya da boş satır görevi bitirir
    kayit_var = False
    for no, s in filter(None, gorevler):
        m = GOREV.match(s)
        if not m:
            # Kimliği okunamayan açık görev kaybolmasın: sınıf etiketi varsa sessiz() onu da sayar.
            if not s.startswith("- [x]"):
                acik[f"kimliksiz:{no}"] = s
            continue
        kayit_var = True
        durum, ad, metin = m.groups()
        if durum == "x":
            acik.pop(ad, None)
            kapali.add(ad)
        else:
            # Kapanmış kimliğin yeniden açıldığını satırın kendisi söylemeli. Yoksa ikisinden biri bayattır.
            acik[ad] = metin if ad not in kapali or "yeniden açıldı" in metin else CELISKI
    if not kayit_var:
        raise ValueError("LOOP içinde G görev kaydı bulunamadı")
    return acik


# Yanlış retlerin ve açıkça bildirilen üretim hatalarının sınıfı ayrıdır. "Sessizce" sözcüğü sınıf değildir.
SESSIZ = re.compile(r"sess[iı]z (?:yanl[iı]ş|varsay[iı]lan|kay[iı]p)|sessiz yanlis|yanl[iı][şs] kabul|"
                    r"ver[iı] yar[iı][şs][iı]|(?-i:G[ÜU]VENL[İI]K)", re.I)


def sessiz(acik):
    return [f"{ad} ({CELISKI if s is CELISKI else G_KURAL.get(ad, 'kural bağı gerekli')})"
            for ad, s in acik.items() if s is CELISKI or SESSIZ.search(s)]


def uyum(tanim, surum, acik):
    soz = tanim.partition("## 1.x uyumluluk sözü")[2].split("\n## ", 1)[0]
    karar = tanim.partition("## Açık dil kararları")[2].split("\n## ", 1)[0]
    eksik = []
    if (not re.search(r"1\.x derleyicisinde de derlenir", soz) or
            "sonuçlar ve yan etkiler korunur" not in " ".join(soz.split()) or
            "1.x'te de derlenecek" not in surum or
            re.search("tasla|onayını bekler", soz + surum, re.I)):
        eksik.append("1.x sözü taslak veya eksik")
    # Öneri sütunu kabul kararı sayılmaz.
    if ("| Öneri |" in karar or not karar.strip() or
            any("1.0 dışında" not in s and "karara bağlandı" not in s
                for s in karar.splitlines() if s.startswith("| ") and not s.startswith("| Konu "))):
        eksik.append("dil kararları kesinleşmedi")
    eksik.extend(ad for ad in ("G62", "G375") if ad in acik)
    return ", ".join(eksik)


def hiz(metin):
    m = re.findall(r"^- \*\*Hız:\*\* (.*?)(?=\n\S|\Z)", metin, re.M | re.S)
    gereken = ("bölge tabanlı bellek modeli", "arka plan GC'si ve öngörülemeyen duraklama yok",
               "tipten üretilmiş bölge tahliyesi var", "duraklama canlı durumla orantılı, boşta sıfır",
               "Konakta varsayılan açık, `--tahliye-yok` kapatır", "çıplak hedefte `--tahliye` ister",
               "D-780")
    return len(m) == 1 and all(s in " ".join(m[0].split()) for s in gereken)


def satirlar(yol):
    return [s.split("\t") for s in oku(KOK / yol).splitlines() if s and not s.startswith("#")]


def envanter(tanim, garanti, inceleme):
    cumle = dict(dilkural129.cumleler(tanim))
    tablo = satirlar("test/dilkural129/cumle.tsv")[1:]
    if (len(tablo) != len(cumle) or any(k != s[0] or hashlib.sha256(c.encode()).hexdigest() != s[4]
                                       for (k, c), s in zip(cumle.items(), tablo))):
        raise ValueError("dil cümlesi ve envanter ayrıştı")
    # oku her DT için çalışan ve reddedilen programı ayrı ayrı zorunlu tutar.
    kurallar = dilkural129.oku(tanim)
    ihlal = {(tur, ad): kod.split(",") for tur, ad, kod in garanti}
    program = {ad: (tur, bek, notu) for ad, tur, bek, notu in inceleme}
    if len(program) != len(inceleme) or len(ihlal) != len(garanti):
        raise ValueError("yinelenmiş korpus girdisi")
    baglar = {}
    for ad, no, ornek, tani, dosya, hukum in BAGLAR:
        dt, yol = "DT-"+no, dosya+".kem"
        tur, bek, notu = program.get(yol, ("", "", ""))
        if tur == "acik":
            tur, _, bek = bek.partition(" ")
        kodlar = ihlal.get(("ihlal", ornek), [])
        kural = dt.split(".")[0]
        if (dt not in cumle or kural not in kurallar
                or (ornek and tani not in kodlar and kodlar != ["ACIK"])
                or not (KOK / "test/inceleme" / yol).is_file()
                or (hukum == "panik" and (tur, bek, notu) != ("kabul", "-6", "panik"))
                or (hukum != "panik" and (tur != ("ret" if ":" in hukum else "kabul")
                                          or hukum not in bek.split(",")))):
            raise ValueError(f"{ad} kanıt bağı eksik ({dt})")
        olumlu = [f"{kural}#{i}" for i, (o, _) in enumerate(kurallar[kural], 1) if o.tur == "kos"]
        baglar[ad] = dict(kural=dt, cumle=cumle[dt], olumlu=olumlu, garanti=ornek, tani=tani,
                          inceleme=yol, beklenen=hukum, sabotaj=KURAL)
    return baglar, len(kurallar), len(cumle)


def inceleme_ozeti(inceleme):
    adet = Counter(s[1] for s in inceleme)
    sayi = ", ".join(f"{k} {adet[k]}" for k in ("ret", "kabul", "uret", "acik", "parca"))
    return f"=== inceleme: {len(inceleme)}/{len(inceleme)} ({sayi}) ==="


def kaynak():
    with (KOK / "LOOP.md").open(encoding="utf-8") as f:
        acik = aciklar(f)
    tanim = oku(TANIM)
    garanti = satirlar("test/garanti/beklenen.tsv")
    inceleme = satirlar("test/inceleme/beklenen.tsv")
    sorun = sessiz(acik)
    sorun += [ad for _, ad, kod in garanti if kod == "ACIK"]
    sorun += [ad for ad, tur, bek, _ in inceleme if tur == "acik" and bek.startswith("ret ")]
    sorun += [s[0] for s in satirlar("test/dilkural129/bekleyen.tsv")[1:] if s[3] == "kabul"]
    baglar, k, c = envanter(tanim, garanti, inceleme)
    for bag in baglar.values():
        kural = bag["kural"].split(".")[0].removeprefix("DT-")
        bag["acik"] = [s for s in sorun if s in (bag["garanti"], bag["inceleme"])
                       or G_KURAL.get(s.split()[0], "").split(".")[0] == kural]
    return dict(baglar=baglar, acik=sorun, uyum=uyum(tanim, oku(KOK / "belgeler/surum/1.0.md"), acik),
                inceleme=inceleme_ozeti(inceleme), kural=k, cumle=c)


def birlesik(ad, veri, kayit):
    if ad == "H2.3" and veri["uyum"]:
        return veri["uyum"]
    if veri["acik"]:
        return "açık bulgular " + ", ".join(veri["acik"])
    for kapi in kapilar(ad):
        k = kayit.get(kapi)
        if not k or hata(k):
            return kapi + " · " + (hata(k) if k else "kanıt yok")
        s = k.gunluk
        if kapi == "calistir_inceleme":
            tamam = s.splitlines().count(veri["inceleme"]) == 1
        elif kapi == "calistir_dilkural129":
            tamam = (sayac(rf"^{veri['kural']} DT, {veri['cumle']} cümle, \d+ taban boşluğu$", s)
                     and sayac(r"^[1-9]\d* örnek, [\d.]+ sn$", s))
        else:
            tamam = dogrula({"kapi": kapi}, s)
        if not tamam:
            return kapi + " · eksik çıktı"
    if len({kayit[k].commit for k in kapilar(ad)}) != 1:
        return "kapıların commit bilgileri farklı"
    return ""
