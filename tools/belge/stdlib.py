"""Genel imzaları KEMGU kaynağından, test bağlarını çağrı yerlerinden çıkar."""

import argparse
import re
from pathlib import Path

CIKTI = Path("belgeler/stdlib/README.md")
GENEL = re.compile(r"^\s*genel\s+(işlev|yapı|çeşit)\s+(?:tekkez\s+)?(\w+)", re.M)


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def temizle(s):
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\"|[^"\n])*"', " ", s, flags=re.S)


def imzalar(kod):
    for m in GENEL.finditer(kod):
        tur, ad = m.groups()
        son = kod.index("{", m.end())
        if tur != "işlev":
            son = kod.index("}", son) + 1
        yield tur, ad, " ".join(kod[m.start() : son].split())


def testler(modul):
    # Birleştirilen kripto ailesinde aynı adlı çekirdek üyesine sarmalayıcı
    # üzerinden ulaşılır. Diğer modüllerde adaş testler birbirini örtemez.
    ad = "kripto" if "kripto/" in modul else Path(modul).stem
    yollar = [Path(f"tests/stdlib/ek/{ad}.kem")]
    yollar.extend(
        sorted(Path("test/stdlib").glob("test_kripto*.kem" if ad == "kripto" else f"test_{ad}.kem"))
    )
    return [(p, temizle(oku(p))) for p in yollar if p.exists()]


def cagiriyor(kod, ad):
    return re.search(rf"\b{ad}\s*\(", kod)


def kanit(tur, ad, kod, test):
    if tur != "işlev":
        if re.search(rf"\b{ad}\b", test):
            return "tip"
        for _, isim, imza in imzalar(kod):
            if re.search(rf"\b{ad}\b", imza) and cagiriyor(test, isim):
                return isim
    elif cagiriyor(test, ad):
        return "çağrı"
    return None


def okunamayanlar(kaynaklar):
    """[D-1141] Genel işlevin döndürdüğü, kapalı alanı olan ve hiçbir genel işlevin almadığı yapılar: dışarıdan içeriğine
    ulaşılamaz. Tutamaç yapıları (`Kilit`, `Regex`) onları alan işlevler olduğu için geçer."""
    hepsi = [i for kod in kaynaklar for i in imzalar(kod)]
    islevler = [imza.rpartition("->") for tur, _, imza in hepsi if tur == "işlev" and "->" in imza]
    for tur, ad, imza in hepsi:
        alanlar = [a for a in imza[imza.index("{") + 1 : -1].split(";") if a.strip()] if tur == "yapı" else []
        ad_re = re.compile(rf"\b{ad}\b")
        if any(not a.strip().startswith("genel ") for a in alanlar) and any(ad_re.search(d) for _, _, d in islevler):
            if not any(ad_re.search(p) for p, _, _ in islevler):
                yield ad


def uret():
    if kapali := list(okunamayanlar(temizle(oku(p)) for p in Path("stdlib").rglob("*.kem"))):
        raise ValueError(f"Dışarıdan okunamayan dönüş yapısı {kapali}")
    bilgi = {}
    for satir in oku("tools/belge/sozlesme.tsv").splitlines():
        anahtar, anlam, hata, maliyet = satir.split("\t")
        if anahtar in bilgi or not all((anlam, hata, maliyet)):
            raise ValueError(anahtar)
        bilgi[anahtar] = anlam, hata, maliyet
    satirlar = [
        "# Standart kütüphane sözleşmeleri",
        "",
        "Üretim komutu `python3 tools/belge/stdlib.py --yaz`. İmzalar kaynaktan gelir. "
        "Anlam, önkoşul ve maliyet girdileri `tools/belge/sozlesme.tsv` içindedir.",
        "",
        "n girdi veya çıktı boyu, m ikinci boyut, k tekrar sayısıdır. Süreler sabit sözcük genişliğinde, "
        "geri çağrı ve işletim sistemi bekleme süresi hariç üst sınırlardır. Ekleme maliyeti amortidir. metin_bayt(s, i) ilk i + 1 baytı tarayabilir. "
        "Genel kurallar her satırda geçerlidir. Taşma sarar, sıfıra tamsayı bölme, geçersiz kaydırma "
        "ve sınır dışı indis panik üretir. Dizi karşılaştırmaları öğenin kendi işleçlerini kullanır.",
        "",
        "Test bağlantısı doğrudan çağrıyı veya tipi kullanan sınamayı gösterir. "
        "`test/stdlib` içinde yalnız tip denetimi yapılan örnekler de vardır. "
        "`ek` programları ayrıca çalıştırılır. Çekirdek çağrıları sifre sarmalayıcısından geçebilir.",
        "",
    ]
    bolumler = "dizi dosya karsilastir kripto matematik metin opsiyonel sayisal sonuc".split()
    satirlar.extend(["Ayrıntılı örnekler için " + ", ".join(f"[{ad}]({ad}.md)" for ad in bolumler)
                     + " belgelerine bakabilirsin.", ""])
    adet = 0
    for p in sorted(Path("stdlib").rglob("*.kem")):
        kod = temizle(oku(p))
        satirlar.extend([f"## [{p.as_posix()}](../../{p.as_posix()})", ""])
        if not GENEL.search(kod):
            satirlar.extend(["Dışa açık bildirim yok.", ""])
            continue
        satirlar.extend(["İmza | Anlam | Hata veya önkoşul | Süre | Test", "---|---|---|---|---"])
        adaylar = testler(p.as_posix())
        for tur, ad, imza in imzalar(kod):
            anahtar = f"{p.stem}.{ad}"
            for t, test in adaylar:
                bag = kanit(tur, ad, kod, test)
                if bag:
                    break
            else:
                raise ValueError(f"Testsiz {p} {ad}")
            anlam, hata, maliyet = bilgi.pop(anahtar)
            satirlar.append(
                f"`{imza}` | {anlam} | {hata} | {maliyet} | [{t.stem}](../../{t.as_posix()}) ({bag})"
            )
            adet += 1
        satirlar.append("")
    if bilgi or not adet:
        raise ValueError(f"Eski sözleşme {list(bilgi)}")
    print(f"Stdlib {adet} bildirim, testsiz 0")
    return "\n".join(satirlar)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    args = p.parse_args()
    metin = uret()
    if args.yaz:
        CIKTI.parent.mkdir(exist_ok=True)
        CIKTI.write_text(metin, encoding="utf-8")
    elif not CIKTI.exists() or oku(CIKTI) != metin:
        raise SystemExit("Bayat envanter. python3 tools/belge/stdlib.py --yaz")
