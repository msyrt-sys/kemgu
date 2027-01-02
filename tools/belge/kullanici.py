"""Kabuk dağıtıcılarını, masaüstünü ve konuk yardımını tek başvuruda birleştir."""
import argparse
from datetime import datetime
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
DIZIN = KOK / "belgeler/kullanici"
sys.path.insert(0, str(KOK / "tools/codex"))
import dalga27_yardim as yardim
import dalga32_kilavuz_indeks as dizin

OTURUM = re.compile(r"^```oturum\n(.*?)^```$", re.M | re.S)


def oku(ad):
    return (KOK / ad).read_text(encoding="utf-8")


def adlar(metin, alan):
    return set(re.findall(r'bm_esit\(\s*(?:' + alan + r')\s*,\s*"([^"]+)"\s*\)', metin))


def komutlar():
    x86 = oku("test/ornekler/kem_os_x86_kabuk.kem")
    arm = oku("runtime/mimari/arm64/kem_vfs_hw.kem")
    dagitim = x86.split("işlev kb_tek_komut(", 1)[1].split("işlev kb_komut_tek(", 1)[0]
    ad = adlar(dagitim, "cmd")
    ad.update(s.split()[0] for s in adlar(x86, "emir|oturum_cmd"))
    # Ana tablo, kullanıcı programlarını ve betik komutlarını da doğrular.
    tablo = dict(yardim.tablo())
    kisa = {"gecmis": "geçmiş", "yeniden": "yeniden_baslat"}
    arm_ad = adlar(arm, "cmd")
    arm_ad.update(adlar(arm.split("işlev av_metin_komutu(", 1)[1].split("}", 1)[0], "ad"))
    arm_ad.update(re.findall(r'bm_esit\(kd_bas\(s,ayr\),"([^"]+)"\)', arm))
    if not {"ls", "echo"} <= ad & arm_ad or not kisa.keys() <= ad or "ayir" not in arm_ad:
        raise ValueError("Kabuk dağıtıcıları bulunamadı")
    eksik = (ad | arm_ad) - tablo.keys() - kisa.keys() - {"ayir"}
    if eksik:
        raise ValueError(f"Kılavuzda olmayan komutlar: {sorted(eksik)}")
    satirlar = ["# Kabuk komut dizini", "",
                "Adı sayfada ara. Her başlığın altında önce x86_64 seri kabuğuna",
                "yazacağın yardım sorgusu, sonra konuğun verdiği yanıt var.",
                "Bu sorgular diske yazmaz, bağlantı açmaz ve program başlatmaz.",
                "İmajda bulunmayan bir programın sorgusu `HATA bu imajda yok` yanıtını verir.",
                "İşlem yapan örnekler için [ilk oturumu](README.md) izle.", "",
                "## Kısa yazımlar", ""]
    for takma, asil in kisa.items():
        satirlar.append(f"- `{takma}` yerine `{asil}` de yazabilirsin.")
    satirlar += ["", "ARM64 üzerinde `ayir` bir paylaşımı ya da `/mnt/<ad>` bağını ayırır.",
                 "[ARM64 örneklerinde](arm.md) bağlı paylaşım olmadığında ne olacağını görebilirsin.", ""]
    for isim in sorted(tablo):
        satirlar += [f"## {isim}", "", "```oturum", f"> yardim {isim}", tablo[isim], "```", ""]
    return "\n".join(satirlar)


def kisayollar():
    masa = oku("test/kullanici/masaustu.kem")
    ilk, = re.findall(r"işlev masa_kisayol_ilk\(\).*?ver \[([0-9, ]+)\]", masa)
    panel = masa.split("işlev masa_kisayol_ciz(", 1)[1].split("için ad:", 1)[0]
    adlar = re.findall(r'"(\w+) *"', panel)
    tuslar = {int(i)+n: harf for i, dizi in re.findall(
        r'kod>=(\d+) ve kod<=\d+ \{ ver metin_kes\("([A-Z0-9]+)"', masa)
        for n, harf in enumerate(dizi)}
    satirlar = ["# Masaüstü kısayolları", "", "## İlk tuşlar", "",
                "Alt+F2 ile kısayol panelini aç. Aşağıdakiler başlangıç değerleridir.",
                "Kayıtlı ayarların varsa panelde kendi seçimini görürsün.", ""]
    if len(adlar) != 3:
        raise ValueError("Kısayol paneli biçimi değişti")
    for ad, sayi in zip(adlar, ilk.split(","), strict=True):
        mod, kod = divmod(int(sayi), 256)
        if not 2 <= mod <= 7:
            raise ValueError(f"Kısayol değiştiricisi geçersiz: {mod}")
        on = "".join(s for b, s in [(2, "Ctrl+"), (4, "Alt+"), (1, "Shift+")] if mod & b)
        satirlar.append(f"- {on}{tuslar[kod]} ile {ad} penceresini aç.")
    satirlar += ["", "## Tuşlar ve fare", "",
                 "Super çoğu klavyede Windows logosu taşıyan tuştur.",
                 "Kullanılabilir uygulamalar imaja bağlıdır.", ""]
    govde, = [g for ad, _, g in dizin.konular() if ad == "masaustu"]
    tablo, = [p for p in govde.split("\n\n") if p.startswith("| Girdi |")]
    if not all(x in tablo for x in ("Super+F1", "Alt+Tab", "Alt+F4")):
        raise ValueError("Masaüstü yardım tablosu eksik")
    return "\n".join([*satirlar, tablo, ""])


def uret(hedef=DIZIN, yaz=False):
    for ad, icerik in (("komutlar.md", komutlar()), ("kisayollar.md", kisayollar())):
        yol = hedef / ad
        if yaz:
            yol.write_bytes(icerik.encode())
        elif yol.read_text(encoding="utf-8") != icerik:
            raise ValueError(f"{yol} bayat, python3 tools/belge/kullanici.py --yaz")


def oturum(yol):
    metin = yol.read_text(encoding="utf-8")
    bloklar = OTURUM.findall(metin)
    if not bloklar or "```" in OTURUM.sub("", metin):
        raise ValueError(f"{yol} örnek bloğu eksik veya işaretsiz")
    for blok in bloklar:
        if not blok.startswith("> "):
            raise ValueError(f"{yol} istem eksik")
        for parca in re.split("^> ", blok, flags=re.M)[1:]:
            komut, son, yanit = parca.partition("\n")
            if not komut.strip() or not son or "\r" in komut:
                raise ValueError(f"{yol} komut eksik")
            yield komut, yanit


def karsilastir(komut, beklenen, gelen):
    # Değişken alanlar yalnız bu iki komutta ve satırın tamamı eşleşirse geçerli.
    bicim = {("saat", "{tarih} {saat}\n"): "%Y-%m-%d %H:%M:%S\n",
             ("tarih -I", "{tarih}\n"): "%Y-%m-%d\n"}.get((komut, beklenen))
    if bicim:
        beklenen = datetime.strptime(gelen, bicim).strftime(bicim)
    if gelen != beklenen:
        raise ValueError(f"{komut!r} beklenen {beklenen!r}, gelen {gelen!r}")


def konuk(c, dizin=DIZIN):
    # Örnekler ve yardım sorguları aynı seri oturumda, beklenen çıktı belgeden.
    # Kurulum imajında kullanıcı programı olarak yalnız masaüstü var; ötekilerin yardımı gösterilmez.
    from yardim_kayit import imaj_konulari
    uret(dizin)
    var = {f"yardim {ad}" for ad in imaj_konulari(["masaustu.elf"])}
    for yol in (DIZIN / "README.md", dizin / "komutlar.md"):
        girdiler = list(oturum(yol))
        for komut, yanit in girdiler:
            if yol.name == "komutlar.md" and komut not in var:
                yanit = "HATA bu imajda yok\n"
            veri = c.komut(komut)
            _, yanki, cikti = veri.rpartition(b"> " + komut.encode() + b"\n")
            if not yanki or not cikti.endswith(b"KABUK_HAZIR\n"):
                raise ValueError(f"{komut!r} seri yanıt eksik: {veri[-150:]!r}")
            karsilastir(komut, yanit, cikti.removesuffix(b"KABUK_HAZIR\n").decode())
        print(f"Tek x86_64 oturumu {yol.name}: {len(girdiler)} komut ve yanıt", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    uret(yaz=p.parse_args().yaz)
