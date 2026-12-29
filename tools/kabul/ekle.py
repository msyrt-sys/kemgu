"""Yerel kanıttan TSV satırı öner. Yalnız --yaz verilirse kaydet."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from kanit import KOK, Kanit, hata

sys.path.insert(0, str(KOK / "test/olcum"))
sys.path.insert(0, str(KOK / "tools/g6"))
import kanit157 as g6
import dis_kayit as dis
import kayit

DIZIN = KOK / "tools/kabul"
DEPO = "msyrt-sys/kemgu"


def basari(adim):
    if adim.get("status") != "completed" or adim.get("conclusion") != "success":
        raise ValueError("CI sonucu başarılı değil")


def sayi(n):
    if type(n) is not int or n < 1:
        raise ValueError("CI kimliği eksik veya bozuk")
    return n


def ci(ham):
    """runs ve jobs yanıtları tek JSON nesnesinde, aynı koşu için."""
    veri = json.loads(ham)
    kosular = veri["runs"]["workflow_runs"]
    isler = veri["jobs"]["jobs"]
    if not isinstance(isler, list) or len(isler) != 2 or veri["jobs"]["total_count"] != 2:
        raise ValueError("İki CI işi gerekli")
    no = sayi(isler[0]["run_id"])
    esler = [s for s in kosular if s["id"] == no]
    if len(esler) != 1 or sayi(esler[0]["id"]) != no:
        raise ValueError("CI koşusu eksik veya yinelenmiş")
    kosu = esler[0]
    basari(kosu)
    if (kosu["repository"]["full_name"] != DEPO
            or kosu.get("head_repository", kosu["repository"])["full_name"] != DEPO
            or kosu["path"] != ".github/workflows/ci.yml"):
        raise ValueError("CI deposu veya iş akışı farklı")
    tam = kayit.commit(kosu["head_sha"])
    zaman = datetime.fromisoformat(kosu["updated_at"])
    if zaman.tzinfo is None or zaman > datetime.now(timezone.utc):
        raise ValueError("CI tarihi gelecekte veya saat dilimi eksik")
    gun = str(zaman.astimezone(timezone.utc).date())
    sonuc = []
    for gorev in isler:
        basari(gorev)
        if (sayi(gorev["run_id"]) != no or gorev["head_sha"] != tam or kosu["head_sha"] != tam
                or gorev.get("run_attempt", 1) != kosu.get("run_attempt", 1)):
            raise ValueError("CI koşusu veya commit uyuşmuyor")
        if "run_url" in gorev and gorev["run_url"] != f"https://api.github.com/repos/{DEPO}/actions/runs/{no}":
            raise ValueError("CI işinin deposu veya koşusu farklı")
        ad = gorev["name"].split(" ", 1)[0].lower()
        if ad not in ("windows", "linux"):
            raise ValueError("Bilinmeyen CI işletim sistemi")
        if "labels" in gorev:
            onek = "windows-" if ad == "windows" else "ubuntu-"
            if not any(etiket.lower().startswith(onek) for etiket in gorev["labels"]):
                raise ValueError("CI koşucusu ve işletim sistemi farklı")
        adimlar = gorev["steps"]
        for adim in adimlar:
            basari(adim)
        if not any("test_tumu" in adim["name"] for adim in adimlar):
            raise ValueError("CI takım adımı eksik")
        kimlik = sayi(gorev["id"])
        sonuc.append(dict(id="H1.14", tarih=gun, commit=tam, kanal=ad+"-tohum",
                          kaynak=f"{no}/{kimlik}", sonuc="geçti", kosu=f"{no}-{kimlik}",
                          sha256=sha256(ham).hexdigest()))
    if sonuc[0]["kosu"] == sonuc[1]["kosu"]:
        raise ValueError("Yinelenen CI iş kimliği")
    if {s["kanal"] for s in sonuc} != dis.KANAL["H1.14"]:
        raise ValueError("Windows ve Linux birlikte gerekli")
    return sonuc


def etiket(ham):
    ref = "refs/tags/c-kahin-son"
    hedefler = {}
    for satir in ham.decode("utf-8").splitlines():
        m = re.fullmatch(r"([a-f0-9]{40}) (refs/tags/\S+)", satir)
        if not m or m[2] in hedefler:
            raise ValueError("Etiket listesi bozuk veya yinelenmiş")
        hedefler[m[2]] = m[1]
    # show-ref açıklamalı etikette commit yerine etiket nesnesini döndürür.
    if ref not in hedefler or hedefler[ref] != dis.git("rev-parse", "--verify", ref):
        raise ValueError("Yayın ve yerel c-kahin-son eşleşmiyor")
    tam = dis.git("rev-parse", "--verify", ref + "^{commit}")
    if tam != dis.TABAN["derleyici"]:
        raise ValueError("c-kahin-son arşiv tabanından farklı")
    return tam


def gunluk(ham):
    if not ham.endswith(b"\n"):
        raise ValueError("Yarım günlük")
    metin = ham.decode("utf-8")
    if neden := hata(Kanit("", "G6", "", metin, 0)):
        raise ValueError(neden)
    return metin.splitlines()


def acilis(ham, pxe=None):
    satirlar = gunluk(ham)
    # Serbest metin işaret sayılmaz. Boş yerini koru ki kaynak satırı kaymasın.
    iz = [g6.ayikla(s.encode()) or "" for s in satirlar]
    imaj = g6.tek(iz, g6.IMAJ)
    if not imaj or g6.SANAL in iz or g6.acilis(iz, imaj[1])[0] != g6.GECTI:
        raise ValueError("Eksik, sanal veya başarısız G6 açılışı")
    if pxe is not None and (g6.PXE in iz) != pxe:
        raise ValueError("PXE/USB yolu uyuşmuyor")
    return kayit.commit(imaj[1]), iz.index(g6.KABUK)+1


def takim(ham):
    satirlar = gunluk(ham)
    m = re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d \S+ ([0-9a-f]{7,40}) rc=0 süre=[0-9]+dk \(G6\)",
                     satirlar[-1])
    if not m or any("(G6)" in s or "rc=" in s for s in satirlar[:-1]):
        raise ValueError("G6 takım özeti eksik veya çelişkili")
    return kayit.commit(m[1]), len(satirlar)


def oner(a):
    if a.pxe or a.usb:
        if not a.pxe or not a.usb or any((a.ci, a.etiket, a.acilis, a.g6_takim)):
            raise ValueError("Kılavuz için yalnız PXE ve USB birlikte verilmeli")
        pxe, usb = a.pxe.read_bytes(), a.usb.read_bytes()
        tam, no = acilis(pxe, True)
        if acilis(usb, False)[0] != tam:
            raise ValueError("PXE ve USB imajları farklı")
        karma = sha256(sha256(pxe).digest() + sha256(usb).digest()).hexdigest()
        return [dict(id="H8.3", tarih=a.tarih, commit=tam, sonuc="geçti",
                     kaynak=f"{a.kosu}@{karma}:{no}", olcum=kayit.KILAVUZ)]

    sonuc = ci(a.ci.read_bytes()) if a.ci else []
    if a.etiket:
        ham = a.etiket.read_bytes()
        sonuc.append(dict(id="H1.11", tarih=a.tarih, commit=etiket(ham), kanal="etiket",
                          kaynak="c-kahin-son", sonuc="geçti", kosu=a.kosu, sha256=sha256(ham).hexdigest()))
    for yol, ad, kanal, oku in ((a.acilis, "H5.11", "main-otomatik-G6", acilis),
                                (a.g6_takim, "H1.6", "G6-tam", takim)):
        if yol:
            ham = yol.read_bytes()
            tam, no = oku(ham)
            if ad == "H5.11" and tam not in dis.main_gecmisi():
                raise ValueError("G6 imajı onay sonrası main birleşmesi değil")
            kosu = (a.takim_kosu or a.kosu) if ad == "H1.6" else a.kosu
            sonuc.append(dict(id=ad, tarih=a.tarih, commit=tam, kanal=kanal,
                              kaynak=f"{kosu}/{yol.name}:{no}", sonuc="geçti",
                              kosu=kosu, sha256=sha256(ham).hexdigest()))
    if not sonuc:
        raise ValueError("Kanıt dosyası gerekli")
    return sonuc


def ekle(a):
    yeni = oner(a)
    fizik = list(kayit.tablo(DIZIN / "fiziksel.tsv", kayit.FIZIKSEL))
    diger = list(kayit.tablo(DIZIN / "dis.tsv", kayit.DIS))
    if a.pxe:
        yol, baslik, eski = DIZIN / "fiziksel.tsv", kayit.FIZIKSEL, fizik
        if any(s["id"] == "H8.3" and s["tarih"] >= a.tarih for s in fizik):
            raise ValueError("Kılavuz kaydı daha yeni olmalı")
    else:
        yol, baslik, eski = DIZIN / "dis.tsv", kayit.DIS, diger
    eski.extend(yeni)
    kayit.denetle(diger, fizik)
    dis.kayitlar(diger)
    for s in yeni:
        print("\t".join(s[k] for k in baslik.split()))
    if a.yaz:
        # Var olan satırların baytlarını ve dosya izinlerini koru.
        with TemporaryDirectory(dir=yol.parent) as td:
            gecici = Path(td) / yol.name
            onceki = yol.read_bytes()
            gecici.write_bytes(onceki if onceki.endswith(b"\n") else onceki+b"\n")
            with gecici.open("a", encoding="utf-8", newline="") as f:
                csv.DictWriter(f, fieldnames=baslik.split(), delimiter="\t", lineterminator="\n").writerows(yeni)
            gecici.chmod(yol.stat().st_mode)
            gecici.replace(yol)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for ad in ("ci", "etiket", "acilis", "g6-takim", "pxe", "usb"):
        p.add_argument("--"+ad, type=Path)
    p.add_argument("--kosu", default="")
    p.add_argument("--takim-kosu", default="")
    p.add_argument("--tarih", default="")
    p.add_argument("--yaz", action="store_true", help="Önerilen satırları kaydet")
    a = p.parse_args()
    try:
        if a.yaz:
            kilit = DIZIN / ".kayit-kilidi"
            kilit.mkdir()
            try:
                ekle(a)
            finally:
                kilit.rmdir()
        else:
            ekle(a)
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, csv.Error,
            subprocess.CalledProcessError) as exc:
        p.error(f"Kanıt reddedildi · {exc}")


if __name__ == "__main__":
    main()
