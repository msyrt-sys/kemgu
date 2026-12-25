"""Kılavuzdaki davranışları, adları ve örnekleri kaynak konumuyla dışa aktar."""
from collections import Counter
import csv
from pathlib import Path
import re
from tempfile import mkdtemp

from secenekler import BAYRAK, denetle

BELGELER = ("Kullanici_Kilavuzu", "Program_Yazma", "Syscall_ABI", "Ag", "Klavye_Duzeni", "USB_Olaylari")
TUS = re.compile(r"\b(?:(?:Ctrl|Alt|Shift|Super)\+)*(?:[A-ZÇĞİÖŞÜ0-9](?!\w)(?<=\+.)|F\d{1,2}|"
                 r"Ctrl|Shift|Super|AltGr|Alt|Tab|Enter|Esc|Delete|Home|End|PrintScreen|PgUp|PgDn|"
                 r"Boşluk|Caps Lock|Num Lock|Sol|Sağ|Yukarı|Aşağı|Ok)\b")
YOL = re.compile(r"(?<![\w.:/])/(?:[\w.-]+/?)+|\b[\w-]+\.(?:txt|elf|kem|dat|png|cfg|ks|ll)\b")
YOK = "ölçülmüyor"


def birimler(s):
    # Markdown satır kaydırması cümleyi bölmesin. Kod, tablo ve liste ayrı kalır.
    paragraf = []
    blok = None
    for no, satir in enumerate(s.splitlines() + [""], 1):
        if blok is not None:
            if satir.startswith("```"):
                blok = None
            elif satir.strip():
                yield no, blok, satir
            continue
        if not satir or re.match(r"^(?:#|\||```|<!--|\d+\. |[-*] )", satir):
            if paragraf:
                yield bas, "metin", " ".join(paragraf)
                paragraf = []
            if satir.startswith("```"):
                blok = satir[3:] or "kod"
            elif satir.startswith("#"):
                yield no, "başlık", satir.lstrip("# ")
            elif satir.startswith("|") and satir.strip("| -:"):
                yield no, "tablo", satir
            elif not satir or satir.startswith("<!--"):
                continue
            else:
                bas = no
                paragraf.append(satir)
        else:
            if not paragraf:
                bas = no
            paragraf.append(satir.strip())
    if blok is not None:
        raise ValueError("Açık kod bloğu")


def ayir(ad, metin):
    kilavuz = ad == "Kullanici_Kilavuzu"
    konu = ""
    for no, tur, s in birimler(metin):
        if tur == "başlık":
            konu = s
            continue
        if tur not in ("tablo", "metin"):
            kapi = YOK
            if kilavuz:
                kapi = "calistir_kilavuz"
            elif ad == "Program_Yazma" and tur == "kem":
                kapi = "calistir_bm_x86_belge15"
            yield no, konu, tur, s, kapi
            continue
        kapi = YOK
        if kilavuz and konu == "Yedi adımda ilk oturum" and re.match(r"^[1-7]\. ", s):
            kapi = "yedi97"
            s = s[3:]
        if tur == "tablo":
            sutun = [x.strip() for x in s.strip("|").split("|")]
            ilk = sutun[0].strip("`")
            if kilavuz and konu == "Kabuk komut başvurusu" and sutun[0].startswith("`"):
                yield no, konu, "komut", ilk, "calistir_bm_x86_belge15"
                for b in sorted(set(re.findall(r"(?<![\w!-])" + BAYRAK, sutun[1]))):
                    yield no, konu, "seçenek", ilk + " " + b, "calistir_belge_baglari"
                konu_satir = konu + " / " + ilk
            elif kilavuz and konu == "Uygulamalar" and ilk != "Uygulama":
                yield no, konu, "menü", ilk, "calistir_kilavuz"
                konu_satir = konu + " / " + ilk
            elif ad == "Syscall_ABI" and ilk.lstrip("-").isdigit():
                yield no, konu, "ABI", s, "calistir_belge_baglari"
                continue
            elif ad == "Klavye_Duzeni" and re.fullmatch("[0-9A-F]{2}", ilk):
                yield no, konu, "tuş", s, "calistir_bm_x86_klavye16"
                continue
            else:
                konu_satir = konu + " / " + ilk
                if kilavuz and konu == "Dosya komutlarında ortak hatalar":
                    kapi = "calistir_kilavuz"
                if kilavuz and konu == "Masaüstü":
                    yield no, konu, "girdi", ilk, kapi
            s = " ".join(sutun[1:])
        else:
            konu_satir = konu
        for parca in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9`])", s):
            if not parca:
                continue
            yield no, konu_satir, "ifade", parca, kapi
            for deger in re.findall(r"`([^`]+)`|\*\*([^*]+)\*\*", parca):
                x = "".join(deger)
                yield no, konu_satir, "ileti" if x.startswith("HATA ") else "ad / örnek", x, kapi
            for desen, tip in [(TUS, "tuş"), (YOL, "yol")]:
                for x in desen.findall(parca):
                    yield no, konu_satir, tip, x, kapi


def envanter(dizin):
    denetle()
    with (dizin / "iddialar.tsv").open("w", encoding="utf-8", newline="") as f:
        yaz = csv.writer(f, delimiter="\t", lineterminator="\n")
        yaz.writerow(["belge", "başlangıç", "konu", "tür", "iddia", "kapı"])
        for ad in BELGELER:
            p = Path("belgeler", "KEMGU_OS_" + ad + ".md")
            say = Counter()
            for satir in ayir(ad, p.read_text(encoding="utf-8")):
                yaz.writerow([p, *satir])
                say[satir[-1]] += 1
            if not say:
                raise ValueError(f"{p} boş")
            print(ad, sum(say.values()), dict(say))


if __name__ == "__main__":
    Path("build").mkdir(exist_ok=True)
    dizin = Path(mkdtemp(dir="build", prefix="belge97-"))
    envanter(dizin)
    print(dizin)
