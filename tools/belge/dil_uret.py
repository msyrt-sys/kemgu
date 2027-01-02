"""Dil tanımının kaynak tablolarını oluştur veya çalışma ağacında doğrula."""
import argparse
from html import escape
from pathlib import Path
import re

from tani_dizini import nedenler, tani_metinleri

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
    """Derleyicinin sözcük tablosu (`anahtar_tip`): [(sözcük, simge)], sözcüğe göre sıralı."""
    alan = oku("selfhost/codegen.kem").split("işlev anahtar_tip(")[1].split("\n}")[0]
    satirlar = re.findall(r'metin_esit\(w, "([^"]+)"\) \{ ver "([A-Z_]+)"; \}', alan)
    if not satirlar or len(satirlar) != alan.count('metin_esit(w, "') or len(dict(satirlar)) != len(satirlar):
        raise ValueError("Anahtar sözcük tablosu çözülemedi")
    return sorted(satirlar)


def imzalar(kem):
    imza = {}
    alan = kem.split("işlev yerlesik_imzalari_kur(")[1].split("\n}")[0]
    for ad, donus, p in re.findall(r'yerlesik_ekle\(p, "(\w+)", "([^"]+)", (bos|\[.*?\])\);', alan):
        imza[ad] = f"({', '.join(re.findall(r'\"([^\"]+)\"', p))}) -> {donus}"
    if not imza or len(imza) != alan.count("yerlesik_ekle("):
        raise ValueError("Yerleşik imzalar çözülemedi")
    return imza


def yerlesikler(kem):
    normal = imzalar(kem)
    alan = kem.split("işlev ayrilmis_yerlesik_mi(")[1].split("\n}")[0]
    ozel = set(re.findall(r'"([^"]+)"', alan))
    # Kullanıcı aynı adı tanımlayabilir; tanımlamazsa çağrı yerleşiktir.
    secim = kem.split("işlev vek_yeni(")[1].split("\n}")[0]
    yeni = set(re.findall(r'metin_esit\(ad, "([^"]+)"\)', secim))
    if not yeni or len(yeni) != secim.count("metin_esit("):
        raise ValueError("Vektör şerit işlemleri çözülemedi")
    baglamsal = {"gönderen", "alan"} | yeni
    sozcuk = dict(anahtarlar())
    anlam = {}
    for satir in oku(Path(__file__).with_name("dil_anlam.tsv")).splitlines():
        ad, *imza, aciklama = satir.split("\t")
        # Tip şeması yalnız imzası derleyici tablosunda olmayan adlarda yazılır.
        if ad in anlam or len(imza) != int(ad not in normal) or not aciklama.strip():
            raise ValueError(f"Geçersiz açıklama: {satir}")
        anlam[ad] = (imza[0] if imza else normal[ad], aciklama)
    kurucu = anlam.keys() & sozcuk.keys()
    tumu = ozel | baglamsal | kurucu | normal.keys()
    if not ozel or ozel & normal.keys() or anlam.keys() != tumu:
        raise ValueError(f"Yerleşik açıklama farkı: {anlam.keys() ^ tumu}")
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
            "TIP-002": {3, 4, 11, 43}, "TIP-007": {52}, "TIP-013": {53}, "BEL-001": {54},
            "CAL-001": {28}, "CAL-002": {5},
        }
        return next((a for a, ns in gruplar.items() if n in ns), "TIP-001")
    if onek == "E":
        return "BEL-004" if n >= 10 else "TIP-003"
    if onek == "G":
        return {1: "BEL-004", 2: "BEL-004", 3: "TIP-004", 4: "TIP-005"}.get(n, "BEL-001")
    if onek == "L":
        return "SOZ-001" if n in (12, 13) else "SOZ-003" if n >= 9 else "BEL-002"
    return {"AS": "BEL-004", "BL": "BEL-003", "CP": "BEL-003", "CT": "ES-002",
            "DRF": "ES-001", "LC": "BEL-002", "LR": "BEL-002", "M": "TIP-007", "MM": "BEL-003",
            "RT": "ES-003", "V": "TIP-008"}[onek]


def kodla(s):
    return "<code>" + escape(s, quote=False).replace("|", "&#124;").replace("`", "&#96;") + "</code>"


def tanilar():
    ileti, neden = tani_metinleri(), nedenler()
    diger_kural = {
        "T001": "TIP-009", "T010": "YER-002", "T030": "TIP-010", "T003": "TIP-013", "T041": "MOD-003",
        "T026": "YER-003", "M002": "TIP-011", "M003": "TIP-011", "M004": "TIP-011", "G003": "BEL-005",
        "L001": "BEL-006", "G001": "BEL-007", "DRF007": "ES-004", "CT001": "ES-005",
        "RT004": "ES-006", "P080": "SOZ-001", "P082": "SOZ-002", "T022": "SOZDIZIM-001",
        "T007": "TIP-006", "T024": "TIP-007",
        "P210": "TIP-007", "P211": "TIP-007", "P200": "SOZDIZIM-002", "P201": "SOZDIZIM-002",
    }
    for kod in sorted(neden):
        kurallar = [ilgili(kod)]
        if kod in diger_kural:
            kurallar.append(diger_kural[kod])
        if re.fullmatch(r"P35[0-5]", kod):
            kurallar.append("TIP-011")
        if kod == "T022":
            kurallar.append("TIP-005")
        if kod in ("T010", "T024"):
            kurallar.append("YER-001")
        yield (kod, kodla(ileti[kod]) if kod in ileti else "—", "<br>".join(map(kodla, sorted(neden[kod]))),
               ", ".join(map(bag, kurallar)))


def uret():
    kem = oku("selfhost/codegen.kem")
    yield "anahtar.md", tablo("Anahtar sözcükler", bag("SOZ-001") + " · `selfhost/codegen.kem` (`anahtar_tip`)",
                              ["Sözcük", "Simge"], anahtarlar())
    yield "yerlesik.md", tablo("Yerleşik işlevler", bag("YER-001") + """

Normal imzalar ve ayrılmış adlar `selfhost/codegen.kem` içinden okunur.
Öteki işlemlerin tip şemaları ve tüm açıklamalar [anlam tablosunda](../../tools/belge/dil_anlam.tsv) bulunur. T öğe, R kaynak, V `vektör<T,N>`,
H hata tipi, M aynı uzunlukta mantıksal maskedir. Dizi işlemleri uygun başvuruları
da alır. Tamsayı indisleri olağan çağrı genişliğinde gösterilmiştir.
Anahtar sözcük biçimindeki kurucular ve tüketiciler için """ + bag("TIP-007")
        + ", " + bag("BEL-002") + " ve " + bag("BEL-003") + ".",
        ["İmza", "Ad türü", "Anlam"], yerlesikler(kem))
    yield "tani.md", tablo("Tanı dizini", bag("YER-001") + """

İletiyi derleyici basar (`selfhost/codegen.kem` içindeki `tani_metni`). Aynı kodun birden fazla nedeni olabilir;
nedenler `tools/belge/tani_nedenleri.tsv` dosyasından gelir. Son sütun başvuru kuralını gösterir.""",
        ["Kod", "İleti", "Nedenler", "Kural"], tanilar())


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
