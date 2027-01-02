"""Okur dizinini, bugünkü başvuruları ve örneklerin kabul durumunu denetle."""
from collections import Counter
import os
from pathlib import Path
import re
from urllib.parse import unquote

import dil_uret
import sonuc_yorumu
from iddia154 import DIZIN, Kaynak, belgeler, envanter, iddialar, oku, ornekler

DIZIN_MD = DIZIN / "README.md"
KOK_MD = Path("README.md")
OKURLAR = ("İlk kez deneyen", "Programcı", "İşletim sistemi kullanan", "Katkıcı", "Araştırmacı")
TARIH = re.compile(r"^> Tarihî belge; geçerlisi: \[[^\]]+\]\(([^)]+)\)")
BAG = re.compile(r"\]\(<?([^\s)>]+)>?\)")
KOD = re.compile(r"^ *(?:`{3,}|~{3,})[ \t]*(kemgu(?:-govde)?|kem|imza)\s*$", re.M)


def adres(p, ham):
    return Path(os.path.normpath(p.parent / unquote(ham.split("#")[0])))


def dizin_hatalari(metinler, tarihi):
    """Genel bağlantı/çapa doğrulaması belge_baglari'nda. Burada üyelik sayılır."""
    dizin = re.sub(r"<!--.*?-->", "", metinler[DIZIN_MD], flags=re.S)
    if Counter(re.findall(r"^## (.+)$", dizin, re.M)) != Counter(OKURLAR):
        yield "okur başlığı eksik veya fazla"
    if DIZIN_MD not in {adres(KOK_MD, a) for a in BAG.findall(metinler[KOK_MD])}:
        yield "kök README belge dizinine bağlanmıyor"
    liste = re.split(r"^## ", dizin, flags=re.M)[1:]
    kayitlar = Counter(adres(DIZIN_MD, a) for bolum in liste for satir in bolum.splitlines()
                       if satir.startswith("- [") for a in BAG.findall(satir) if a.split("#")[0].endswith(".md"))
    for p in sorted(set(metinler) | kayitlar.keys() | tarihi):
        if p == DIZIN_MD:
            continue
        isaret = TARIH.match(metinler.get(p, ""))
        eski = p in tarihi or p.is_relative_to(DIZIN / "arsiv")
        if eski and not isaret:
            yield f"{p}: tarihî belge işareti eksik"
        if isaret:
            hedef = adres(p, isaret[1])
            if (hedef in tarihi or hedef.is_relative_to(DIZIN / "arsiv")
                    or hedef == p or not hedef.resolve().is_relative_to(Path.cwd())
                    or not hedef.is_file() or TARIH.match(metinler.get(hedef, ""))):
                yield f"{p}: güncel karşılık geçersiz"
            if not eski:
                yield f"{p}: tarihî sınıf envanterde yok"
        if kayitlar[p] != int(p in metinler and not eski):
            yield f"{p}: dizin kayıt sayısı {kayitlar[p]}"


def belge_hatalari(p, s, k, say):
    for n, tur, ad, durum in iddialar(p, s, k):
        say[tur] += 1
        if durum == "yok":
            yield f"{p}:{n}: {tur} yok: {ad}"
    adet = 0
    for n, tur, ad, durum in ornekler(p, s):
        say["ret" if ad != "kabul" else tur] += 1
        adet += 1
        if durum != "geçti":
            yield f"{p}:{n}: {tur} hatası: {durum}"
    if adet != len(KOD.findall(s)):
        yield f"{p}: kod bloğu kapanmadı veya etiketi eksik"


def denetle():
    k = Kaynak()
    dil_uret.denetle()
    metinler = {p: oku(p) for p in belgeler()}
    tarihi = {p for p, r in envanter().items() if r["sınıf"] == "tarihî" and p.suffix == ".md"}
    hatalar = list(dizin_hatalari(metinler, tarihi))
    say = Counter()
    for p, s in metinler.items():
        if TARIH.match(s):
            say["tarihî"] += 1
            continue
        say["belge"] += 1
        hatalar.extend(belge_hatalari(p, s, k, say))
    print("Belge 154 · " + ", ".join(f"{n} {tur}" for tur, n in sorted(say.items())))
    yorum = sonuc_yorumu.say
    if yorum["istisna"] != len(sonuc_yorumu.ISTISNA):
        hatalar.append(f"sonuç yorumu istisnası belgede {yorum['istisna']} kez geçiyor")
    print(f"Kütüphane sonuç yorumu · {yorum['satır']} satır koşuldu, {yorum['istisna']} istisna",
          *sorted(sonuc_yorumu.ISTISNA.values()))
    if hatalar:
        raise SystemExit("\n".join(hatalar))


if __name__ == "__main__":
    denetle()
