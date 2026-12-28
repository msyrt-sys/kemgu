"""H2 ve H8 için cümle ile tanım örneği arasındaki bağ."""
import sys
import tempfile
import time
import dt129
import sayi129
import yer129
import panik129
from ornek129 import Ayrisma, DER, dene, kos
from pathlib import Path
import hashlib
import re

from dil_denetle import BASLIK, ORNEK, TANIM, oku

DIZIN = Path("test/dilkural129")


def cumleler(metin):
    for baslik in BASLIK.finditer(metin):
        kural = baslik[2]
        govde = re.split(r'^## |^<a id=', metin[baslik.end():], 1, flags=re.M)[0]
        duz = " ".join(ORNEK.sub(" ", govde).split())
        # Bağlantı içindeki nokta ve sıra sayısı (“i. şeridi”) sınır değil.
        for no, s in enumerate(re.split(r'(?<!`i`\.)(?<!\.\.)(?<=\.) ', duz), 1):
            yield f"{kural}.{no:02}", s


def envanter(metin, tablo):
    kurallar = oku(metin)
    eski = {"bag", "gramer", "imza", "tani", "token", "check", "dump"}
    for k, ornekler in kurallar.items():
        eski.update(f"{k}#{n}" for n in range(1, 1 + len(ornekler)))
    for yol in Path("test/kural_korpus").glob("*.kem"):
        bas = yol.read_text(encoding="utf-8").splitlines()[0]
        if bas.startswith("// RET "):
            eski.add("k" + bas.split()[-1])
    baslik, *satirlar = tablo.splitlines()
    if baslik != "kimlik\tözet\ttür\tönceki\tsha256" or not satirlar:
        raise ValueError("Boş veya hatalı envanter")
    bos = set()
    for (ad, s), satir in zip(cumleler(metin), satirlar, strict=True):
        kimlik, ozet, tur, kanit, iz = satir.split("\t")
        if ad != kimlik or hashlib.sha256(s.encode()).hexdigest() != iz:
            raise ValueError(f"{ad} cümle değişti, envanteri gözden geçirin")
        if not 1 <= len(ozet.split()) <= 12 or tur not in {
                "kabul", "ret", "çalışma sonucu", "panik", "üretim"}:
            raise ValueError(f"{ad} özet veya tür yanlış")
        if kanit == "-":
            bos.add(ad)
        elif set(kanit.split(",")) - eski:
            raise ValueError(f"{ad} önceki doğrulama bulunamadı")
    print(f"{len(kurallar)} DT, {len(satirlar)} cümle, {len(bos)} taban boşluğu")
    return bos


def bekleyenler():
    liste = {}
    numara = set()
    for satir in (DIZIN / "bekleyen.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        no, ad, bek, gelen, neden = satir.split("\t")
        if (not re.fullmatch(r"C129-\d{3}", no) or not neden.strip()
                or ad in liste or no in numara or not gelen):
            raise ValueError(f"Geçersiz istisna {satir}")
        liste[ad] = (no, bek, gelen)
        numara.add(no)
    return liste


def denetle():
    bas = time.monotonic()
    metin = TANIM.read_text(encoding="utf-8")
    bos = envanter(metin, (DIZIN / "cumle.tsv").read_text(encoding="utf-8"))
    tum = dict(cumleler(metin))
    kalan = bekleyenler()
    gorulen = set()
    hatalar = []
    with tempfile.TemporaryDirectory(dir=Path("build").resolve()) as td:
        kok = Path(td)
        # DT-SOZ-002.05 ve .06 tek başına birer geçerli ifade değildir.
        soz = kok / "soz.kem"
        soz.write_bytes(b"1..2 -3\n")
        r = kos([DER, "--token", soz])
        if r.returncode or [x.split("\t")[0] for x in r.stdout.decode().splitlines()] != [
                "TAMSAYI", "ARALIK", "TAMSAYI", "EKSI", "TAMSAYI", "DOSYA_SONU"]:
            raise ValueError("DT-SOZ-002 aralık/eksi")
        bos -= {"DT-SOZ-002.05", "DT-SOZ-002.06"}
        panik129.kaynak(kok)
        panik129.windows_dali(kok)
        for grup in (dt129.dil, dt129.modul, dt129.ayni, dt129.bellek, dt129.es,
                     sayi129.sayi, yer129.yerlesik, panik129.panik, panik129.kutuphane):
            adet = 0
            for o in grup():
                bag = set(o.kimlikler())
                if not bag or bag - tum.keys() or o.ad in gorulen:
                    raise ValueError(f"{o.ad} eksik bağ veya yinelenen örnek")
                gorulen.add(o.ad)
                bos -= bag
                adet += 1
                kayit = kalan.pop(o.ad, None)
                try:
                    dene(o, kok)
                except ValueError as e:
                    bek = o.ret or ("panik" if "PANIK: " in o.hata else "kabul")
                    if not (kayit and isinstance(e, Ayrisma) and (bek, e.gelen) == kayit[1:]):
                        hatalar.append(f"{o.ad} {bek} bekleniyor, {e}")
                    else:
                        print(f"{kayit[0]} {o.ad} bekliyor ({bek} yerine {e.gelen})")
                else:
                    if kayit:
                        hatalar.append(f"{kayit[0]} düzeldi, bekleyenden çıkarın")
            if not adet:
                raise ValueError(f"{grup.__name__} sıfır örnek")
            print(f"{grup.__name__} {adet} örnek")
    if kalan or hatalar:
        raise ValueError(f"Çalışmayan kayıtlar {kalan}\n" + "\n".join(hatalar))
    if bos:
        raise ValueError(f"Örneği olmayan cümleler {sorted(bos)}")
    print(f"{len(gorulen)} örnek, {time.monotonic()-bas:.2f} sn")


def yenile():
    """Metni aynı kalan cümlenin satırını taşı; değişeni yaz, özetini insan gözden geçirsin."""
    yol = DIZIN / "cumle.tsv"
    baslik, *satirlar = yol.read_text(encoding="utf-8").splitlines()
    eski, sirali = {}, {}
    for s in satirlar:
        kimlik, *orta, iz = s.split("\t")
        eski[kimlik.split(".")[0], iz] = orta
        sirali[kimlik] = orta
    yeni = [baslik]
    for ad, s in cumleler(TANIM.read_text(encoding="utf-8")):
        iz = hashlib.sha256(s.encode()).hexdigest()
        orta = eski.get((ad.split(".")[0], iz))
        if orta is None:
            orta = sirali.get(ad, ["YENİ", "kabul", "-"])
            print(f"GÖZDEN GEÇİR {ad} [{orta[0]}] {s}")
        yeni.append("\t".join([ad, *orta, iz]))
    yol.write_bytes(("\n".join(yeni) + "\n").encode())


if __name__ == "__main__":
    yenile() if sys.argv[1:] == ["--yenile"] else denetle()
