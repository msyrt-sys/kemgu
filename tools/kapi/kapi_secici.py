"""Çalışma ağacı değişikliklerini bildirime göre GNU make kapılarına dönüştürür."""

import argparse
import fnmatch
import os
import re
import subprocess
import sys

from kapi_haritasi import KOK, harita_oku, harita_metni, kaynak_grafi, surucu_kapilari
from make_tarifleri import make_programi, tarifleri_ayir, tarifleri_oku, veritabani_oku

TAM = frozenset({"test_tumu"})


def git(kok, *arg):
    return subprocess.check_output(["git", *arg], cwd=kok)


def yollar(veri):
    return [os.fsdecode(b) for b in veri.split(b"\0") if b]


def degisenler(kok, taban):
    agac = (
        git(kok, "rev-parse", "--verify", "--end-of-options", taban + "^{tree}")
        .decode("ascii")
        .strip()
    )
    fark = yollar(git(kok, "diff", "--no-renames", "--name-only", "-z", agac, "--"))
    yeni = yollar(git(kok, "ls-files", "--others", "--exclude-standard", "-z", "--"))
    return sorted(set(fark + yeni))


def kurallari_oku(metin):
    kurallar = {}
    for no, satir in enumerate(metin.splitlines(), 1):
        if not satir or satir.startswith("#"):
            continue
        desen, ayir, deger = satir.partition("\t")
        kapilar = deger.split()
        if (
            not ayir
            or desen in kurallar
            or not kapilar
            or not all(re.fullmatch(r"calistir_\w+|test_tumu", k) for k in kapilar)
        ):
            raise ValueError(f"Kapı haritası {no}. satır geçersiz")
        kurallar[desen] = frozenset(kapilar)
    return kurallar


def sec(kurallar, dosyalar, genis=None):
    sonuc = set()
    nedenler = []
    # + ile başlayan ek kurallar ilk eşleşmenin kapılarını korur.
    ekler = {d[1:]: k for d, k in kurallar.items() if d.startswith("+")}
    for yol in sorted(set(dosyalar)):
        desen = next((d for d in kurallar if not d.startswith("+") and fnmatch.fnmatchcase(yol, d)), None)
        # Yalnız geniş takımda tüketilen bir test dosyası için bütün kısa
        # takımı başlatma. Açık test_tumu kuralları her zaman geçerlidir.
        if desen is None and genis and genis.get(yol) and yol.startswith(("tests/", "test/")):
            nedenler.append((yol, "geniş takım", genis[yol]))
            continue
        kapilar = kurallar.get(desen, TAM)
        for ek, hedefler in ekler.items():
            if fnmatch.fnmatchcase(yol, ek):
                kapilar |= hedefler
        sonuc.update(kapilar)
        nedenler.append((yol, desen or "eşlenmeyen dosya", kapilar))
    return (TAM if "test_tumu" in sonuc else sonuc), nedenler


def genis_graf(kok):
    from kayit_denetimi import ALT_MAKE, SURUCU_MK, genis_hedefleri

    ana = tarifleri_oku(kok)
    veri = veritabani_oku(kok, "Makefile", SURUCU_MK)
    surucu = tarifleri_ayir(veri)
    adlar = genis_hedefleri(ana, surucu)
    # D84 birimlerinin gerçek girdi listesi make tarafından açılmıştır.
    birimler = dict(re.findall(r"^D84_([\w-]+) := (.*)$", veri, re.M))
    for ad, t in surucu.items():
        t.komut = t.komut.replace("$(D84_$@)", birimler.get(ad, ""))
        # dalgaNN-x tarifinin alt make ile çağırdığı _dalgaNN-x de tüketicidir.
        for cagri in ALT_MAKE.findall(t.komut.replace("\\\n", " ")):
            # Dalga 43 şemsiyesinin öneki ve kolları artık sabit sözcükler.
            cagri = re.sub(r"\$\(addprefix\s+([\w-]+),([\w\s-]+)\)",
                           lambda m: " ".join(m[1] + adim for adim in m[2].split()), cagri)
            for k in cagri.replace("$@", ad).split():
                if k in surucu:
                    # Kip atamasıyla alt make şemsiyeden iç tarife geçer (dalga62).
                    ic = "_" + k
                    hedef = ic if not surucu[k].komut and ic in surucu else k
                    t.onkosullar += (hedef,)
    return kaynak_grafi(kok, tarifler=surucu, kapilar=adlar)


def genis_sec(graf, dosyalar):
    return set().union(*(graf.get(yol, ()) for yol in dosyalar))


def calistir(kisa, genis):
    from kayit_denetimi import SURUCU_MK, dalga

    # test_secili üst make'in seri çalışma isteğini korur.
    seri = genis or "-j1" in os.getenv("MAKEFLAGS", "").split()
    # Sürücü tariflerinin eklediği önkoşulları kök kapılarına taşımama.
    for alt in (False, True):
        hedefler = sorted(k for k in kisa | genis if dalga(k) == alt)
        if hedefler:
            mk = ["-f", "Makefile", "-f", SURUCU_MK] if alt else []
            rc = subprocess.run([make_programi(), "-j1" if seri else "-j2", "--output-sync=target",
                                 *mk, *hedefler], cwd=KOK, check=False).returncode
            if rc:
                return rc
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--taban", default=os.environ.get("TABAN", "origin/main"))
    g.add_argument(
        "--dosya", action="append", help="Git yerine verilen dosya kümesini dene"
    )
    p.add_argument("--calistir", action="store_true")
    p.add_argument("--genis", action="store_true", help="Geniş takımın kaynak tüketicilerini de seç")
    a = p.parse_args()
    dosyalar = a.dosya if a.dosya is not None else degisenler(KOK, a.taban)
    metin = harita_oku()
    kurallar = kurallari_oku(metin)
    graf = genis_graf(KOK) if a.genis and dosyalar else {}
    kapilar, nedenler = sec(kurallar, dosyalar, graf)
    for yol, desen, hedefler in nedenler:
        print(f"{yol!r} → {desen} ({len(hedefler)} hedef)")
    # Tek sürücü içe aktarma eklerse eski tabloda başka bir alanın tüketicisi
    # eksik kalabilir. Bayat tabloda kısmi seçim güvenli değildir.
    if (
        kapilar
        and kapilar != TAM
        and any(d.startswith("drivers/") for _, d, _ in nedenler)
    ):
        guncel = harita_metni(surucu_kapilari(KOK, kaynak_grafi(KOK)), metin)
        if metin != guncel:
            print("Sürücü bağımlılıkları değişti, harita yenilenene kadar tam takım.")
            kapilar = TAM
    genis = genis_sec(graf, dosyalar)
    sirali = sorted(kapilar | genis)
    print("Seçim:", " ".join(sirali) if sirali else "değişiklik yok", flush=True)
    if a.calistir and sirali:
        return calistir(kapilar, genis)
    return 0


if __name__ == "__main__":
    sys.exit(main())
