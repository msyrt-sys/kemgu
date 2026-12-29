"""Dış doğrulayıcıların yayımladığı kayıtları ağ erişimi olmadan değerlendir."""
from collections import defaultdict
from datetime import date
import re
import subprocess

from kanit import Kanit, KOK
from c_son import TABAN

BEKLENEN = {
    "H1.11": "Yayın sorumlusu c-kahin-son etiketinin yayımlanan hedefini kaydetmeli.",
    "H1.14": "CI sorumlusu aynı commit için tohumdan Windows ve Linux koşu kimliklerini kaydetmeli.",
    "H5.11": "G6 koşucusu her main birleşmesi için otomatik açılış günlüğünün satırını kaydetmeli.",
    "H8.3": "Donanım sorumlusu kılavuzla PXE ve USB açılışlarını imaj commit’i ve günlük satırıyla kaydetmeli.",
    "H1.6": "Entegrasyon sorumlusu takım commit’i için G6 kabul günlüğünün satırını kaydetmeli.",
}
KANAL = {"H1.11": {"etiket"}, "H1.14": {"windows-tohum", "linux-tohum"},
         "H5.11": {"main-otomatik-G6"}, "H1.6": {"G6-tam"}}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=KOK, text=True, stderr=subprocess.PIPE).strip()


def birlesmeler(kayitlar, gecmis):
    # Hedef onayının birleşmesinden sonraki hiçbir birleşme eksik kalamaz.
    if not kayitlar or not gecmis:
        return "main geçmişi eksik"
    beklenen = gecmis[::-1]
    if [s["commit"] for s in kayitlar] != beklenen:
        return "main birleşmesi eksik veya sıra yanlış"
    if any(s["sonuc"] != "geçti" for s in kayitlar):
        return "başarısız G6 açılışı"
    return ""


def kayitlar(satirlar):
    gruplar = defaultdict(list)
    gorulen = set()
    for s in satirlar:
        ad, kanal, kaynak = s["id"], s["kanal"], s["kaynak"]
        anahtar = ad, s["commit"], kanal
        if (kanal not in KANAL.get(ad, ()) or anahtar in gorulen
                or not re.fullmatch("[0-9a-f]{40}", s["commit"])
                or date.fromisoformat(s["tarih"]) > date.today()
                or s["sonuc"] not in {"geçti", "kaldı"}
                or (gruplar[ad] and s["tarih"] < gruplar[ad][-1]["tarih"])):
            raise ValueError(f"Geçersiz veya yinelenen dış kayıt {ad}")
        if ad == "H1.11":
            uygun = kaynak == "c-kahin-son"
        elif ad == "H1.14":
            uygun = re.fullmatch(r"[1-9]\d*/[1-9]\d*", kaynak)
        else:
            uygun = re.fullmatch(r"\S+:[1-9]\d*", kaynak)
        if not uygun or (ad != "H1.11" and (ad, kaynak) in gorulen):
            raise ValueError(f"Geçersiz dış kaynak {ad}")
        gorulen.update((anahtar, (ad, kaynak)))
        gruplar[ad].append(s)

    izler = {}
    for ad, grup in gruplar.items():
        son = grup[-1]
        ayni = [s for s in grup if s["commit"] == son["commit"]]
        neden = ""
        if ad == "H1.11":
            try:
                etiket = git("rev-parse", "--verify", "refs/tags/c-kahin-son^{commit}")
                if etiket != TABAN["derleyici"] or etiket != son["commit"]:
                    neden = "etiket son C sürümüne gitmiyor"
            except subprocess.CalledProcessError:
                neden = "yerel etiket bulunamadı"
        elif ad == "H1.14" and {s["kanal"] for s in ayni} != KANAL[ad]:
            neden = "aynı commit için iki CI işi eksik"
        elif ad == "H5.11":
            try:
                liste = git("rev-list", "--first-parent", "--merges", "refs/remotes/origin/main")
                onay = "c7003b9067cb7a894629a3c7f250895cb22fc6f8"
                gecmis = liste.splitlines()
                neden = birlesmeler(grup, gecmis[:gecmis.index(onay)] if onay in gecmis else [])
            except subprocess.CalledProcessError:
                neden = "yerel origin/main bulunamadı"
        if any(s["sonuc"] != "geçti" for s in ayni):
            neden = "dış doğrulama başarısız"
        kaynak = ", ".join(s["kanal"]+" "+s["kaynak"] for s in ayni)
        ozet = f"{len(grup)} birleşme, başlangıç {grup[0]['commit']}" if ad == "H5.11" else kaynak
        izler[ad] = Kanit(son["tarih"], son["commit"], kaynak, neden or ozet, int(bool(neden)))
    return izler
