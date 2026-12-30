"""Aynı kaynak bozmalarına karşı örneklerin ayırt etme gücünü ölç."""
from pathlib import Path
from tempfile import TemporaryDirectory

from kosum import belge, calistir, derle

# Her eşleşme yalnız adı verilen genel işlevin gövdesinde aranır.
DEGISIM = {
    "bit": [
        ("bit_say", "ver 0 - 1;", "ver 0;"),
        ("onde_sifir", "ver 32;", "ver 31;"),
    ],
    "dizi": [
        ("dilimle", "b < 0 { b = 0;", "b < 0 { b = 1;"),
        ("dilimle", "s > n { s = n;", "s > n { s = n - 1;"),
    ],
    "zaman": [
        ("artik_yil_mi", "% 400 == 0", "% 400 == 1"),
        ("artik_yil_mi", "% 100 == 0", "% 100 == 1"),
    ],
    "arama": [
        ("ikili_ara", "ver değer(orta);", "ver değer(orta + 1);"),
        ("ikili_ara", "ver hiç;", "ver değer(0);"),
    ],
    "metin": [
        ("sarmala", "ver değer(s);", "ver hiç;"),
        ("sarmala", "ver hiç;", "ver değer(s);"),
    ],
    "sayisal": [
        ("dizi_ortalama", "ver ortalama64(xs, n) olarak tam32;", "ver dizi_toplam(xs);"),
        ("dizi_ortalama", "ver 0;", "ver 1;"),
    ],
}


def boz(kod, ad, eski, yeni):
    bas = kod.index("genel işlev " + ad)
    son = kod.index("\n}", bas)
    govde = kod[bas:son]
    if govde.count(eski) != 1:
        raise ValueError(f"{ad} eşleşme tekil değil")
    return kod[:bas] + govde.replace(eski, yeni) + kod[son:]


def sonuc(d, m, o, kaynak):
    # Her derleme yeni bir yolda. Önce aynı içe aktarma ile sağlam kopya sınanır.
    with TemporaryDirectory(dir=d) as td:
        dizin = Path(td)
        (dizin / "denek.kem").write_text(kaynak, encoding="utf-8", newline="")
        kod = o.kod.replace(f"kullan {m.ad}::*;", "kullan denek::*;")
        if kod == o.kod:
            raise ValueError("Örnek geçici modüle bağlanmadı")
        r = calistir(derle(dizin, kod), False)
        if r.returncode or r.stderr:
            raise ValueError(f"{o.baslik} geçersiz koşum {r.returncode} {r.stderr}")
        return r.stdout.replace(b"\r\n", b"\n")


def olc(ms, ekler):
    sayim = {}
    with TemporaryDirectory(dir="build", prefix="tur260-") as d:
        for m in ms:
            modul = m.yol.stem
            if m.kripto or modul not in DEGISIM:
                continue
            kod = belge.oku(m.yol).partition(belge.AYRAC)[0]
            for ad, eski, yeni in DEGISIM[modul]:
                anahtar = modul, ad, eski
                sayim[anahtar] = set()
                for o in m.ornekler:
                    if not o.kullanim("işlev", ad):
                        continue
                    if sonuc(d, m, o, kod) != o.cikti.encode():
                        raise ValueError(f"{o.baslik} sağlam kopya farklı")
                    if sonuc(d, m, o, boz(kod, ad, eski, yeni)) != o.cikti.encode():
                        sayim[anahtar].add(ekler.get(o.baslik, 1))
    for tur in (1, 2, 3):
        adet = {m: sum(bool(t) and min(t) <= tur for (mod, _, _), t in sayim.items() if mod == m)
                for m in DEGISIM}
        print(tur, adet, sum(adet.values()), "/", len(sayim))
    return sayim


EKLER = {
    "Bulunamayan hedef ile sıfırıncı indis": 3,
    "Boş metni seçimliğe çevirme": 3,
    "Boş dizi ile sıfır ortalamayı ayırma": 3,
    "Sıfır ve negatif girdileri ayırma": 2,
    "İki ucu da taşan kesit": 2,
    "Yüzyıl başında şubat": 2,
}


if __name__ == "__main__":
    sayim = olc(belge.moduller(), EKLER)
    if len(sayim) != 12 or not all(sayim.values()):
        raise SystemExit("Eksik veya sessiz bozma")
