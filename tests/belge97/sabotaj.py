"""Önce gerçek girdileri kabul et, sonra tek değişiklik için belirli hatayı ara."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path.extend(str(KOK / ad) for ad in ["tools/belge", "tools/kapi"])
import abi
import alt_komutlar
import belge_baglari
import iletiler
import secenekler
import yedi_gorev


def reddet(etiket, neden, islem, *args):
    try:
        with redirect_stdout(StringIO()):
            islem(*args)
    except ValueError as hata:
        if not str(hata).startswith(neden):
            raise
        print(f"Sabotaj {etiket} reddedildi ({neden})")
    else:
        raise AssertionError(f"Sabotaj kabul edildi: {etiket}")


def degistir(metin, eski, yeni):
    if metin.count(eski) != 1:
        raise ValueError(f"Tekil bozma noktası bulunamadı: {eski!r}")
    return metin.replace(eski, yeni)


def kos(dizin):
    belge = abi.oku(secenekler.KILAVUZ)
    sis = abi.oku(abi.BELGE)
    notlar = abi.oku("belgeler/Surum_Notlari_1.0.md")
    hedefler = belge_baglari.tarifleri_oku(KOK, "Makefile")
    with redirect_stdout(StringIO()):
        secenekler.denetle(belge)
        yedi_gorev.adimlar(belge)
        abi.denetle(sis, dizin)
        ileti = iletiler.envanter(dizin)
        belge_baglari.surum(notlar, hedefler)

    reddet("oturum", "Yedi adımda eksik", yedi_gorev.adimlar,
           degistir(belge, "`yaz not.txt ilk`", ""))
    satir, = re.findall(r"^\| `echo` \| .+$", belge, re.M)
    reddet("komut", "Komutlar:", secenekler.denetle, degistir(belge, satir, ""))
    reddet("fazla komut", "Komutlar:", secenekler.denetle, belge + "\n| `bilinmeyen97` | yok |\n")
    reddet("seçenek", "ls:", secenekler.denetle, degistir(belge, "ls --renk [yol]", "ls --yok [yol]"))
    eksik = "kılavuzda olmayan alt komut"
    reddet("rota sil", "rota: "+eksik, secenekler.denetle, degistir(belge, "rota sil", "rota yok"))
    reddet("ayna ayir", "ayna: "+eksik, secenekler.denetle, degistir(belge, "ayna ayir", "ayna yok"))
    reddet("ayarlar denetle", "ayarlar: "+eksik, secenekler.denetle,
           degistir(belge, "ayarlar denetle", "ayarlar yok"))
    reddet("kur ortak", "kur: "+eksik, secenekler.denetle, degistir(belge, "kur ortak", "kur yok"))
    ag = abi.oku("belgeler/KEMGU_OS_Ag.md")
    ag = degistir(ag, "ag tcp sessiz", "ag tcp yok")
    reddet("ağ sayfası", f"ag: {eksik} ['tcp sessiz']", alt_komutlar.denetle, None, None, lambda _: ag)
    # Belge aynı kalıp kaynağa alt komut eklenince de kırmızı olmalı.
    kabuk = abi.oku(alt_komutlar.KABUK)
    kabuk = degistir(kabuk, 'eğer bm_esit(arg,"tcp profil") {',
                     'eğer bm_esit(arg,"tcp yeni97") { } eğer bm_esit(arg,"tcp profil") {')
    yeni_alt = alt_komutlar.Kaynak(kabuk, abi.oku(alt_komutlar.ORTAK)).alt_komutlar()
    reddet("kaynakta yeni alt komut", f"ag: {eksik} ['tcp yeni97']", alt_komutlar.denetle, None, yeni_alt)

    p = Path("test/kullanici/grep.kem")
    kaynak = abi.oku(p)
    eski, = [s for s in ileti[p] if s.startswith("HATA grep Desen")]
    bozuk = kaynak.replace(eski, eski[:-1] + "!")
    ileti[p] = {s for _, _, s in iletiler.sabitler(bozuk)}
    reddet("ileti", "İleti değişmiş", iletiler.dogrula, ileti)

    for ad, eski, yeni in [("numara", "| 41 | ac |", "| 42 | ac |"),
                           ("ad", "| 41 | ac |", "| 41 | yaz |"),
                           ("girdi", "| Yol, kip | Dosya tanımlayıcısı |", "| kip, Yol | Dosya tanımlayıcısı |"),
                           ("dönüş", "| 40 | abi_surumu | 0 | | 2 |", "| 40 | abi_surumu | 0 | | 3 |"),
                           ("hata", "| -3 | ESRCH |", "| -4 | ESRCH |")]:
        reddet(ad, "ABI hata satırı" if ad == "hata" else "ABI cagri satırı",
               abi.denetle, degistir(sis, eski, yeni), dizin)
    # Yalnız belgeyi karşılaştıran bir kâhin, kaynaktaki bu değişikliği kaçırır.
    dallar = {}
    with redirect_stdout(StringIO()):
        tablo = list(abi.tablo(dallar))
        abi.donusler(dallar, tablo, dizin)
    (yol, dal), = dallar[42]
    dallar[42] = [(yol, degistir(dal, "ver kv_abi_dosya(b,num,a,0,0);", "ver 5;"))]
    reddet("çekirdek dönüşü", "kapat: beklenen 0", abi.donusler, dallar, tablo, dizin)
    reddet("sürüm", "Kapısı olmayan", belge_baglari.surum,
           degistir(notlar, "`make calistir_kilavuz`", ""), hedefler)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        kos(Path(td))
