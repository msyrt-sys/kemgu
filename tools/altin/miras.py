"""C birim sınamalarının dondurulmuş, derleyiciden bağımsız beklentileri."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lsp"))
from kos import dene

KOK = Path("test/c_mirasi")
TABLO = KOK / "beklenti.tsv"
BASLIK = "sınama\tkaynak\tsha256\tkip\tbeklenti\taçık KEMGU farkı"
ENVANTER = Path("docs/drivers/codex82_c_testleri.tsv")


def karma(yol):
    return hashlib.sha256(yol.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def bolgeler(ir):
    """SSA numaraları yerine işlev başına sıralı tahsis bölgesi."""
    sonuc = {}
    for ad, govde in re.findall(r"^define [^@\n]+@(\w+)\([^\n]*\{(.*?)^}", ir, re.M | re.S):
        yerel = set(re.findall(r"(%\w+) = call ptr @kdl_bolge_olustur\(\)", govde))
        dizi = []
        for deger in re.findall(r"call ptr @kdl_dizi_olustur\(ptr ([^,]+),", govde):
            if deger.startswith("%rho"):
                dizi.append("çağıran")
            elif deger in yerel:
                dizi.append("yerel")
            else:
                raise ValueError(f"{ad}: tanımsız bölge {deger}")
        sonuc[ad] = dizi
    if "f" not in sonuc:
        raise ValueError("f işlevi yok")
    return sonuc


def olc(derleyici, yol, kip):
    if kip == "lsp":
        gonder = json.loads(yol.read_text(encoding="utf-8"))["adimlar"][0]["gonder"]
        if gonder[1]["params"]["textDocument"]["text"] != yol.with_suffix(".kem").read_text(encoding="utf-8"):
            raise ValueError(f"{yol}: oturum farklı belge açıyor")
        dene(derleyici, yol)
        return "oturum"
    if kip == "ast+tanı":
        return [olc(derleyici, yol, k) for k in ("ast", "tanı")]
    bayrak = {"sözcük": "--token", "ast": "--ast", "tanı": "--checkdump", "bölge": "--llvm"}[kip]
    p = subprocess.run([derleyici, bayrak, yol.as_posix()], capture_output=True, timeout=15)
    if p.returncode not in ((0, 1) if kip == "ast" else (0,)) or not p.stdout:
        raise ValueError(f"{yol} {bayrak} rc={p.returncode} {p.stderr[:180]!r}")
    cikti = p.stdout.decode("utf-8").replace("\r\n", "\n")
    if kip == "bölge":
        return bolgeler(cikti)
    if kip == "tanı":
        return [s.replace("\t", ":") for s in cikti.splitlines()]
    # AST derinliği, türü, yükü ve konumu. Sözcükte konum ve bayt
    # ofseti de korunur. Son satırdaki DOSYA_SONU dahil.
    satirlar = [s.split("\t") for s in cikti.splitlines()]
    if any(len(s) < 5 for s in satirlar):
        raise ValueError(f"{yol}: bozuk {kip} çıktısı")
    return satirlar


def satirlar(tablo):
    baslik, *veri = tablo.read_text(encoding="utf-8").splitlines()
    if baslik != BASLIK or not veri:
        raise ValueError("boş veya yanlış miras tablosu")
    gereken = set()
    for satir in ENVANTER.read_text(encoding="utf-8").splitlines()[1:]:
        dosya, no, _, _, tur, karsilik, _ = satir.split("\t")
        if tur != "iç yapı" and karsilik == "YOK":
            gereken.add(Path(dosya).stem[5:] + ":" + no)
    aciklar = {s.split("\t")[0] for s in Path("test/gomulu_korpus/acik.tsv").read_text(
        encoding="utf-8").splitlines() if not s.startswith("#")}
    gorulen = set()
    kaynaklar = set()
    for satir in veri:
        ad, dosya, ozet, kip, beklenen, acik = satir.split("\t")
        yol = Path(dosya)
        if ad in gorulen or not yol.is_file() or karma(yol) != ozet:
            raise ValueError(f"{ad} yinelenen sınama veya değişmiş kaynak {yol}")
        if acik != "-" and (kip != "tanı" or yol.name not in aciklar):
            raise ValueError(f"{ad}: kayıt dışı istisna")
        gorulen.add(ad)
        kaynaklar.add(yol)
        if kip == "lsp":
            kaynaklar.add(yol.with_suffix(".kem"))
        yield ad, yol, kip, json.loads(beklenen), json.loads(acik) if acik != "-" else None
    if gorulen != gereken:
        raise ValueError(f"envanter farkı {sorted(gorulen ^ gereken)}")
    yerel = {p for p in KOK.iterdir() if p.suffix in (".kem", ".json")}
    # Matematik, iki içe aktarma sınamasının ortak modülüdür.
    if yerel != {p for p in kaynaklar if p.parent == KOK} | {KOK / "matematik.kem"}:
        raise ValueError("miras dizininde eksik veya sahipsiz kaynak")


def denetle(derleyici, tablo=TABLO, c=False):
    veri = list(satirlar(tablo))

    def bir(satir):
        ad, yol, kip, beklenen, acik = satir
        if acik is not None and not c:
            beklenen = acik
        gelen = olc(derleyici, yol, kip)
        if gelen != beklenen:
            raise ValueError(f"{ad} {yol}: beklenen {beklenen}, gelen {gelen}")

    with ThreadPoolExecutor(4) as h:
        list(h.map(bir, veri))
    print(f"Miras {derleyici}: {len(veri)} sınama {dict(Counter(s[2] for s in veri))}, "
          f"{sum(s[-1] is not None for s in veri)} kayıtlı tanı farkı")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derleyici", required=True)
    p.add_argument("--c", action="store_true", help="C referansının beklentilerini kullan")
    p.add_argument("--tablo", type=Path, default=TABLO)
    a = p.parse_args()
    try:
        denetle(a.derleyici, a.tablo, a.c)
    except (OSError, ValueError, TimeoutError, subprocess.TimeoutExpired) as hata:
        raise SystemExit(str(hata))
