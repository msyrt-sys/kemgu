"""Madde çiftlerinin tamamını hem insan hem makine tanısıyla doğrula."""
from pathlib import Path
import re
import tempfile
import time

from madde import DIZIN, TANIM, dogrula
from tanik import DER, YENI, katalog, kos
import ayrisma
from kahin import beklenti, karsilastir, calistir
from rapor import rapor

TABLO = DIZIN / "ornek.tsv"


def baglar(veri, metin, kat):
    baslik, *satirlar = metin.splitlines()
    if baslik != "madde\tkabul\tret:kod":
        raise ValueError("Örnek tablosunun başlığı yanlış")
    tablo = {}
    for satir in satirlar:
        madde, kabul, ret = satir.split("\t")
        if madde in tablo or not kabul or not ret:
            raise ValueError(f"{madde} çift veya örneksiz")
        adlar = kabul.split(",")
        olumsuz = []
        for cift in ret.split(","):
            ad, kod = cift.rsplit(":", 1)
            if not re.fullmatch(r"[A-Z]+\d{3}[a-z]?", kod) or ad not in kat or kat[ad].kod != kod:
                raise ValueError(f"{madde} ret örneği veya kodu yanlış {cift}")
            olumsuz.append(ad)
        if any(ad not in kat or kat[ad].kod for ad in adlar):
            raise ValueError(f"{madde} kabul örneği yanlış {kabul}")
        if all(kat[ad].yol for ad in adlar):
            raise ValueError(f"{madde} çalıştırılabilir örneksiz")
        if len(set(adlar + olumsuz)) != len(adlar + olumsuz):
            raise ValueError(f"{madde} yinelenen örnek")
        anilan = set(re.findall(r"\b([A-Z]+\d{3}[a-z]?)(?![a-zA-Z0-9])", veri.get(madde, "")))
        eksik = anilan - {kat[ad].kod for ad in olumsuz}
        if eksik:
            raise ValueError(f"{madde} metindeki tanı örneksiz {sorted(eksik)}")
        tablo[madde] = adlar, olumsuz
    if tablo.keys() != veri.keys():
        raise ValueError(f"Madde ile örnek farklı {sorted(veri.keys() ^ tablo.keys())}")
    zorunlu = {ad for grup in YENI for ad, _ in grup()}
    zorunlu.update(ad for ad in kat if ad.startswith("DT-"))
    bos = zorunlu - {ad for cift in tablo.values() for yon in cift for ad in yon}
    if bos:
        raise ValueError(f"Maddeye bağlanmayan örnekler {sorted(bos)}")
    return tablo


def yaz(dizin, o):
    if o.yol:
        return o.yol
    for ad, metin in o.moduller.items():
        yol = dizin / ad
        if not yol.resolve().is_relative_to(dizin.resolve()) or ad == "ana.kem":
            raise ValueError(f"Geçersiz modül {ad}")
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(metin.encode())
    ana = dizin / "ana.kem"
    ana.write_bytes(o.kaynak.encode())
    return ana


# Bir bildirim birkaç ihlal taşıyabilir. Ardışık aynı kodlar da korunur.
EK_TANI = {
    "özellik-adı-ret": "T031", "sıradan-tip-ret": "L001",
    "DT-BEL-004#2": "E012", "DT-ES-001#2": "DRF006", "DT-SOZ-003#6": "L014",
    "DT-SOZ-003#7": "P071", "DT-SOZDIZIM-003#3": "E012", "kopyalanan-ret": "G006",
    "lineer-ret": "L001", "miras-ret": "T016", "uye-ret": "T001", "yorum-ret": "P071",
}


def kontrol(ad, yol, o):
    d = kos(DER, "--checkdump", yol)
    c = kos(DER, "--check", yol)
    ileti = (c.stdout + c.stderr).decode()
    if d.returncode or (d.stderr and not (ad == "oge-ret" and d.stderr.startswith(b"T022: ")
                                            and c.stderr.startswith(d.stderr))):
        raise ValueError(f"Döküm alınamadı {d.returncode} {d.stderr!r}")
    if not o.kod:
        if c.returncode or not ileti.startswith("OK:") or d.stdout != b"OK\n":
            raise ValueError(f"Kabul bekleniyordu {c.returncode} {d.stdout!r}")
        return "OK"
    kodlar = re.findall(r"^hata\[(\w+)\]:", ileti, re.M)
    satirlar = d.stdout.decode().splitlines()
    bek = [o.kod] + ([EK_TANI[ad]] if ad in EK_TANI else [])
    if (c.returncode != 1 or kodlar != bek or len(satirlar) != len(bek)
            or any(not re.fullmatch(rf"{kod}\t[1-9]\d*\t[1-9]\d*", s)
                   for kod, s in zip(bek, satirlar))
            or any(not re.search(soz, ileti) for soz in o.ileti)):
        raise ValueError(f"{o.kod} bekleniyordu {c.returncode} {kodlar} {d.stdout!r}")

    return ",".join(s.replace("\t", ":") for s in satirlar)


def llvm_ret(ir, konum):
    # LLVM yolu aynı hatayı birden çok geçişte yazabiliyor. Her farklı
    # konumu ve sırasını koru. Dökümdeki yinelenen kodlar ayrı sınandı.
    tani = re.findall(r"^([A-Z]+\d+[a-z]? \d+ \d+)$", ir.stderr.decode(), re.M)
    gelen = list(dict.fromkeys(t.replace(" ", ":") for t in tani))
    if ir.returncode != 1 or ir.stdout or gelen != list(dict.fromkeys(konum.split(","))):
        raise ValueError(f"LLVM ret {konum} bekleniyordu {ir.returncode} {ir.stderr[:300]!r}")


def sozcuk(dizin):
    yol = dizin / "soz.kem"
    anahtarlar = re.findall(r"^\| (\w+) \| ([A-Z_]+) \|$", (TANIM.parent / "anahtar.md").read_text(
        encoding="utf-8"), re.M)
    if len(dict(anahtarlar)) != 46:
        raise ValueError("DT-SOZ-001.12 anahtar sayısı")
    yol.write_bytes((" ".join(ad for ad, _ in anahtarlar) + "\n1..2 -3\n").encode())
    d = kos(DER, "--token", yol)
    if d.returncode or [s.partition("\t")[0] for s in d.stdout.decode().splitlines()] != [
            *(tur for _, tur in anahtarlar), "TAMSAYI", "ARALIK", "TAMSAYI", "EKSI", "TAMSAYI", "DOSYA_SONU"]:
        raise ValueError(f"DT-SOZ-002.05/06 {d.stdout!r}")


def denetle():
    bas = time.monotonic()
    veri = dogrula(TANIM.read_text(encoding="utf-8"))
    kat = katalog()
    tablo = baglar(veri, TABLO.read_text(encoding="utf-8"), kat)
    iyi, kotu = (set().union(*grup) for grup in zip(*tablo.values()))
    hatalar = []
    olcum = {}
    sayi = panik = 0
    with tempfile.TemporaryDirectory(dir=Path("build").resolve()) as td:
        kok = Path(td)
        sozcuk(kok)
        nesne = kos("clang", "-c", "test/dilkural129/panik.c", "-o", kok / "panik.o")
        if nesne.returncode:
            raise ValueError(f"Panik nesnesi {nesne.stderr!r}")
        for i, ad in enumerate(sorted(iyi | kotu)):
            dizin = kok / str(i)
            dizin.mkdir()
            o = kat[ad]
            yol = yaz(dizin, o)
            try:
                konum = kontrol(ad, yol, o)
                if o.yol and not o.kod:
                    olcum[ad] = ("tip kabulü", konum)
                    continue  # Kural korpusu yalnız tip denetimine yönelik parçalar taşır.
                ir = kos(DER, "--llvm", yol)
                if o.kod:
                    llvm_ret(ir, konum)
                    olcum[ad] = (o.kod, konum)
                    continue
                if ir.returncode or not ir.stdout:
                    raise ValueError(f"LLVM {ir.returncode} {ir.stderr[:300]!r}")
                gelen = calistir(kos, dizin, ir.stdout, o)
                olcum[ad] = (repr(beklenti(ad, o)), repr(gelen))
                karsilastir(ad, o, gelen)
                sayi += 1
                panik += o.cikis == -6
            except ValueError as hata:
                hatalar.append(f"{ad} {hata}")
    if hatalar:
        raise ValueError("\n".join(hatalar))
    olcum["C239-001"] = ayrisma.dene()
    rapor(veri, tablo, olcum)
    print(f"{sayi} yürütme, {panik} beklenen panik")
    print(f"{len(tablo)} madde, {len(iyi)} kabul, {len(kotu)} ret, {time.monotonic()-bas:.2f} sn")


if __name__ == "__main__":
    denetle()
