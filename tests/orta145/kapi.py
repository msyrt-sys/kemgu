"""Kökten çalıştır. Karşılaştırma, tek program veya canlı bozma deneyi."""
import argparse
import importlib
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

KOK = Path.cwd()
ORNEK = KOK / "examples/orta"
# Harita üreticisi yalnız sabit dizinli Path.glob çağrılarını izler.
MODULLER = {
    "tablo": list(Path("examples/orta/tablo").glob("*.kem")),
    "markdown": list(Path("examples/orta/markdown").glob("*.kem")),
    "satranc": list(Path("examples/orta/satranc").glob("*.kem")),
    "defter": list(Path("examples/orta/defter").glob("*.kem")),
    "yorum": list(Path("examples/orta/yorum").glob("*.kem")),
    "rota": list(Path("examples/orta/rota").glob("*.kem")),
    "duzen": list(Path("examples/orta/duzen").glob("*.kem")),
    "ders": list(Path("examples/orta/ders").glob("*.kem")),
}
ORTAK = list(Path("examples/orta").glob("*.kem"))
DERLEYICI = KOK / ("build/kemgu.exe" if os.name == "nt" else "build/kemgu")
BAS = time.monotonic()


def bellek():
    yol = Path("/proc/meminfo")
    if yol.exists():
        satir = next(x for x in yol.read_text().splitlines() if x.startswith("MemAvailable:"))
        if int(satir.split()[1]) < 10 * 1024**2:
            raise SystemExit("ORTA145 MemAvailable 10 GiB altında")


def kos(komut, dizin, cikti=None, olc=False, rapor=None):
    # Ölçüm kipinde GNU time yalnız tepe RSS için. Süre her iki dilde duvar saati.
    rss = Path(cikti.name).parent / "rss" if cikti else dizin / "rss"
    if rapor:
        rss = rapor / "rss"
    if olc:
        komut = ["/usr/bin/time", "-o", rss, "-f", "%M", *komut]
    kalan = 90 - (time.monotonic() - BAS)
    if kalan <= 0:
        raise SystemExit("ORTA145 90 saniye aşıldı")
    bas = time.monotonic_ns()
    p = subprocess.run(komut, cwd=dizin, timeout=min(15, kalan),
                       stdout=cikti or subprocess.PIPE, stderr=subprocess.PIPE)
    ms = (time.monotonic_ns() - bas) / 1e6
    if p.returncode:
        raise SystemExit(f"{komut} rc={p.returncode}\n{p.stderr.decode()}\n{(p.stdout or b'').decode()}")
    return p.stdout, ms, int(rss.read_text()) if olc else 0


def derle(ad, tmp, olc):
    return kaynaktan_derle(ORNEK / ad / "ana.kem", tmp, olc)


def kaynaktan_derle(kaynak, tmp, olc=False):
    ikili = tmp / ("ana.exe" if os.name == "nt" else "ana")
    ir = tmp / "ana.ll"
    bellek()
    _, denetim, d = kos([DERLEYICI, "--check", kaynak], KOK, olc=olc, rapor=tmp)
    bellek()
    with ir.open("wb") as f:
        _, uret, u = kos([DERLEYICI, "--llvm", kaynak], KOK, f, olc)
    bellek()
    _, bagla, b = kos(["clang", "-O1", ir, "build/kdl_runtime.o", "-pthread", "-lm",
                       "-o", ikili], KOK, olc=olc, rapor=tmp)
    return ikili, (denetim, d, uret + bagla, max(u, b))


def dene(ad, tmp, olc):
    modul = importlib.import_module(ad)
    ozel = MODULLER[ad]
    satir = sum(len(f.read_bytes().splitlines()) for f in [*ozel, *ORTAK])
    if len(ozel) < 3 or not 600 <= satir <= 1500:
        raise SystemExit(f"{ad} {satir} satır, {len(ozel)} özel modül")
    ikili, derleme = derle(ad, tmp, olc)
    yerler = [tmp / "kem", tmp / "py"]
    for yer in yerler:
        yer.mkdir()
    komutlar = [[ikili], [sys.executable, "-B", "-X", "utf8", Path(modul.__file__)]]
    vakalar = list(modul.vakalar)
    if not any(b and b.startswith("HATA ") for _, b in vakalar):
        raise SystemExit(f"{ad} olumsuz örnek yok")
    if not any(b and not b.startswith("HATA ") for _, b in vakalar):
        raise SystemExit(f"{ad} olumlu örnek yok")
    for i, (girdi, beklenen) in enumerate(vakalar):
        arg = [girdi]
        if i == 0:
            for yer in yerler:
                (yer / "örnek").write_bytes(girdi.encode())
            arg = ["--dosya", "örnek"]
        sonuc = [kos(k + arg, y)[0] for k, y in zip(komutlar, yerler)]
        if sonuc[0] != sonuc[1] or (beklenen is not None and sonuc[1] != (beklenen + "\n").encode()):
            raise SystemExit(f"FARK {ad} #{i} {girdi!r} KEM={sonuc[0]!r} Py={sonuc[1]!r} altın={beklenen!r}")
        if ad == "defter":
            dosyalar = [{f.name: f.read_bytes() for f in y.iterdir()} for y in yerler]
            if dosyalar[0] != dosyalar[1]:
                raise SystemExit(f"Kayıt farkı {i}")
    if olc:
        sureler = []
        for k, y in zip(komutlar, yerler):
            deney = [kos(k + [modul.yuk], y, olc=True) for _ in range(5)]
            sureler.extend([statistics.median(x[1] for x in deney), max(x[2] for x in deney)])
            if k == komutlar[0]:
                temel = deney[0][0]
            if any(x[0] != temel or x[0].startswith(b"HATA ") for x in deney):
                raise SystemExit(f"Ölçüm farkı {ad}")
        print("ÖLÇÜM", ad, satir, *(round(x, 3) for x in (*derleme, *sureler)))
    print(f"ORTA145 OK {ad} {len(vakalar)} vaka {satir} satır", flush=True)


if __name__ == "__main__":
    sec = argparse.ArgumentParser(description=__doc__)
    sec.add_argument("--olc", action="store_true")
    sec.add_argument("--denetle", action="store_true")
    sec.add_argument("ad", nargs="*")
    args = sec.parse_args()
    # Dil kartı kapısında yalnız yükleme ve tip denetimi. Kökün yüzey
    # haritası da bu gerçek giriş kümesinden modül ithalatlarını izler.
    girisler = sorted(Path("examples/orta").glob("*/ana.kem"))
    if sorted(p.parent.name for p in girisler) != sorted(MODULLER):
        raise SystemExit("ORTA145 sekiz giriş dosyası bekleniyor")
    from okur import VAKALAR, dene as okur_dene
    okur = sorted(Path("examples/okur").glob("*.kem"))
    if [p.stem for p in okur] != sorted(VAKALAR):
        raise SystemExit("Okur programları ile test listesi farklı")
    if args.denetle:
        for kaynak in girisler + okur:
            bellek()
            kos([DERLEYICI, "--check", kaynak], KOK)
        print(f"ORTA145 8 programın tip denetimi geçti, ek {len(okur)} okur programı")
        sys.exit(0)
    if not args.ad and not args.olc:
        from kitap import dersleri_dene
        dersleri_dene(kaynaktan_derle, kos)
        for kaynak in okur:
            okur_dene(kaynak, VAKALAR[kaynak.stem], kaynaktan_derle, kos)
    for ad in args.ad or MODULLER:
        if ad not in MODULLER:
            sec.error(ad)
        with tempfile.TemporaryDirectory(prefix="orta145-", dir=KOK / "build") as dizin:
            dene(ad, Path(dizin), args.olc)
    print(f"ORTA145 {time.monotonic() - BAS:.3f} s")
