"""Sürücünün gerçek satırlarında kesinti. Depodaki araca yazılmaz."""
import argparse
import os
from pathlib import Path
import runpy
import select
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory

from ortak import ARAC, BUILD, artimli, esle, komut, kos

# İzleyici satır çalışmadan hemen önce çağrılır. Satır kayması sessiz atlama olamaz.
NOKTA = {
    "bağımlılık": "moduller = bagimliliklar(",
    "arayüz": "yaz_degisirse(os.path.join(ay,",
    "girdi": "girdi = karma(",
    "karar": "if guncel:",
    "IR": "yaz(g_ll, out)",
    "nesne": 'rc, _, err = kos([a.clang, "-O0"',
    "yerine": "os.replace(g_o, o)",
    "karma": "yaz(karma_yol,",
    "kayıt": 'print(f"DERLENDI',
    "bağlama": 'rc, _, err = kos([a.clang, "-w"]',
    "son": 'print(f"BAGLANDI',
}


def izle(nokta, bekle):
    satir, = [i for i, s in enumerate(ARAC.read_text(encoding="utf-8").splitlines(), 1)
              if s.strip().startswith(NOKTA[nokta])]

    def dur(kare, olay, _):
        if olay == "line" and kare.f_lineno == satir and kare.f_code.co_filename == str(ARAC):
            sys.settrace(None)
            print(nokta, flush=True)
            if not bekle:
                os.kill(os.getpid(), signal.SIGKILL)
            if sys.stdin.readline() != "devam\n":
                raise ValueError("Buluşma sağlanamadı")
        return dur

    sys.argv = [str(ARAC), *sys.argv[3:]]
    sys.settrace(dur)
    runpy.run_path(str(ARAC), run_name="__main__")


def kaynak(d, n):
    (d / "m.kem").write_text(f"genel işlev f() -> tam32 {{ ver {n}; }}\n", encoding="utf-8")
    (d / "ana.kem").write_text(
        "kullan m;\nişlev main() -> tam32 { yazdir_tam(m::f()); ver m::f(); }\n",
        encoding="utf-8")
    return n, f"{n}\n".encode()


def izli(d, nokta, kip="kes", cikti="prog"):
    return [sys.executable, "-B", Path(__file__).resolve(), nokta, kip,
            *komut(d, cikti=cikti)[3:]]


def kes(d, nokta, geri=False):
    artimli(d, kaynak(d, 41))
    bek = kaynak(d, 42)
    r = kos(d, *izli(d, nokta), denetle=False)
    if r.returncode != -signal.SIGKILL or nokta.encode() not in r.stdout.splitlines():
        raise ValueError(f"{nokta} kesilemedi: {r.returncode}, {r.stderr!r}")
    if geri:
        bek = kaynak(d, 41)
    artimli(d, bek, ob="yeni", cikti="temiz")
    try:
        artimli(d, bek)
    except ValueError as hata:
        raise ValueError(f"{nokta}, geri={geri}: {hata}") from hata


def eszamanli(d):
    bek = kaynak(d, 42)
    artimli(d, bek, ob="yeni", cikti="temiz")
    surecler = []
    try:
        for ad in ("sol", "sag"):
            p = subprocess.Popen(izli(d, "karar", "bekle", ad), cwd=d,
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE)
            surecler.append((ad, p))
        for ad, p in surecler:
            if not select.select([p.stdout], [], [], 30)[0] or p.stdout.readline() != b"karar\n":
                raise ValueError(f"{ad}: karar noktasına gelemedi")
        for _, p in surecler:
            p.stdin.write(b"devam\n")
            p.stdin.flush()
        for ad, p in surecler:
            out, err = p.communicate(timeout=45)
            if p.returncode or b"BAGLANDI " not in out:
                raise ValueError(f"{ad}: {p.returncode} {err!r}")
            esle(d, d / ad, bek)
    finally:
        for _, p in surecler:
            if p.poll() is None:
                p.kill()
                p.wait()
    artimli(d, bek)


def denetle(noktalar):
    hatalar = []
    for ad in noktalar:
        with TemporaryDirectory(dir=BUILD, prefix="kes96.") as td:
            d = Path(td)
            try:
                if ad == "eşzamanlı":
                    eszamanli(d)
                elif ad.startswith("geri-"):
                    kes(d, ad.removeprefix("geri-"), True)
                else:
                    kes(d, ad)
            except (ValueError, subprocess.TimeoutExpired) as e:
                hatalar.append(f"{ad}: {e}")
            else:
                print(f"{ad} geçti", flush=True)
    if hatalar:
        raise SystemExit("\n".join(hatalar))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] in ("bekle", "kes"):
        izle(sys.argv[1], sys.argv[2] == "bekle")
    else:
        tumu = [*NOKTA, *("geri-" + ad for ad in NOKTA), "eşzamanlı"]
        ap = argparse.ArgumentParser(description=__doc__)
        ap.add_argument("--nokta", nargs="+", choices=tumu, default=tumu)
        denetle(ap.parse_args().nokta)
