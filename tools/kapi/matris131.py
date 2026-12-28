"""Dil adları ve modüller için ölçüm. Çıktı yalnız standart çıktıya gider."""
from pathlib import Path
import re

from hedef131 import ARM, BIOS, HEDEFLER, UEFI, Birim, CAGRI, oku, satir, tablo


def ozel(ad, abi):
    # Bağlamsal ve jenerik işlemlerin selfhost/codegen.kem içindeki indirmeleri.
    birebir = {
        "bölge_al": "bolge_ayir", "delege": "yetki_delege", "geri_al": "yetki_geri_al",
        "görev_başlat": "gorev_basla_kapanis", "görev_birleştir": "gorev_birlestir",
        "kanal_gönder": "kanal_gonder", "kanal_oluştur": "kanal_olustur",
        "vektor_sakla": "panik", "vektor_yukle": "panik",
        "vektor_eleman": "panik", "vektor_eleman_yerlestir": "panik",
    }
    if ad in {"dizi_al", "dizi_yaz", "dizi_ekle"}:
        return {k for k in abi if k.startswith("kdl_" + ad + "_")}
    if ad == "dizi_olustur":
        return {"kdl_dizi_olustur", "kdl_dizi_kapasite_ayarla"}
    if ad in birebir or "kdl_" + ad in abi:
        return {"kdl_" + birebir.get(ad, ad)}
    if ad in {"alan", "gönderen", "bir", "değer", "dondur", "hata", "hiç", "ifşa",
              "sabitsüre_olustur", "sıfır", "tamam", "tekkez_olustur"} or ad.startswith("vektor_"):
        return set()
    raise ValueError(f"İndirmesi incelenmemiş ad {ad}")


def dil(hedef, abi, dizin):
    belge = oku("belgeler/dil/yerlesik.md")
    adlar = re.findall(r"^\| `(\w+).*?` \| (\w+) \|", belge, re.M)
    normal = re.findall(r"^\| `(\w+)\((.*?)\) -> (.*?)` \| normal", belge, re.M)
    if len(adlar) != belge.count("| `") or len(normal) != belge.count("| normal |"):
        raise ValueError("Yerleşik tablo biçimi değişti")
    kaynak = []
    for ad, tip, donus in normal:
        tipler = tip.split(", ") if tip else []
        param = ", ".join(f"x{i}: {t}" for i, t in enumerate(tipler))
        arg = ", ".join(f"x{i}" for i in range(len(tipler)))
        govde = ("ver " if donus != "boş" else "") + f"{ad}({arg});"
        if ad.startswith("bellek_"):
            govde = "güvensiz { " + govde + " }"
        son = " -> " + donus if donus != "boş" else ""
        kaynak.append(f"işlev dene_{ad}({param}){son} {{ {govde} }}")
    cagrilar = {}
    for mim in ("", "arm64", "x86_64-none"):
        for tah in (False, True):
            bayrak = (["--mimari", mim] if mim else []) + (["--tahliye"] if tah else [])
            ir = Birim("dil", "dene", "\n".join(kaynak), bayrak, {}).ir(dizin)
            for ad, govde in re.findall(
                    r'^define [^@\n]+@"?dene_(\w+)"?(\(.*?^})', ir, re.M | re.S):
                cagrilar[mim, tah, ad] = {k for _, k, _ in CAGRI.findall(govde)}
    sonuc = ["## Dil işlevleri", "",
             f"{len(adlar)} adın {len(normal)} normal imzası için otomatik çağrı derlendi. "
             "Öteki adlar için kod üreticisinin özel indirmeleri kullanıldı. "
             "İ doğrudan IR veya değer işlemi. Bir tip ya da kipte eksik olması B için yeterli.", "",
             "Belgede “yalnız konak” etiketi " + (f"{belge.lower().count('yalnız konak')} kez geçiyor."
             if "yalnız konak" in belge.lower() else "yok. Konak kaynağı olarak anlatılan "
             "`os_rastgele` çıplak hedefte de derleniyor, çağrıya tanım yok."), "", *tablo("Dil adı")]
    for ad, tur in adlar:
        sat = []
        for h in HEDEFLER:
            mim = "" if h == "Konak" else "arm64" if h in (ARM, "ELF-ARM64") else "x86_64-none"
            gereken, eksik = set(), set()
            for d, f in hedef[h]:
                tah = "kdl_tahliye_basla" in d
                istek = cagrilar[mim, tah, ad] if tur == "normal" else ozel(ad, abi)
                gereken.update(istek)
                eksik.update(istek - f.keys())
            sat.append("B" if eksik else "V" if gereken else "İ")
        sonuc.append(satir(f"`{ad}`", sat))
    return sonuc + [""]
