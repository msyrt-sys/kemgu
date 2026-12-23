"""Dil tanımının kaynak tablolarını oluştur veya çalışma ağacında doğrula."""
import argparse
from html import escape
from pathlib import Path
import re

from tani_dizini import ayikla, coz, iletiler, BIRLESIK, KOD

DIZIN = Path("belgeler/dil")
ANA = "KEMGU_Dil_Tanimi_1.0.md"


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def tablo(baslik, giris, sutunlar, satirlar):
    satirlar = list(satirlar)
    if not satirlar:
        raise ValueError(f"{baslik} boş")
    return "\n".join([f"# {baslik}", "", giris, "",
                      "Bu tabloyu `python3 tools/belge/dil_uret.py --yaz` üretir.", "",
                      "| " + " | ".join(sutunlar) + " |", "|" + "---|" * len(sutunlar)]
                     + ["| " + " | ".join(s) + " |" for s in satirlar]) + "\n"


def bag(kural):
    return f"[DT-{kural}]({ANA}#dt-{kural.lower()})"


def anahtarlar():
    s = ayikla(oku("src/anahtar_kelime.c")).split("tablo[] = {")[1].split("};")[0]
    satirlar = []
    for satir in s.strip().splitlines():
        m = re.fullmatch(rf'\s*{{\s*({BIRLESIK}),\s*(\d+),\s*(TOK_\w+)\s*}},\s*', satir)
        if not m or len(coz(m[1]).encode()) != int(m[2]):
            raise ValueError(f"Anahtar satırı veya uzunluğu geçersiz: {satir}")
        satirlar.append((coz(m[1]), m[3]))
    if not satirlar or sorted(dict(satirlar)) != [a for a, _ in satirlar]:
        raise ValueError("Anahtar sırası bozuk")
    return satirlar


def tip(s):
    if s.startswith("tip_olustur_pointer"):
        return "*" + tip(s.split(",", 1)[1].strip()[:-1])
    if s.startswith("tip_olustur_dizi"):
        return "Dizi<" + tip(s.split(",", 1)[1].strip()[:-1]) + ">"
    m = re.fullmatch(r"tip_olustur_basit\(a,\s*TIP_(\w+)\)", s)
    if not m:
        raise ValueError(f"Çözülemeyen tip: {s}")
    return {"BOS": "boş", "MANTIKSAL": "mantıksal"}.get(m[1], m[1].lower())


def imzalar(c, kem):
    s = c.split("#define EKLE_BUILTIN", 1)[1].split("#undef EKLE_BUILTIN")[0]
    imza = {}
    bas = 0
    for m in re.finditer(rf'EKLE_BUILTIN\(({BIRLESIK}),\s*(\d+),\s*(?:p|NULL),\s*(\d+),\s*(.*?)\);', s, re.S):
        ad = coz(m[1])
        params = re.findall(r'p\[(\d+)\]\s*=\s*([^;]+);', s[bas:m.start()])
        bas = m.end()
        if (ad in imza or len(ad.encode()) != int(m[2])
                or [int(i) for i, _ in params] != list(range(int(m[3])))):
            raise ValueError(f"Parametre veya ad uzunluğu hatalı: {ad}")
        imza[ad] = ([tip(t) for _, t in params], tip(m[4]))
    diger = {}
    alan = kem.split("işlev yerlesik_imzalari_kur(")[1].split("\n}")[0]
    for ad, donus, p in re.findall(r'yerlesik_ekle\(p, "(\w+)", "([^"]+)", (bos|\[.*?\])\);', alan):
        diger[ad] = (re.findall(r'"([^"]+)"', p), donus)
    if (not imza or len(imza) != s.count("EKLE_BUILTIN(")
            or len(diger) != alan.count("yerlesik_ekle(") or imza != diger):
        fark = {ad: (imza.get(ad), diger.get(ad)) for ad in set(imza) | set(diger)
                if imza.get(ad) != diger.get(ad)}
        raise ValueError(f"Yerleşik imza farkı: {fark}")
    return {a: f"({', '.join(p)}) -> {d}" for a, (p, d) in imza.items()}


def yerlesikler(kem):
    c = ayikla(oku("src/tip_kontrol.c"))
    normal = imzalar(c, kem)
    ayrilmis = c.split("AYRILMIS_YERLESIKLER[] = {")[1].split("};")[0]
    ozel = {coz(x) for x in ayrilmis.split(",") if x.strip()}
    # Kanal uçları ve özel sözcükler ayrılmış ad tablosunda bulunmaz.
    adaylar = {coz(x) for x in re.findall(rf'memcmp\([^,]+,\s*({BIRLESIK}),', c)}
    baglamsal = adaylar & {"gönderen", "alan"}
    kurucu = adaylar & {a for a, _ in anahtarlar()}
    tumu = ozel | baglamsal | kurucu
    anlam = {}
    for satir in oku(Path(__file__).with_name("dil_anlam.tsv")).splitlines():
        ad, *imza, aciklama = satir.split("\t")
        if ad in anlam or len(imza) != int(ad in tumu) or not aciklama.strip():
            raise ValueError(f"Geçersiz açıklama: {satir}")
        anlam[ad] = (imza[0] if imza else normal.get(ad), aciklama)
    if not ozel or ozel & normal.keys() or anlam.keys() != tumu | normal.keys():
        raise ValueError(f"Yerleşik açıklama farkı: {anlam.keys() ^ (tumu | normal.keys())}")
    for ad, (imza, aciklama) in sorted(anlam.items()):
        tur = ("ayrılmış" if ad in ozel else "bağlamsal" if ad in baglamsal
               else "anahtar" if ad in kurucu else "normal")
        yield f"`{ad}{imza}`", tur, aciklama


def ilgili(kod):
    onek, no = re.fullmatch(r"([A-Z]+)(\d+)[a-z]?", kod).groups()
    n = int(no)
    if onek == "P":
        if 12 <= n <= 17 or n == 140 or 315 <= n <= 317:
            return "TIP-005"
        if 18 <= n <= 23 or 120 <= n <= 121 or kod == "P318b":
            return "TIP-004"
        if n in (24, 25, 125, 200, 201, 202, 203, 210, 211, 318, 319):
            return "TIP-006"
        if 30 <= n <= 33:
            return "SOZDIZIM-003"
        if 34 <= n <= 38:
            return "BEL-004"
        if 40 <= n <= 62 or n in (123, 124):
            return "MOD-002"
        if 130 <= n <= 133 or 330 <= n <= 331:
            return "BEL-002"
        if n in (150, 151, 350, 351):
            return "BEL-003"
        if 212 <= n <= 215 or 310 <= n <= 314:
            return "TIP-007"
        if n in (340, 341):
            return "ES-002"
        if 352 <= n <= 355:
            return "TIP-008"
        if 360 <= n <= 363:
            return "ES-001"
        if 240 <= n <= 269:
            return "BEL-004"
        if 220 <= n <= 239:
            return "TIP-007"
        if n >= 300:
            return "TIP-002"
        return "SOZDIZIM-001" if 100 <= n <= 159 else "SOZDIZIM-002"
    if onek == "T":
        gruplar = {
            "MOD-002": {16, 40, 41, 42, 45, 46}, "MOD-001": {2, 24, 26},
            "TIP-006": {30, 31, 44}, "TIP-004": {7, 8, 9, 12, 13, 14, 17},
            "TIP-005": {6, 10, 15}, "SOZDIZIM-002": {20, 21, 22, 23, 27},
            "TIP-002": {3, 4, 11, 43}, "CAL-001": {28}, "CAL-002": {5},
        }
        return next((a for a, ns in gruplar.items() if n in ns), "TIP-001")
    if onek == "E":
        return "BEL-004" if n >= 10 else "TIP-003"
    if onek == "G":
        return {1: "BEL-004", 2: "BEL-004", 3: "TIP-004", 4: "TIP-005"}.get(n, "BEL-001")
    if onek == "L":
        return "SOZ-003" if n >= 9 else "BEL-002"
    return {"AS": "BEL-004", "BL": "BEL-003", "CP": "BEL-003", "CT": "ES-002",
            "DRF": "ES-001", "LR": "BEL-002", "M": "TIP-007", "MM": "BEL-003",
            "RT": "ES-003", "V": "TIP-008"}[onek]


def kodla(s):
    return "<code>" + escape(s, quote=False).replace("|", "&#124;").replace("`", "&#96;") + "</code>"


def tanilar(kem):
    alan = kem.split("işlev tani_metni(")[1].split("\n}")[0]
    diger = dict(re.findall(rf'metin_esit\(k, "({KOD})"\) {{ ver "(.*?)"; }}', alan))
    c = iletiler()
    if not diger or len(diger) != alan.count('metin_esit(k, "'):
        raise ValueError(f"Tanı kodu farkı: {c.keys() ^ diger.keys()}")
    diger_kural = {
        "T001": "TIP-009", "T010": "YER-002", "T030": "TIP-010", "T041": "MOD-003",
        "M002": "TIP-011", "M003": "TIP-011", "M004": "TIP-011", "G003": "BEL-005",
        "L001": "BEL-006", "G001": "BEL-007", "DRF007": "ES-004", "CT001": "ES-005",
        "RT004": "ES-006", "P080": "SOZ-001", "P082": "SOZ-002", "T022": "SOZDIZIM-001",
        "P210": "TIP-007", "P211": "TIP-007", "P200": "SOZDIZIM-002", "P201": "SOZDIZIM-002",
    }
    for kod in sorted(c.keys() | diger.keys()):
        kurallar = [ilgili(kod)]
        if kod in ("L001", "L002", "L005"):
            kurallar.append("SOZ-003" if kod != "L005" else "SOZDIZIM-001")
        if kod in diger_kural:
            kurallar.append(diger_kural[kod])
        if re.fullmatch(r"P35[0-5]", kod):
            kurallar.append("TIP-011")
        if kod in ("T010", "T024"):
            kurallar.append("YER-001")
        yield (kod, "<br>".join(map(kodla, sorted(c.get(kod, [])))) or "—",
               kodla(diger[kod]) if kod in diger else "İleti yok",
               ", ".join(map(bag, kurallar)))


def uret():
    kem = oku("selfhost/codegen.kem")
    yield "anahtar.md", tablo("Anahtar sözcükler", bag("SOZ-001") + " · src/anahtar_kelime.c",
                              ["Sözcük", "Simge"], anahtarlar())
    yield "yerlesik.md", tablo("Yerleşik işlevler", bag("YER-001") + """

Normal imzalar `src/tip_kontrol.c` ve `selfhost/codegen.kem` içinden okunur.
Ayrılmış adlar C tablosundan gelir. Bu işlemlerin tip şemaları ve tüm
açıklamalar [anlam tablosunda](../../tools/belge/dil_anlam.tsv) bulunur. T öğe, R kaynak, V `vektör<T,N>`,
H hata tipi, M aynı uzunlukta mantıksal maskedir. Dizi işlemleri uygun başvuruları
da alır. Tamsayı indisleri olağan çağrı genişliğinde gösterilmiştir.
Anahtar sözcük biçimindeki kurucular ve tüketiciler için """ + bag("TIP-007")
        + ", " + bag("BEL-002") + " ve " + bag("BEL-003") + ".",
        ["İmza", "Ad türü", "Anlam"], yerlesikler(kem))
    yield "tani.md", tablo("Tanı dizini", bag("YER-001") + """

İleti kalıpları `src/*.c` ve `selfhost/codegen.kem` içindeki `tani_metni`
tablosundan gelir. Yüzde alanları çağrıya göre doldurulur. Aynı kodun
birden fazla nedeni olabilir. Çizgi, C tablosunda karşılık bulunmadığını belirtir. Son sütun başvuru kuralını gösterir.""",
        ["Kod", "C", "KEMGU", "Kural"], tanilar(kem))


def denetle(yaz=False):
    for ad, metin in uret():
        yol = DIZIN / ad
        if yaz:
            yol.write_text(metin, encoding="utf-8")
        elif oku(yol) != metin:
            raise ValueError(f"{yol} güncel değil. dil_uret.py --yaz ile yenileyin.")
        print(f"{ad} · {metin.count(chr(10) + '| ') - 1} kayıt")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    denetle(p.parse_args().yaz)
