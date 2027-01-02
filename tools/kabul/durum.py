"""KEMGU 1.0 kabul durumunu yerel kayıtlardan çıkar. Hiçbir kapıyı çalıştırmaz."""
import argparse
from collections import Counter
import csv
from datetime import date
from fnmatch import fnmatchcase
from functools import cache
import json
from pathlib import Path
import re
import subprocess
import sys

from kanit import KOK, Kanit, dogrula, hata, otomatik, sozcuk_sayisi, tum_takim

sys.path.insert(0, str(KOK / "tools/kapi"))
from kapi_haritasi import eslesme, harita_oku
from kapi_secici import degisenler, kurallari_oku, yollar
from kayit_denetimi import SURUCU_MK, TAKIMLAR, alt_make_ulasimi, kapi as kapi_mi
from make_tarifleri import tarifleri_oku

sys.path.insert(0, str(KOK / "test/olcum"))
import c_son
from atlama import olculmeyenler
import dil_kaniti
import dis_kayit as dis
import kayit as defter
from kayit import tablo

DIZIN = KOK / "tools/kabul"
BELGE = KOK / "belgeler/KEMGU_1.0_Hedefi.md"
BAS = "<!-- kabul155 başlangıç -->"
SON = "<!-- kabul155 bitiş -->"
DURUMLAR = ("karşılandı", "açık", "bayat", "ölçülmüyor", "kullanıcı kararı")


def olcutler(yol):
    liste = {}
    for m in tablo(yol, "id iddia esik kapi tur yuzey karar"):
        ad, tur = m["id"], m["tur"]
        if (not re.fullmatch(r"H[0-8]\.[1-9]\d*", ad) or ad in liste
                or tur not in {"dış", "belge", "otomatik", "fiziksel", "kullanıcı kararı"}
                or (tur == "kullanıcı kararı" and m["kapi"] !=
                    "-")
                or (ad == "H2.2" and (tur != "otomatik" or m["esik"] != "= 46"))
                or (tur == "otomatik" and not re.fullmatch(r"-|calistir_\w+", m["kapi"]))):
            raise ValueError(f"Ölçüt tanımı geçersiz {ad}")
        liste[ad] = m
    if {x[:2] for x in liste} != {f"H{i}" for i in range(9)}:
        raise ValueError("H0–H8 eksik")
    return liste


def fiziksel(yol, liste):
    return fiziksel_izler(tablo(yol, defter.FIZIKSEL), liste)


def fiziksel_izler(satirlar, liste):
    kayit = {}
    for s in satirlar:
        ad = s["id"]
        if (ad not in liste or liste[ad]["tur"] != "fiziksel"
                or s["sonuc"] not in ("iz", "geçti", "kaldı")
                or date.fromisoformat(s["tarih"]) > date.today()
                or not re.fullmatch("[0-9a-f]{7,40}", s["commit"])
                or (ad in kayit and kayit[ad].tarih >= s["tarih"])):
            raise ValueError(f"Geçersiz fiziksel kayıt {ad}")
        kayit[ad] = Kanit(s["tarih"], s["commit"], s["kaynak"], s["olcum"],
                          {"iz": -1, "geçti": 0, "kaldı": 1}[s["sonuc"]])
    return kayit


def kapilar(*takimlar, tumu=None):
    ana = tarifleri_oku(KOK)
    alt = tarifleri_oku(KOK, "Makefile", SURUCU_MK)
    takimda = set().union(*(alt_make_ulasimi(ana, alt, ad)
                            for ad in takimlar or ("test_tumu",)))
    if tumu is not None:
        ulasim = set().union(*(alt_make_ulasimi(ana, alt, ad) for ad in TAKIMLAR))
        tumu.update(ad for ad, t in (alt | ana).items()
                    if ad in ulasim and kapi_mi(ad) and t.komut.strip())
    return {ad: ad in takimda for ad, t in (alt | ana).items()
            if ad.startswith("calistir_") and t.komut.strip()}


class Yuzey:
    def __init__(self, kok):
        self.kok = kok
        self.kurallar = kurallari_oku(harita_oku())
        self.yerel = degisenler(kok, "HEAD")

    @cache
    def fark(self, commit):
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.kok, stderr=subprocess.PIPE)

        try:
            git("merge-base", "--is-ancestor", commit, "HEAD")
            # Uçların farkı arada değiştirilip geri alınan dosyayı kaçırır.
            veri = git("log", "--no-renames", "--no-merges", "--format=", "--name-only", "-z", f"{commit}..HEAD", "--")
            for satir in git("log", "--merges", "--format=%H %P", f"{commit}..HEAD", "--").decode().split("\n")[:-1]:
                birlesme, *ana = satir.split()
                # Kanıtı içeren bir atayla ağacı aynıysa birleşme o atanın üstüne hiçbir şey eklemedi: PR ucundaki
                # kanıt main'de bayatlamaz. Atanın kendi commit'leri yukarıda zaten sayıldı.
                if not any(self.agac(p) == self.agac(birlesme) and self.ata_mi(commit, p) for p in ana):
                    veri += git("diff", "--no-renames", "--name-only", "-z", ana[0], birlesme, "--")
        except subprocess.CalledProcessError:
            return None
        return sorted(set(yollar(veri)).union(self.yerel))

    @cache
    def agac(self, commit):
        return subprocess.check_output(["git", "rev-parse", commit+"^{tree}"], cwd=self.kok)

    def ata_mi(self, eski, yeni):
        return subprocess.run(["git", "merge-base", "--is-ancestor", eski, yeni], cwd=self.kok).returncode == 0

    @cache
    def eslesme(self, yol):
        # Seçicinin eşlenmeyen yoldaki ihtiyat kararı bir bayatlık kanıtı değildir.
        return eslesme(self.kurallar, yol)[1]

    def bayat(self, m, commit):
        fark = self.fark(commit)
        if fark is None:
            return "commit yok veya HEAD’in atası değil"
        for yol in fark:
            hedefler = self.eslesme(yol)
            if ("test_tumu" in hedefler or m["kapi"] in hedefler
                    or any(fnmatchcase(yol, d) for d in m["yuzey"].split())):
                return yol
        return ""


def degerlendir(m, tarifler, kayit, izler, yuzey, dil=None, gerekli=None):
    ad, tur, kapi = m["id"], m["tur"], m["kapi"]
    fizik = tur == "fiziksel"
    k = izler.get(ad) if fizik or tur == "dış" else kayit.get(kapi)

    def sonuc(durum, neden):
        return dict(m, durum=durum, neden=neden, takimda=tarifler.get(kapi),
                    tarih=k.tarih if k else "", commit=k.commit if k else "",
                    kaynak=k.kaynak if k else "", olcum=k.gunluk.strip() if k else "")

    if ad in dis.BEKLENEN and not k:
        # Ölçer verilmemişse eski çağıranlara bunu bildir. Okunan boş
        # defter ise her desteklediği kimliği açıkça None ile gösterir.
        if ad not in izler:
            return sonuc("ölçülmüyor", dis.BEKLENEN[ad])
        neden = "kayıt bekleniyor · commit, tarih, koşu kimliği, sonuç, SHA-256 · " + dis.BEKLENEN[ad]
        if ad == "H5.11" and not dis.esik(m["esik"]):
            neden += " Ardışık birleşme eşiği kullanıcı kararı."
        return sonuc("açık", neden)
    if tur == "dış":
        if k.kod:
            neden = k.gunluk
            if ad == "H5.11" and not dis.esik(m["esik"]):
                neden += " · ardışık birleşme eşiği kullanıcı kararı"
            return sonuc("açık", neden)
        # Arşiv hedefi sabittir. Sonraki derleyici değişiklikleri etiketi eskitmez.
        if ad != "H1.11" and (neden := yuzey.bayat(m, k.commit)):
            return sonuc("bayat", neden)
        if ad == "H5.11" and not dis.esik(m["esik"]):
            return sonuc("kullanıcı kararı", "ardışık birleşme eşiği kayıtlı değil")
        if ad == "H1.6":
            if neden := tum_takim(gerekli, kayit, k):
                return sonuc("açık", neden)
            return sonuc("karşılandı", f"{len(gerekli)} kapı ve fiziksel kabul")
        return sonuc("karşılandı", k.gunluk)
    if ad == "H8.3" and (not re.fullmatch(r"\S+:[1-9]\d*", k.kaynak)
                         or k.gunluk != defter.KILAVUZ):
        return sonuc("açık", "fiziksel günlük satırı veya iki açılış eksik")
    if ad == "H4.4":
        uygun = dil_kaniti.hiz((KOK / "CLAUDE.md").read_text(encoding="utf-8"))
        satir = sonuc("karşılandı" if uygun else "açık", "Hız maddesi D-780 ile " + ("uyumlu" if uygun else "uyuşmuyor"))
        return dict(satir, kaynak="CLAUDE.md · Hız")
    if ad in ("H2.3", "H3.2", "H3.3"):
        dil = dil or dil_kaniti.kaynak()
        neden = dil_kaniti.birlesik(ad, dil, kayit)
        for alt in dil_kaniti.kapilar(ad):
            if not tarifler.get(alt):
                neden = f"{alt} takımda yok"
                break
            if not neden and (yol := yuzey.bayat(dict(m, kapi=alt), kayit[alt].commit)):
                return sonuc("bayat", yol)
        satir = sonuc("açık" if neden else "karşılandı", neden or "bağlı kapılar ve kaynaklar geçerli")
        return dict(satir, dil=dil, kapilar=dil_kaniti.kapilar(ad))
    if ad == "H2.2":
        dil_kaniti.sozcuk_farki()   # dizin ile derleyici ayrılırsa hata
    if tur == "kullanıcı kararı":
        return sonuc(tur, "sahibinin kararı bekleniyor")
    if kapi == "-":
        return sonuc("ölçülmüyor", "kabul kapısı yok")
    if not fizik and kapi not in tarifler:
        return sonuc("ölçülmüyor", "tarif bulunamadı")
    if not fizik and not tarifler[kapi]:
        return sonuc("açık", "kapı takım dışında")
    if not k:
        return sonuc("açık", "fiziksel kayıt bekleniyor" if fizik else "kanıt yok")
    if fizik and k.kod == -1:
        return sonuc("açık", "belge izi, imaj bilinmiyor")
    if k.commit and (neden := yuzey.bayat(m, k.commit)):
        return sonuc("bayat", neden)
    if fizik:
        # Operatörün hükmü ayrı alandadır. Örneğin bariyer sabotajında
        # “kırmızı” sözcüğü başarılı fiziksel deneyin beklenen parçasıdır.
        if k.kod or not k.commit or not k.gunluk.strip():
            return sonuc("açık", "fiziksel kabul eksik veya başarısız")
    elif neden := hata(k):
        return sonuc("açık", neden)
    elif ad in (*c_son.MADDELER, "H0.6", "H1.12"):
        durum, neden = c_son.karar(ad, k.gunluk)
        if durum == "karşılandı" and "DERLEME OK build/derleme_olcum.json" not in k.gunluk.splitlines():
            return sonuc("açık", "derleme ölçümü tamamlanmadı")
        return sonuc(durum, neden)
    elif not dogrula(m, k.gunluk):
        if kapi == "calistir_anahtar_kelime_kapisi" and (n := sozcuk_sayisi(k.gunluk)):
            return sonuc("açık", f"ölçüm {n}, eşik {m['esik']}")
        return sonuc("açık", "eşik veya çıktı uyuşmuyor")
    return sonuc("karşılandı", "kanıt geçerli")


def rapor(dosya=None, kayitli=False):
    liste = olcutler(DIZIN / "olcut.tsv")
    gerekli = set()
    tarifler = kapilar(tumu=gerekli)
    fizik = list(tablo(DIZIN / "fiziksel.tsv", defter.FIZIKSEL))
    diger = list(tablo(DIZIN / "dis.tsv", defter.DIS))
    defter.denetle(diger, fizik)
    gecmis = dis.main_gecmisi()
    sinir = dis.esik(liste["H5.11"]["esik"])
    izler = dict.fromkeys(dis.BEKLENEN)
    izler.update(fiziksel_izler(fizik, liste))
    izler.update(dis.kayitlar(diger, gecmis, sinir))
    if dosya is None:
        yerel = KOK / "build/zaman.tsv"
        dosya = yerel if not kayitli and yerel.is_file() else DIZIN / "takim.txt"
    hedefler = {m["kapi"] for m in liste.values() if m["tur"] == "otomatik"}
    kayit = otomatik(dosya, hedefler.union(dil_kaniti.kapilar("H3.2"), gerekli))
    dil = dil_kaniti.kaynak()
    yuzey = Yuzey(KOK)
    sonuc = []
    for ad, m in liste.items():
        satir = degerlendir(m, tarifler, kayit, izler, yuzey, dil, gerekli)
        if ad in dis.BEKLENEN:
            satir["kayitlar"] = [s for s in (fizik if ad == "H8.3" else diger) if s["id"] == ad]
        if ad == "H5.11":
            satir["eksik_birlesmeler"] = dis.eksikler(satir["kayitlar"], gecmis)
            satir["main_gecmisi"] = len(gecmis)
            satir["ardisik_esik"] = sinir
        # Yeşil kapının bu koşuda ölçemediği ölçütler. H1.6 bütün takımınkini taşır.
        adlar = sorted(gerekli & kayit.keys()) if ad == "H1.6" else [m["kapi"]] if m["kapi"] in kayit else []
        satir["olculmeyen"] = [s for k in adlar for s in olculmeyenler(kayit[k].gunluk)]
        sonuc.append(satir)
    return sonuc


def markdown(sonuclar):
    def hucre(s):
        return s.replace("|", r"\|").replace("\n", " ")

    satirlar = [BAS, "", "| Madde | İddia ve eşik | Kapı veya kayıt | Durum | Tarih · commit | D |",
                "|---|---|---|---|---|---|"]
    for m in sonuclar:
        kapi = m["kapi"].removeprefix("calistir_")
        if m["tur"] == "fiziksel":
            kapi = "fiziksel · " + kapi
        durum = m["durum"]
        if durum in ("bayat", "açık", "ölçülmüyor", "kullanıcı kararı") and m["neden"] != "kanıt yok":
            durum += " · " + m["neden"]
        zaman = f'{m["tarih"]} · {m["commit"][:10] or "?"}' if m["tarih"] else "—"
        alanlar = [m["id"], m["iddia"] + " · " + m["esik"], kapi, durum, zaman, m["karar"]]
        satirlar.append("| " + " | ".join(map(hucre, alanlar)) + " |")
    return "\n".join([*satirlar, "", SON])


def belge_denetle(metin, bolum):
    if (metin.count(BAS) != 1 or metin.count(SON) != 1 or bolum not in metin):
        raise ValueError("Hedef belgesindeki üretilen tablo değişmiş veya bayat")


def terminal(sonuclar):
    for m in sonuclar:
        iz = f' {m["tarih"]} {m["commit"][:10]}' if m["tarih"] else ""
        print(f'{m["id"]:6} {m["durum"]:16} {m["iddia"]} · {m["kapi"].removeprefix("calistir_")}{iz}'
              + (f' · {m["neden"]}' if m["durum"] != "karşılandı" else ""))
        if m["id"] == "H5.11":
            if not m["main_gecmisi"]:
                print("       D-984 sonrası yerel main birleşmesi bulunamadı")
            for sha in m["eksik_birlesmeler"]:
                print("       Eksik main birleşmesi", sha)
    olculmeyen = {s: None for m in sonuclar for s in m["olculmeyen"]}
    if olculmeyen:
        print(f"{len(olculmeyen)} ölçüt yeşil kapıda ÖLÇÜLMEDİ", *olculmeyen, sep="\n       ")
    sayi = Counter(m["durum"] for m in sonuclar)
    print(" · ".join(f"{sayi[d]} {d}" for d in DURUMLAR))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--takim", type=Path, help="zaman TSV veya kapı günlükleri içeren takım çıktısı")
    g.add_argument("--kayitli", action="store_true", help="build yerine depodaki kanıtları kullan")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--md", action="store_true", help="Markdown tablo bölümü")
    g.add_argument("--json", action="store_true", help="ayrıntılı kanıt ve kararlar")
    a = p.parse_args()
    try:
        sonuc = rapor(a.takim, a.kayitli)
        if a.json:
            print(json.dumps(sonuc, ensure_ascii=False, indent=2))
        elif a.md:
            print(markdown(sonuc))
        else:
            terminal(sonuc)
    except (OSError, ValueError, csv.Error, OverflowError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
