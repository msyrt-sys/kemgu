"""H3. Eski gövdeler, ürün ve bağımsız bayt beklentisi aynı dosyalarda."""

from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from dilsinama110_ortak import derle, karsilastir, oku
from dilsinama110_program import c_derle

KOK = Path("test/stdlib/dalga119")
BOYLAR = (0, 1, 4095, 4096, 4097, 65536, 3 * 1024**2)


def once(kod):
    for ad in ("satir_oku", "bayt_yaz_hepsi", "ikili_oku"):
        desen = re.compile(r"^(?:genel )?işlev " + ad + r"\(.*?^}", re.M | re.S)
        eski, = desen.findall(oku(KOK / "once.kem.in"))
        yeni, = desen.findall(kod)
        kod = kod.replace(yeni, eski)
    return kod


def satirlar(veri):
    # Yalnız `\n` öncesindeki `\r` satır sonudur.
    parcalar = [s.removesuffix(b"\r") for s in veri.split(b"\n")[:-1]]
    artik = veri[veri.rfind(b"\n") + 1:]
    if artik:
        parcalar.append(artik)
    cikti = bytearray()
    for s in parcalar:
        if b"\0" in s:
            return cikti + b"satirda NUL bayti var\n"
        cikti.extend(s + b"\n")
    return cikti + b"0\n"


def dene(d, surumler):
    g, h = d/"g", d/"hedef"
    say = 0

    def kontrol(kip, yol, bekle, veri=None, dolu=False):
        nonlocal say
        for x in surumler:
            h.unlink(missing_ok=True)
            p = subprocess.run([x, kip, yol, "/dev/full" if dolu else h],
                               capture_output=True, timeout=60, check=True)
            etiket = f"{x.name}/{kip}/{say}"
            karsilastir(etiket, p.stdout.replace(os.linesep.encode(), b"\n"), bekle)
            if veri is not None:
                karsilastir(etiket, h.read_bytes(), veri)
            elif h.exists():
                raise ValueError(etiket + " beklenmeyen hedef")
        say += 1

    for n in BOYLAR:
        boy = f"{n}\n".encode()
        for veri in ((bytes(range(256)) * (n//256+1))[:n], b"x"*n):
            g.write_bytes(veri)
            kontrol("ikili", g, boy*2, veri)
            kontrol("kopya", g, boy, veri)
            kontrol("satir", g, satirlar(veri))
    for veri in (b"\r\n\nson\r", b"x\r\r\n", b"abc\n\0def", b"a"*65535+b"\r\nson",
                 b"a"*65536+b"\nb", b"a"*65536+b"\0son", "çığ\r\nş".encode()):
        g.write_bytes(veri)
        kontrol("satir", g, satirlar(veri))
    kontrol("ikili", d/"yok", b"dosya yok\n")
    kontrol("kopya", d/"yok", b"kaynak yok\n")
    kontrol("satir", d/"yok", b"dosya acilamadi\n")
    if sys.platform.startswith("linux"):
        for kip in ("ikili", "kopya", "satir"):
            kontrol(kip, d, b"okuma hatasi\n")
        if os.geteuid() != 0:
            g.chmod(0)
            try:
                kontrol("ikili", g, b"dosya okunamadi\n")
                kontrol("kopya", g, b"kaynak okunamadi\n")
                kontrol("satir", g, b"dosya acilamadi\n")
            finally:
                g.chmod(0o600)
        else:
            print("ATLANDI: root izin 000 dosyasını okuyabilir")
        for n in (1, 65536):
            g.write_bytes(b"x"*n)
            kontrol("ikili", g, f"{n}\nyazma hatasi\n".encode(), dolu=True)
            kontrol("kopya", g, b"yazma hatasi\n", dolu=True)
    else:
        print("ATLANDI: Linux dizin, izin 000 ve /dev/full uçları")
    print(say, "dosya örneği × iki sürüm OK")


def olc(d, surumler):
    c_derle(d, "sure")
    g, h, iz, sure = (d/ad for ad in ("g", "h", "iz", "sure"))
    for kip in ("ikili", "kopya", "satir"):
        g.write_bytes((b"x" if kip == "satir" else bytes(range(256))) *
                      (BOYLAR[-1] // (1 if kip == "satir" else 256)))
        zaman = {x: [] for x in surumler}
        for tur in range(4):
            for x in surumler[::1 if tur % 2 == 0 else -1]:
                subprocess.run([d/"sure_c", sure, x, kip, g, h], stdout=subprocess.DEVNULL, check=True)
                zaman[x].append(int(oku(sure).split()[0]))
        for x in surumler:
            subprocess.run(["strace", "-qq", "-o", iz, "-e", "read,write", x, kip, g, h],
                           stdout=subprocess.DEVNULL, check=True)
            adet = Counter(s.partition("(")[0] for s in oku(iz).splitlines())
            print(kip, x.name, min(zaman[x]), "µs CPU", dict(adet))


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="dosya119-") as td:
        d = Path(td)
        kod = oku("stdlib/dosya.kem")
        test = oku(KOK / "dene.kem.in")
        surumler = [derle(d, s + "\n" + test, ad) for ad, s in (("eski", once(kod)), ("yeni", kod))]
        dene(d, surumler)
        if "--olc" in sys.argv:
            olc(d, surumler)
