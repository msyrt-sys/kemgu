"""Yerel paketleri adlarına göre tek bir geçici modül dizininde topla."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from bicim import KEMGU, belirtecler

BILDIRIM = "kemgu.json"


def tekil(ciftler):
    alanlar = dict(ciftler)
    if len(alanlar) != len(ciftler):
        raise ValueError("Yinelenen bildirim alanı")
    return alanlar


def ad_denetle(ad):
    if (not isinstance(ad, str) or not re.fullmatch(r"[a-zA-Z_çğıöşüÇĞİÖŞÜ][a-zA-Z_çğıöşüÇĞİÖŞÜ0-9]*", ad)
            or ad == "main"):
        raise ValueError(f"Geçersiz paket adı {ad!r}")


def adlari_dogrula(adlar):
    # Ayrı süreç açmadan bütün grafiği tek --token çağrısında doğrula.
    veri = "\n".join(adlar).encode()
    for tur, i, n in belirtecler(veri):
        if tur not in (b"TANIMLAYICI", b"DOSYA_SONU"):
            raise ValueError(f"Geçersiz paket adı {veri[i:i+n].decode()!r}")


def oku(kok):
    yol = kok / BILDIRIM
    try:
        veri = json.loads(yol.read_bytes().decode(), object_pairs_hook=tekil)
        if not isinstance(veri, dict) or veri.keys() != {"ad", "yerel"} or not isinstance(veri["yerel"], dict):
            raise ValueError("ad ve yerel alanları gerekli")
        ad_denetle(veri["ad"])
        for ad, konum in veri["yerel"].items():
            if not isinstance(konum, str) or not konum.strip() or re.search(r"[:\\\x00-\x1f]|^//", konum):
                raise ValueError(f"{ad} için yalnız yerel klasör belirtin")
        return veri
    except (ValueError, OSError) as e:
        raise ValueError(f"Bozuk paket {yol} · {e}") from e


def yaz(kok, veri):
    with tempfile.TemporaryDirectory(dir=kok) as td:
        dosya = Path(td) / BILDIRIM
        dosya.write_bytes((json.dumps(veri, ensure_ascii=False, indent=2) + "\n").encode())
        os.replace(dosya, kok / BILDIRIM)


def yeni(kok, ad):
    ad_denetle(ad)
    adlari_dogrula([ad])
    kok.mkdir()
    yaz(kok, {"ad": ad, "yerel": {}})
    (kok / "kutup.kem").write_bytes("genel işlev sayi() -> tam32 { ver 42; }\n".encode())
    (kok / "ana.kem").write_bytes(
        f"kullan {ad};\nişlev main() -> tam32 {{ yazdir_tam({ad}::sayi()); ver 0; }}\n".encode())
    (kok / "sinama.kem").write_bytes(
        f"kullan {ad};\nişlev dene_sayi() -> mantıksal {{ ver {ad}::sayi() == 42; }}\n".encode())
    print("Oluşturuldu", kok)


def moduller(kok, ilk):
    yollar = {}
    yigin = []
    biten = set()

    def gez(dizin, ad):
        if dizin in yigin:
            zincir = [*yigin[yigin.index(dizin):], dizin]
            raise ValueError("Bağımlılık döngüsü · " + " → ".join(map(str, zincir)))
        if ad in yollar and yollar[ad] != dizin:
            raise ValueError(f"Aynı paket adı {ad} · {yollar[ad]} ve {dizin}")
        if (dizin, ad) in biten:
            return
        veri = ilk if dizin == kok else oku(dizin)
        if veri["ad"] != ad:
            raise ValueError(f"Paket adı uyuşmuyor · {dizin} beklenen {ad}, bulunan {veri['ad']}")
        if not (dizin / "kutup.kem").is_file():
            raise ValueError(f"Eksik kitaplık · {dizin / 'kutup.kem'}")
        yollar[ad] = dizin
        yigin.append(dizin)
        for alt, konum in veri["yerel"].items():
            gez((dizin / konum).resolve(), alt)
        yigin.pop()
        biten.add((dizin, ad))

    gez(kok, ilk["ad"])
    adlari_dogrula(yollar)
    return yollar


def ekle(kok, yer):
    veri = oku(kok)
    ad = oku(yer)["ad"]
    if ad in veri["yerel"]:
        raise ValueError(f"Bağımlılık zaten var · {ad}")
    veri["yerel"][ad] = Path(os.path.relpath(yer, kok)).as_posix()
    moduller(kok, veri)
    yaz(kok, veri)
    print("Eklendi", ad)


def hazirla(kok, dizin):
    veri = oku(kok)
    yollar = moduller(kok, veri)
    for ad, yer in yollar.items():
        (dizin / (ad + ".kem")).write_bytes((yer / "kutup.kem").read_bytes())
    for ad, yer in yollar.items():
        p = subprocess.run([KEMGU, "--check", ad + ".kem"], cwd=dizin, stdout=subprocess.PIPE)
        if p.returncode:
            raise ValueError(f"Kitaplık derlenemedi · {yer / 'kutup.kem'}")
    return veri["ad"]
