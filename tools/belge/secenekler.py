"""Yardım üreticisinden bağımsız olarak seçenekleri komut başına eşleştir."""
from collections import defaultdict
from pathlib import Path
import re

import alt_komutlar
import kullanici

KILAVUZ = Path("belgeler/KEMGU_OS_Kullanici_Kilavuzu.md")
BAYRAK = r"-{1,2}[a-zA-Z][a-zA-Z0-9_-]*"
# Tek dağıtıcıdaki seçeneklerin sahibi. Atanmamış yeni bir sabit de hatadır.
ORTAK = {
    "ls": "--renk", "bag": "-s", "rm": "-r", "cp": "--ilerleme",
    "find": "-name -ad -tip -tur -boyut -yeni", "bul": "-ad -tip -tur -boyut -yeni",
    "koşul": "-f -d", "arsiv": "--sakli --deflate",
    "zip": "--deflate", "cozumle": "--aaaa --ters", "gizli": "--kip",
    "mavlink": "--hedef --kip --kaydet --ham", "kilavuz": "--kok", "tarih": "-I",
}
BETIK = {"koşul": "-eq -ne -lt -le -gt -ge"}   # iki mimarinin ve terminalin ortak yorumlayıcısı
X86 = {
    "izle": "-r", "cp": "-r", "oldur": "-DURDUR -SURDUR -SONLANDIR -KULLANICI1",
    "ls": "-l --renk", "fsck": "--onar",
    "kur": "--liste --sil --evet --sifreli --onayla", "geri_yukle": "--degistir",
    "yedekle": "--artimli --deflate", "guncelle": "--denetle",
    "bicimle": "--metin --ham", "iz": "-c", "calistir": "-e -x", "ps": "-kaynak",
    "bagla": "--yazilabilir", "donanim": "--json", "indir": "--bildirim",
}
ARM = {"ls": "-l", "cp": "-r", "calistir": "-e", "wc": "-l -w -c", "indir": "-k --devam",
       "head": "-n", "tail": "-n", "oldur": "-DURDUR -SURDUR -SONLANDIR -KULLANICI1"}
KISA = {"grep": "k", "sort": "b|metin_bayt\\(s,1\\)", "uniq": "b", "kes": "ad", "say": "k"}
TAKMA = {"ara": "grep", "sirala": "sort", "tekil": "uniq", "bas": "head", "son": "tail"}
# Başka programa iletilen parametreler. Hedef programda ayrıca denetlenir.
IC = {"masaustu": {"--sayfa", "--okuyucu", "--okuyucu-post", "--okuyucu-etiket",
                    "--check", "--llvm", "--betik"}, "kemgu": {"--checkdump"}}


def esit(ad, kaynak, belge):
    if kaynak != belge:
        raise ValueError(f"{ad}: eksik {sorted(kaynak-belge)}, fazla {sorted(belge-kaynak)}")


def sabitler(s):
    return set(re.findall(r'"(' + BAYRAK + r')"', s))


def kaynak():
    sonuc = defaultdict(set)
    for yol, sahip in [("test/ornekler/kem_os_vfs_ortak.kem", ORTAK),
                       ("test/ornekler/kem_os_betik.kem", BETIK),
                       ("test/ornekler/kem_os_x86_kabuk.kem", X86),
                       ("runtime/mimari/arm64/kem_vfs_hw.kem", ARM)]:
        s = kullanici.oku(yol)
        bulunan = sabitler(s)
        bulunan.update(re.findall(r'bm_esit\(arg,"(?:izle|rapor) (' + BAYRAK + ')"', s))
        esit(yol, bulunan, set(" ".join(sahip.values()).split()))
        for ad, dizi in sahip.items():
            sonuc[ad].update(dizi.split())
    for p in Path("test/kullanici").glob("*.kem"):
        ad = p.stem
        s = p.read_text(encoding="utf-8")
        sec = sabitler(s)
        if ad in IC:
            if not IC[ad] <= sec:
                raise ValueError(f"{ad}: iç seçenek listesi bayat")
            sec -= IC[ad]
        if ad in KISA:
            govde = s.split("işlev kullanici_main(", 1)[1]
            for kod in re.findall(rf"\b(?:{KISA[ad]})\s*==\s*(\d+)", govde):
                sec.add("-" + chr(int(kod)))
        if sec:
            sonuc["baslat" if ad == "masaustu" else ad].update(sec)
    for ad in ("fark", "diff"):
        sonuc[ad].update(sabitler(kullanici.oku("runtime/mimari/x86_64/kullanici/kem_fark.kem")))
    for ad in ("head", "tail"):
        s = kullanici.oku("runtime/kullanici/x86_64/kem_metin_arac.kem")
        sonuc[ad].update(sabitler(s.split("işlev mt_sayili_girdi(", 1)[1].split("\n}", 1)[0]))
    for ad, asil in TAKMA.items():
        sonuc[ad].update(sonuc[asil])
    return sonuc


def denetle(metin=None):
    kullanici.komutlar()
    if metin is None:
        metin = KILAVUZ.read_text(encoding="utf-8")
    tablo = metin.split("## Kabuk komut başvurusu\n", 1)[1]
    satirlar = re.findall(r"^\| `([\w-]+)` \| ([^|\n]+) \|$", tablo, re.M)
    adlar = {ad for ad, _ in satirlar}
    esit("Komutlar", set(dict(kullanici.yardim.tablo())), adlar)
    if len(adlar) != len(satirlar):
        raise ValueError("Yinelenen komut")
    sec = kaynak()
    esit("Seçenek sahibi", set(sec), adlar & sec.keys())
    for ad, aciklama in satirlar:
        belge = set(re.findall(r"(?<![\w!-])" + BAYRAK, aciklama))
        if ad in KISA or TAKMA.get(ad) in KISA:
            belge = {"-" + h for b in belge for h in b[1:]} if all(
                not b.startswith("--") for b in belge) else belge
        esit(ad, sec.get(ad, set()), belge)
    print("Alt komut: %d komutta %d sözcük kılavuzda" % alt_komutlar.denetle(dict(satirlar)))
    print(f"Başvuru: {len(adlar)} komut, {sum(map(len, sec.values()))} komut/seçenek çifti")


if __name__ == "__main__":
    denetle()
