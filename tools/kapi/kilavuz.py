"""Kılavuzdaki menü, kabuk başvurusu ve örnek oturumları denetle."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/codex"))
from dalga27_kilavuz import KILAVUZ, dogrula
from dalga27_yardim import tablo, uret as kabuk_verisi, VERI as KABUK_YARDIMI
from dalga32_kilavuz_indeks import denetle as konuk_yardimi
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/belge"))
import kullanici

BETIK = re.compile(r"^```betik\n# (/ram/\w+\.ks)\n(.*?)^```$", re.M | re.S)


def uygulamalar(metin):
    menu = Path("drivers/uygulama/masa_menu.kem").read_text(encoding="utf-8")
    kaynak = menu.split("işlev menu_ad(", 1)[1].split("işlev menu_esit(", 1)[0]
    adlar = dict(re.findall(r'kimlik\s*==\s*(MENU_\w+)\s*\{\s*ver "([^"]+)"', kaynak))
    sabitler = set(re.findall(r"genel sabit (MENU_\w+):", menu))
    if not sabitler or sabitler != adlar.keys():
        raise ValueError(f"Menü tanımı eksik: {sabitler ^ adlar.keys()}")
    for ad in ("MENU_KAPAT", "MENU_UYKU", "MENU_YENIDEN"):
        del adlar[ad]
    govde = metin.split("## Uygulamalar\n", 1)[1].split("\n### ", 1)[0]
    liste = re.findall(r"^\| ([^|]+?) \| [^|]+ \|$", govde, re.M)
    if liste[:1] != ["Uygulama"] or sorted(liste[1:]) != sorted(adlar.values()):
        raise ValueError(f"Uygulama tablosu eksik, fazla veya tekrarlı: {liste}")
    return len(adlar)


def betikler(metin):
    """Betik bloklarını, açıklama satırında yazan kayıt yoluna göre ver."""
    bloklar = {yol: f"# {yol}\n{govde}" for yol, govde in BETIK.findall(metin)}
    if len(bloklar) != len(BETIK.findall(metin)):
        raise ValueError("Yinelenen betik adı")
    for yol in bloklar:
        if f"\n> calistir {yol}\n" not in metin:
            raise ValueError(f"Çalıştırılmayan betik: {yol}")
    return bloklar


def oturumlar(metin):
    # İlk çift eski komut kâhiniyle de sınanır. Diğer oturumlarda istem satırları
    # komuttur. Bir sonraki isteme kadar boş çıktı da dahil her bayt anlamlıdır.
    ilk = re.fullmatch(r"(.*?)```text\n([^\n]+)\n```\n```cikti\n([^\n]+)\n```(.*)", metin, re.S)
    if not ilk:
        raise ValueError("İlk komut ve çıktısı eksik")
    yield ilk[2], ilk[3]+"\n"
    # Betikler imajın veri dizininde hazır bulunur; okurun kaydettiği yere kopyalanır.
    kalan = BETIK.sub("", ilk[1]+ilk[4])
    for yol in betikler(metin):
        yield f"kopyala /diskler/usb0p2/veri/{Path(yol).name} {yol}", ""
    oturum = re.compile(r"^```oturum\n(.*?)^```$", re.M | re.S)
    if "```" in oturum.sub("", kalan):
        raise ValueError("İşaretsiz veya yarım kod bloğu")
    for blok in oturum.findall(kalan):
        if not blok.startswith("> "):
            raise ValueError(f"İstem eksik: {blok}")
        for parca in re.split(r"^> ", blok, flags=re.M)[1:]:
            komut, _, cikti = parca.partition("\n")
            if not komut.strip():
                raise ValueError("Boş komut")
            yield komut, cikti


def hata_ornekleri(metin):
    tablo = metin.split("| Durum | Komutlar | Kabuk yanıtı |\n|---|---|---|\n", 1)[1]
    satirlar = tablo.split("\n\n", 1)[0].splitlines()
    tek = {"cat", "sil", "mkdir", "rmdir"}
    cift = {"cp", "kopyala", "mv", "tasi", "yaz"}
    kaynak = (tek | cift | {"ls", "cd", "du"}) - {"mkdir", "yaz"}
    if len(satirlar) != 3:
        raise ValueError("Dosya hataları tablosu eksik veya fazla")
    for satir, grup in zip(satirlar, (tek, cift, kaynak)):
        m = re.fullmatch(r"\| [^|]+ \| (`\w+`(?:, `\w+`)*) \| `(HATA [^`]+)` \|", satir)
        if not m:
            raise ValueError(f"Geçersiz hata satırı: {satir}")
        adlar = re.findall(r"`(\w+)`", m[1])
        if sorted(adlar) != sorted(grup):
            raise ValueError(f"Hata örneği eksik veya tekrarlı: {satir}")
        for ad in adlar:
            if grup == kaynak:
                hedef = " /ram/hedef" if ad in cift else ""
                yield ad + " /ram/yok" + hedef, m[2]+"\n"
            else:
                yield ad, m[2]+"\n"
                if grup == cift:
                    yield ad+" /ram/yok", m[2]+"\n"


def yardimi_denetle():
    if KABUK_YARDIMI.read_bytes() != kabuk_verisi(tablo()):
        raise ValueError("Kabuk yardımı kılavuzdan farklı")
    konuk_yardimi()


def denetle():
    metin = KILAVUZ.read_text(encoding="utf-8")
    eski = Path("tests/drivers/belge/kabuk.txt").read_text(encoding="utf-8")
    sayilar = dogrula(eski)
    dogrula(metin)
    yardimi_denetle()
    kullanici.uret()
    emirler = list(oturumlar(metin))
    if len(emirler) < 2:
        raise ValueError("Kabuk oturumları eksik")
    emirler.extend(hata_ornekleri(metin))
    print(f"Kılavuz: {len(tablo())} komut, {uygulamalar(metin)} uygulama, "
          f"{len(emirler)} girdi, önceki kâhinlerde {sayilar[0]} blok")
    return emirler


if __name__ == "__main__":
    denetle()
