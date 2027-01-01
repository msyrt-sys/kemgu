"""İlk okuma yolunda metni, sayımları ve kaynak bağlantılarını karşılaştır."""
from pathlib import Path
import re
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path("tools/belge").resolve())]
from kitap import kirmizi
from kitaplik import envanter
from dil_uret import anahtarlar
from tani_dizini import tani_metinleri

BELGE = Path("belgeler")
KITAP = BELGE / "kitap"
ILK = BELGE / "Ilk_Gun.md"
MASA = BELGE / "kullanici/masa_turu.md"


def oku(p):
    return p.read_text(encoding="utf-8")


def duz(s, cizelge=False):
    s = re.sub(r"```.*?```|<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"`[^`\n]+`", "kod", s)
    if cizelge:
        return s
    return re.sub(r"^(?:[|#<!].*|.*\|.*)$", "", s, flags=re.M)


def cumle(s):
    for c in re.split(r"(?<=[.!?])\s+|\n\s*\n", duz(s)):
        n = len(re.findall(r"\b\w+\b", c))
        if n > 18:
            raise ValueError(f"Uzun cümle ({n}) {c}")


def terimler(s, sozluk):
    # Başlık ve çizelgeleri de tara. Dil tanımı çapalarını ve tanı kodlarını ayır.
    adlar = set(re.findall(r"(?<![\w-])(?:[A-Z]{2,}(?:-?\d+)?)(?![\w-])", duz(s, cizelge=True)))
    adlar -= {"KEMGU", "DT"}
    eksik = adlar - tani_metinleri().keys() - set(re.findall(r"\*\*([A-Z0-9_-]+)\*\*(?= [^\n]{8,})", sozluk))
    if eksik:
        raise ValueError(f"Terim açıklaması eksik {sorted(eksik)}")
    return len(adlar - tani_metinleri().keys())


def sayilar(s, dersler):
    islev = list(envanter())
    ek = sum(p.endswith(".in") for p, _ in islev)
    for ad, n in [
        ("bölüm", len(dersler)), ("alıştırma", oku(KITAP / "cozumler.md").count('<a id="ders-')),
        ("anahtar sözcük", len(anahtarlar())), ("tanı kodu", len(tani_metinleri())),
        ("genel işlev", len(islev) - ek), ("şablon işlevi", ek),
    ]:
        if re.findall(rf"\b(\d+) {ad}\b", s) != [str(n)]:
            raise ValueError(f"Bayat sayı {ad} {n}")


def dizin(s, dersler, cozumler):
    tablo = s.partition("## Nasıl yaparım?")[2].partition("\n## ")[0]
    yollar = set(re.findall(r"\(([0-9]{2}-[\w-]+\.md)#", tablo))
    if yollar != {p.name for p in dersler}:
        raise ValueError("Ders bağlantısı eksik")
    alistirmalar = []
    for no, yol in enumerate(dersler, 1):
        hedef = [f"ders-{no:02d}-{j}" for j in range(1, 4)]
        if re.findall(r"cozumler\.md#(ders-[\d-]+)", oku(yol)) != hedef:
            raise ValueError(f"Alıştırma bağlantısı farklı {yol}")
        alistirmalar.extend(hedef)
    if re.findall(r'<a id="(ders-[\d-]+)"', cozumler) != alistirmalar:
        raise ValueError("Çözüm sırası farklı")
    print(len(yollar), "ders bağlantısı,", len(alistirmalar), "sıralı çözüm")


def kararlar(s):
    kayit = oku(Path("docs/drivers/codex171_kararlar.tsv")).splitlines()[1:]
    capalar = [satir.split("\t")[2] for satir in kayit]
    if re.findall(r"\(dil/KEMGU_Dil_Tanimi_1.0.md#([\w-]+)\)", s) != capalar:
        raise ValueError("Dil kararı bağlantıları eksik veya sırasız")


def masa(s):
    bolumler = re.split(r"^## ", s, flags=re.M)
    ilk = oku(MASA.with_name("ilk_gun.md"))
    tuslar = oku(MASA.with_name("kisayollar.md"))
    # Açılış dizisi ve altı uygulama. Enter'ın bağlamı her bölümde değişir.
    adimlar = [
        ("Masaüstü", ["Alt+F1", "Enter", "Alt+Tab", "Alt+F4"]),
        ("Terminal", ["Enter", "PgUp", "PgDn"]),
        ("Dosyalar", ["F4", "Backspace"]),
        ("Düzenle", ["Ctrl+S", "Enter"]),
        ("Görüntüleyici", ["Enter", "+", "0"]),
        ("Ayarlar", ["F2", "F3", "F10", "Del", "Esc", "Enter"]),
        ("Görev yöneticisi", ["Esc"]),
    ]
    # Fare olmadan kullanım ve klavye düzeni uygulama adımı değildir.
    bolumler = bolumler[:1] + [b for b in bolumler if re.match(r"\d+\. ", b)]
    # Yalnız turda anlatılan tuşlar kısayol çizelgesinde aranır.
    turda = {"Ayarlar": {"F10", "Del", "Esc", "Enter"}}
    if len(bolumler) != len(adimlar):
        raise ValueError("Uygulama sayısı farklı")
    for i, (ad, dizi) in enumerate(adimlar):
        bolum = bolumler[i]
        if re.findall(r"\*\*(.+?)\*\*", bolum) != dizi:
            raise ValueError(f"Uygulama veya tuş farklı {ad}")
        if i:
            baslik = f"## {ad}\n"
            if not bolum.startswith(f"{i}. {ad}") or baslik not in ilk:
                raise ValueError(f"Uygulama başlığı eksik {ad}")
            kaynak = ilk.split(baslik)[1].split("\n## ")[0]
            if any(f"**{t}**" not in kaynak for t in dizi if t not in turda.get(ad, ())):
                raise ValueError(f"İlk gün ile tuşlar farklı {ad}")
        for t in dizi:
            if t == "Enter" and i:
                continue
            if not any((not i or ad in satir) and t in satir for satir in tuslar.splitlines()):
                raise ValueError(f"Kısayol yok {ad} {t}")
    terminal(s, oku(Path("test/kullanici/masaustu.kem")))


def terminal(s, kaynak):
    """Turdaki Terminal bloğunu masaüstü kaynağının kendi yanıtlarıyla karşılaştır."""
    govde = kaynak.partition("işlev term_komut(")[2].partition("\n}")[0]
    yardim = re.findall(r'term_satir\(t,"([^"]*)"\);', govde.partition('"yardim") {')[2].partition("ver;")[0])
    blok, = re.findall(r"```terminal\n(.*?)```", s, re.S)
    adimlar = re.findall(r"> (\S+)(.*)\n((?:[^>].*\n)*)", blok)
    if not yardim or [ad for ad, _, _ in adimlar] != ["echo", "yardim"]:
        raise ValueError("Terminal adımları farklı")
    for ad, arg, yanit in adimlar:
        # echo yanıtı argümanın kendisidir. yardim argüman almaz.
        if yanit.splitlines() != ([arg.strip()] if ad == "echo" else yardim) or (ad == "yardim" and arg):
            raise ValueError(f"Terminal yanıtı farklı {ad}")


def secenekler(s, kaynak):
    """Ders 13'ün seçenek bölümü derleyicinin yardım metniyle aynı adları içermeli."""
    kalip = r"--[a-z]+(?:-[a-z]+)*"
    yardim = {b for satir in re.findall(r'^.*"  --.*$', kaynak, re.M) for b in re.findall(kalip, satir)}
    bolum = s.partition("## Derleyicinin seçenekleri\n")[2].partition("\n## ")[0]
    if not yardim or yardim ^ set(re.findall(kalip, bolum)):
        raise ValueError(f"Derleyici seçenekleri farklı {sorted(yardim ^ set(re.findall(kalip, bolum)))}")


if __name__ == "__main__":
    dersler = sorted(KITAP.glob("[0-9]*.md"))
    yollar = [Path("README.md"), BELGE / "BASLAMAK.md", BELGE / "kurulum/README.md",
              MASA.with_name("ilk_gun.md"), ILK, MASA, *dersler]
    sozluk = oku(ILK)
    tur = oku(MASA)
    for yol in yollar:
        try:
            cumle(oku(yol))
        except ValueError as hata:
            raise ValueError(f"{yol} {hata}") from hata
    adet = terimler("\n\n".join(map(oku, yollar)), sozluk)
    sayilar(sozluk, dersler)
    baslangic = oku(dersler[0])
    cozumler = oku(KITAP / "cozumler.md")
    dizin(baslangic, dersler, cozumler)
    kararlar(sozluk)
    masa(tur)
    araclar, derleyici = oku(KITAP / "13-araclar.md"), oku(Path("selfhost/codegen.kem"))
    secenekler(araclar, derleyici)
    print(len(yollar), "metin,", adet, "kısaltma, altı sayı, karar bağlantıları ve 17 tuş adımı")
    kirmizi(lambda: secenekler(araclar.replace("--birim-modul", "--modul"), derleyici), "Derleyici seçenekleri")
    kirmizi(lambda: cumle("söz " * 19), "Uzun cümle")
    kirmizi(lambda: terimler("LLVM", sozluk.replace("**LLVM**", "LLVM")), "Terim açıklaması")
    kirmizi(lambda: sayilar(sozluk.replace("22 bölüm", "18 bölüm"), dersler), "Bayat sayı")
    kirmizi(lambda: kararlar(sozluk.replace("#atama-etkisi", "#eski")), "Dil kararı")
    kirmizi(lambda: masa(tur.replace("**Ctrl+S**", "**Ctrl+Z**")), "Uygulama veya tuş")
    kirmizi(lambda: masa(tur.replace("echo merhaba", "echo başka")), "Terminal yanıtı")
    kirmizi(lambda: masa(tur.replace("> yardim", "> yardim pwd")), "Terminal yanıtı")
    kirmizi(lambda: masa(tur.replace("calistir ssh", "calistir bul ssh")), "Terminal yanıtı")
    kirmizi(lambda: masa(tur.replace("> yardim", "> dizin")), "Terminal adımları")
    kirmizi(lambda: masa(tur.replace("**Alt+F4**", "**Alt+Tab**")), "Uygulama veya tuş")
    kirmizi(lambda: masa(tur.replace("**F3**", "**F2**")), "Uygulama veya tuş")
    kirmizi(lambda: masa(tur.split("## 6.")[0]), "Uygulama sayısı")
    kirmizi(lambda: masa(tur.replace("2. Dosyalar", "2. Ayarlar")), "Uygulama başlığı")
    kirmizi(lambda: terimler("| ABC |", sozluk), "Terim açıklaması")
    kirmizi(lambda: dizin(baslangic.replace("22-cekirdek.md", "21-rust.md"), dersler, cozumler),
            "Ders bağlantısı")
    kirmizi(lambda: dizin(baslangic, dersler, cozumler.replace("ders-22-3", "ders-22-2")),
            "Çözüm sırası")
