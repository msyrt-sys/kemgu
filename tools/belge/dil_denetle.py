"""Dil tanımını ve iki derleyicideki bütün işaretli örnekleri denetle."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import unquote

import dil_uret
from dil_editor import RAPOR, karsilastir
from ornek_denetle import KOD, Ornek, calistir, dene

DIZIN = dil_uret.DIZIN
TANIM = DIZIN / dil_uret.ANA
KIMLIK = r"DT-(?:SOZ|SOZDIZIM|TIP|MOD|BEL|ES|CAL|YER)-[0-9]{3}"
BASLIK = re.compile(rf'^<a id="([^"]+)"></a>\n\n### ({KIMLIK}) (.+)$', re.M)
ORNEK = re.compile(
    rf"^<!-- (?:kos cikis=(\d+)|ret ({KOD}) satir=([1-9]\d*)) -->\n"
    r"^```kemgu\n((?:(?!^```).*\n)+)^```$"
    r"(?:\n^```cikti\n((?:(?!^```).*\n)*)^```$)?", re.M)


def oku(metin):
    kurallar = {}
    basliklar = list(BASLIK.finditer(metin))
    if not basliklar or len(basliklar) != len(re.findall("^### ", metin, re.M)):
        raise ValueError("Kural başlığı veya bağlantı çapası eksik")
    for baslik in basliklar:
        capa, kimlik, _ = baslik.groups()
        if kimlik in kurallar or capa != kimlik.lower():
            raise ValueError(f"{kimlik} yinelenmiş veya çapayla uyuşmuyor")
        # Sonraki kuralın veya bölümün örneklerini bu kurala yazma.
        parca = re.split(r'^## |^<a id=', metin[baslik.end():], maxsplit=1, flags=re.M)[0]
        if not parca.partition("<!--")[0].strip():
            raise ValueError(f"{kimlik} kural metni yok")
        ornekler = kurallar[kimlik] = []
        for m in ORNEK.finditer(parca):
            cikis, kod, satir, kaynak, cikti = m.groups()
            if (cikis is None) != (cikti is None) or not kaynak.strip():
                raise ValueError(f"{kimlik} kaynak veya çıktı bloğu yanlış")
            o = Ornek(kimlik, kaynak, "ret" if kod else "kos", kod or cikis, cikti)
            ornekler.append((o, satir))
        if {o.tur for o, _ in ornekler} != {"kos", "ret"}:
            raise ValueError(f"{kimlik} geçerli ve geçersiz örnek gerekli")
    # Kimliği olmayan örnekler ve ikinci, bozuk bir blok da kapıyı düşürür.
    artik = ORNEK.sub("", metin)
    if (sum(map(len, kurallar.values())) != len(list(ORNEK.finditer(metin)))
            or re.search(r"^\s*(?:```(?:kemgu|cikti)|<!-- (?:kos|ret))", artik, re.M)):
        raise ValueError("Sahipsiz veya hatalı örnek")
    return kurallar


def baglantilar(dizin):
    kok = Path.cwd().resolve()
    for yol in dizin.rglob("*.md"):
        metin = dil_uret.oku(yol)
        if yol.name != TANIM.name and "```kemgu" in metin:
            raise ValueError(f"{yol} içinde sahipsiz örnek")
        capalar = re.findall(r'<a id="([^"]+)"></a>', metin)
        if len(capalar) != len(set(capalar)):
            raise ValueError(f"{yol} içinde yinelenmiş çapa")
        for adres in re.findall(r"\]\(([^)]*)\)", metin):
            ad, ayrac, capa = unquote(adres).partition("#")
            hedef = (yol.parent / ad if ad else yol).resolve()
            if not hedef.is_relative_to(kok) or not hedef.is_file():
                raise ValueError(f"{yol} bozuk bağlantı: {adres}")
            if ayrac and f'<a id="{capa}"></a>' not in dil_uret.oku(hedef):
                raise ValueError(f"{yol} çapa yok: {adres}")


def gramer(metin, anahtarlar):
    govde = "\n".join(re.findall(r"^```ebnf\n(.*?)^```$", metin, re.S | re.M))
    terminaller = set(re.findall(r'"([^"]+)"', govde))
    # Ayrılmış bölge sözcüğüne bağlanan bir üretim yok.
    eksik = set(anahtarlar) - terminaller - {"bölge"}
    if eksik:
        raise ValueError(f"EBNF anahtarları eksik: {sorted(eksik)}")
    sade = re.sub(r'"[^"]+"|\?[^?]+\?', " ", govde)
    uretimler = {}
    for parca in sade.strip().split(";"):
        if not parca.strip():
            continue
        ad, esit, sag = parca.partition("=")
        ad = ad.strip()
        if not ad.isidentifier() or ad in uretimler or not esit or "=" in sag:
            raise ValueError(f"EBNF üretimi bozuk: {ad}")
        uretimler[ad] = set(re.findall(r"\w+", sag))
    bekleyen = {"dosya"}
    gorulen = set()
    while bekleyen:
        ad = bekleyen.pop()
        if ad not in uretimler:
            raise ValueError(f"EBNF tanımsız: {ad}")
        gorulen.add(ad)
        bekleyen.update(uretimler[ad] - gorulen)
    if gorulen != uretimler.keys():
        raise ValueError(f"EBNF erişilmiyor: {uretimler.keys() - gorulen}")


def oncelikler(metin):
    """İfade üretimlerinden düşükten yükseğe ikili işleç kümelerini çıkar."""
    govde = metin.split("ifade = veya ;", 1)[1].split("önek =", 1)[0]
    katlar = []
    beklenen = "veya"
    for satir in govde.strip().splitlines():
        m = re.fullmatch(r'(\w+) = (\w+) \{ (.*?) \2 \} ;', satir)
        if not m or m[1] != beklenen:
            raise ValueError(f"EBNF öncelik zinciri bozuk: {satir}")
        beklenen = m[2]
        katlar.append(re.findall(r'"([^"]+)"', m[3]))
    tablo = {int(no): re.findall(r"`([^`]+)`", satir.replace(r"\|", "|"))
             for no, satir in re.findall(r"^\| (\d+) \| (.*) \| soldan \|$", metin, re.M)}
    if beklenen != "önek" or any(tablo.get(i) != k for i, k in enumerate(katlar, 1)):
        raise ValueError("İkili işleç tablosu ile EBNF uyuşmuyor")
    return katlar


def derleyici_oncelikleri():
    c = dil_uret.ayikla(dil_uret.oku("src/ifade.c"))
    sayi = dict(re.findall(r"(ONC_\w+)\s*=\s*(\d+)", c))
    ikili = c.split("static int ikili_oncelik(")[1].split("default:")[0]
    ilk = {ad: int(sayi[kat])
           for grup, kat in re.findall(r"((?:case TOK_\w+:\s*)+)return (ONC_\w+);", ikili)
           for ad in re.findall(r"TOK_(\w+)", grup)}
    kem = dil_uret.oku("selfhost/codegen.kem").split("işlev ikili_onc(")[1].split("\n}")[0]
    ikinci = {ad: int(kat)
              for grup, kat in re.findall(r'eğer (metin_esit\(t, [^{}]+) \{ ver (\d+);', kem)
              for ad in re.findall(r'"(\w+)"', grup)}
    if not ilk or ilk != ikinci:
        raise ValueError(f"İki derleyicide öncelikler ayrıştı: {ilk.items() ^ ikinci.items()}")
    return ilk


def sozcukler(anahtarlar, katlar):
    adlar = {a: t.removeprefix("TOK_") for a, t in anahtarlar.items()}
    for ad in "opak Dizi mimari şablon çevrim girdi çıktı bozulan gönderen alan".split():
        adlar[ad] = "TANIMLAYICI"
    islecler = {op: i for i, kat in enumerate(katlar, 1) for op in kat}
    oncelik = derleyici_oncelikleri()
    with tempfile.TemporaryDirectory(dir="build") as td:
        kaynak = Path(td) / "soz.kem"
        kaynak.write_bytes(("\n".join([*adlar, *islecler]) + "\n").encode("utf-8"))
        for ad in ("kemgu", "codegen"):
            sonuc = calistir([shutil.which(f"build/{ad}"), "--token", kaynak], stderr=subprocess.STDOUT)
            turler = [s.partition("\t")[0] for s in sonuc.stdout.splitlines()]
            gercek = dict(zip(turler[len(adlar):-1], islecler.values()))
            if (sonuc.returncode or turler[:len(adlar)] != list(adlar.values())
                    or len(turler) != len(adlar) + len(islecler) + 1
                    or turler[-1] != "DOSYA_SONU" or gercek != oncelik):
                raise ValueError(f"{ad} sözcük dökümü farklı: {sonuc.stdout}")


def denetle():
    kurallar = oku(dil_uret.oku(TANIM))
    dil_uret.denetle()
    baglantilar(DIZIN)
    anahtarlar = dict(dil_uret.anahtarlar())
    ebnf = dil_uret.oku(DIZIN / "gramer.md")
    gramer(ebnf, anahtarlar)
    katlar = oncelikler(ebnf)
    sozcukler(anahtarlar, katlar)
    if karsilastir(ebnf, katlar) != dil_uret.oku(RAPOR):
        raise ValueError("Editör karşılaştırması bayat. dil_editor.py --yaz ile yenileyin.")
    dizin = dil_uret.oku(DIZIN / "dizin.md")
    liste = re.findall(rf"^\| \[({KIMLIK})\]", dizin, re.M)
    if list(kurallar) != liste:
        raise ValueError("Kural dizini eksik veya sırası yanlış")
    hatalar = []
    sayi = 0
    for kimlik, ornekler in kurallar.items():
        for o, satir in ornekler:
            for ad in ("kemgu", "codegen"):
                with tempfile.TemporaryDirectory(dir="build") as td:
                    try:
                        dene(o, ad, Path(td))
                        if satir:
                            # --check ret kodunu ve ileti başlığını dene sınadı.
                            # Dökümde aynı tanının örnek içindeki yerini de doğrula.
                            komut = [shutil.which(f"build/{ad}"), "--checkdump", Path(td) / "ornek.kem"]
                            sonuc = calistir(komut, stderr=subprocess.STDOUT)
                            konum = rf"^{o.beklenen}\t{satir}\t\d+$"
                            if sonuc.returncode or not re.search(konum, sonuc.stdout, re.M):
                                raise ValueError(f"{o.beklenen}:{satir} bekleniyor, gelen {sonuc.stdout!r}")
                        sayi += 1
                    except (ValueError, OSError, subprocess.SubprocessError) as hata:
                        hatalar.append(f"{kimlik} {ad} {hata}")
    if hatalar:
        raise ValueError("\n".join(hatalar))
    print(f"Dil tanımı geçti. {len(kurallar)} kural, {sayi} doğrulama (kemgu + codegen).")


if __name__ == "__main__":
    try:
        denetle()
    except (ValueError, OSError, subprocess.SubprocessError) as hata:
        raise SystemExit(str(hata))
