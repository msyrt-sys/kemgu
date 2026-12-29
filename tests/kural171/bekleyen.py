"""Geçiş sırasında aynı çıkışla değişen tanıyı da izle."""
import re
from pathlib import Path
import tempfile

TABLO = Path(__file__).with_name("bekleyen.tsv")
NOTLAR = Path("belgeler/Surum_Notlari_1.0.md")
BASLIK = "### Onaylanan ama henüz uygulanmayan denetimler"
DEGISEN = {"4", "5", "6", "7", "7-alan", "11", "12"}
RET = {"9": "L001", "13": "T001", "15": "T044", "15-yalın": "T007"}
SABIT = {"7-indis", "15-yalın"}


def durum(ad, eski, yeni, sonuc):
    rc, kod, ileti = sonuc
    if (eski, yeni) != (int(ad in RET), int(ad != "7-indis")):
        raise ValueError(f"{ad} eski veya yeni çıkış yanlış.")
    if ad in DEGISEN and rc == yeni:
        return "taşı"
    if ad == "9" and kod == "L001":
        # Kaynak çizimi de adı içerir. Yalnız hata başlığı kanıttır.
        baslik, = (s for s in ileti.splitlines() if s.startswith("hata[L001]:"))
        if re.search(r"\bpaket\b", baslik):
            return "taşı"
    if (ad == "13" and kod.startswith("P")) or (ad == "15" and kod == "T007"):
        return "taşı"
    if (rc, kod) != (eski, RET.get(ad, "")):
        raise ValueError(f"{ad} beklenmeyen sonuç. Çıkış {rc}, {ileti}")
    return "koru" if ad in SABIT else "bekliyor"


def satirlar():
    baslik, *veri = TABLO.read_text(encoding="utf-8").splitlines()
    if baslik.split("\t") != ["karar", "program", "eski_rc", "yeni_rc"]:
        raise ValueError("Bekleyen tablosunun başlığı değişti.")
    gorulen = set()
    for s in veri:
        ad, kaynak, eski, yeni = s.split("\t")
        if ad in gorulen or not kaynak.strip():
            raise ValueError(f"{ad} yinelenen veya boş örnek.")
        gorulen.add(ad)
        yield ad, kaynak.replace("\\n", "\n"), int(eski), int(yeni)
    if gorulen != DEGISEN | RET.keys() | SABIT:
        raise ValueError("Bekleyen kararlar veya sınır örnekleri eksik ya da fazla.")


def ornekleri_sina(kontrol, gramer):
    notlar = NOTLAR.read_text(encoding="utf-8")
    if notlar.count(BASLIK) != 1:
        raise ValueError("Bekleyen kuralların sürüm notu eksik.")
    bolum = notlar.split(BASLIK)[1].split("\n##", 1)[0]
    ciftler = re.findall(r"^\| `([^`]+)` \| `([^`]+)` \| ", bolum, re.M)
    tasi = []
    adet = len(ciftler)
    for ad, kaynak, eski, yeni in satirlar():
        with tempfile.TemporaryDirectory(dir="build") as td:
            d = Path(td)
            s = durum(ad, eski, yeni, kontrol(kaynak, d))
            if s == "taşı":
                tasi.append(f"{ad} bekleyen artık geçerli, satırı taşı")
            if s == "koru":
                continue
            once, sonra = next(((a, b) for a, b in ciftler if a in kaynak), ("", ""))
            if once == sonra or kaynak.count(once) != 1:
                raise ValueError(f"{ad} sürüm notunda tek bir taşıma örneği gerektiriyor.")
            ciftler.remove((once, sonra))
            oneri = kaynak.replace(once, sonra)
            if ad in {"11", "12", "13"} and (gramer.tani(kaynak) or not gramer.tani(oneri)):
                raise ValueError(f"{ad} dilbilgisi önceki yazımı reddedip öneriyi kabul etmeli.")
            rc, _, ileti = kontrol(oneri, d)
            if rc:
                raise ValueError(f"{ad} önerisi reddedildi. {ileti}")
    if ciftler:
        raise ValueError(f"Örneksiz geçişler {ciftler}")
    if tasi:
        raise ValueError("\n".join(tasi))
    print(f"171 B geçti. 9 karar, {adet} kabul edilen öneri, "
          f"{len(SABIT)} sınır örneği.")
