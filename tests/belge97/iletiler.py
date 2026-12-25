"""Hata sabitlerini ve çalışma anında birleştirilen ileti parçalarını listele."""
import csv
from pathlib import Path
import re

TABLO = Path(__file__).with_name("ileti.tsv")
# Yorum başlangıcı bir URL'nin ortasında da bulunabilir.
SOZCUK = re.compile(r'"((?:[^"\\]|\\.)*)"|//.*|\'(?:\\.|[^\'\\])*\'')
BAGLAM = re.compile(r"(?:\b\w*hata\w*\s*\(|[.]ileti\s*=|\b(?:sorun|uyari)\s*=)")
BELIRTI = re.compile(
    r"hata|uyar[ıi]|eksik|ge[cç]ers[iı]z|yeters[iı]z|bulunamad|[ıiuü]lamad|"
    r"ba[sş]ar[ıi]s[ıi]z|s[ıi]n[ıi]r[ıi]|zaman a[sş][ıi]m|bozuk|redded|gerekli| yok\b| dolu\b", re.I)


def yollar():
    for ad in ("test/kullanici", "drivers/kabuk", "drivers/uygulama",
               "runtime/kullanici", "runtime/mimari/x86_64/kullanici"):
        yield from sorted(Path(ad).rglob("*.kem"))
    for ad in ("kem_os_x86_kabuk", "kem_os_kabuk_ikame", "kem_os_vfs_ortak", "kem_os_x86_vfs_ortak"):
        yield Path("test/ornekler", ad + ".kem")
    yield Path("runtime/mimari/arm64/kem_vfs_hw.kem")


def sabitler(kaynak):
    for no, satir in enumerate(kaynak.splitlines(), 1):
        for m in SOZCUK.finditer(satir):
            if not m[1]:
                continue
            on = satir[:m.start()].rsplit(";", 1)[-1]
            tur = "hata yolu" if BAGLAM.search(on) else "aday" if BELIRTI.search(m[1]) else "diğer"
            yield no, tur, m[1]


def dogrula(iletiler):
    gorulen = set()
    for satir in TABLO.read_text(encoding="utf-8").splitlines()[1:]:
        yol, eski, yeni = satir.split("\t")
        mevcut = iletiler[Path(yol)]
        if eski in gorulen or eski in mevcut or yeni not in mevcut or ". " not in yeni:
            raise ValueError(f"İleti değişmiş veya yinelenmiş: {satir}")
        gorulen.add(eski)
    if len(gorulen) != 60:
        raise ValueError(f"İleti sayısı farklı: {len(gorulen)}")
    return len(gorulen)


def envanter(dizin):
    # Filtre dışında kalan sabitleri de sakla. Dilimlenmiş iletiler ve
    # arayüz durumları için okur dosya ve satırdan gerçek yolu bulabilsin.
    iletiler = {}
    adet = 0
    with (dizin / "iletiler.tsv").open("w", encoding="utf-8", newline="") as f:
        yaz = csv.writer(f, delimiter="\t", lineterminator="\n")
        yaz.writerow(["dosya", "satır", "bağlam", "metin"])
        for yol in yollar():
            degerler = set()
            for no, tur, s in sabitler(yol.read_text(encoding="utf-8")):
                yaz.writerow([yol, no, tur, s])
                degerler.add(s)
                adet += tur != "diğer"
            iletiler[yol] = degerler
    print(f"İletiler: {len(iletiler)} kaynak, {adet} aday, {dogrula(iletiler)} düzeltme")
    return iletiler
