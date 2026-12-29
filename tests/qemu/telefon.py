"""Telefon paketini üret, belgedeki komutlarla aç ve bu makinede baslat.sh ile koş. Telefonda sınama değildir."""
import gorunum139 as gor
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import socket
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ArmKabuk, ISTEM
from arm_ramfb_kahin import Qmp, qmp_baglan
from piksel139 import istem
from masa100 import ODAK
from oturum104 import Tablet, hucre
from telefon_paketi import paketle

BELGE = Path("belgeler/kurulum/telefon.md")
BLOK = re.compile(r"^<!-- telefon (\w+) -->\n```bash\n(.*?)\n```$", re.M | re.S)
VNC = "vnc=127.0.0.1:1"
# Belgeden keyfî komut çalıştırma: yalnız bilinen satırlar yürür.
BEKLENEN = {
    "paket": "make telefon_paketi",
    "termux": "pkg install qemu-system-aarch64-headless",
    "kopya": "termux-setup-storage\ntar xzf ~/storage/downloads/kemgu-telefon.tar.gz -C ~\ncd ~/kemgu-telefon",
    "metin": "sh baslat.sh",
    "masaustu": "sh baslat.sh masaustu",
}
# QEMU'nun yerine geçer. Sabit VNC kapısı başka bir koşumla çakışmasın diye sokete döner, QMP eklenir.
# Özgün ortam geri verilir: make'in ortak QEMU başlatıcısı da asıl QEMU'yu PATH'te arar, bu dosyayı bulmamalı.
SARMAL = """#!{python}
import os, sys
a = sys.argv[1:]
if {vnc!r} in a:
    a[a.index({vnc!r})] = "vnc=unix:{w}/v"
    a += ["-qmp", "unix:{w}/q,server=on,wait=off"]
os.execve({qemu!r}, [{qemu!r}, *a], {ortam!r})
"""


def tarif(metin):
    if "**Bu tarif telefonda sınanmadı.**" not in metin:
        raise ValueError("Telefonda sınanmadığı yazmıyor")
    if dict(BLOK.findall(metin)) != BEKLENEN or metin.count("```") != 2*len(BEKLENEN):
        raise ValueError("Telefon blokları farklı, işaretsiz veya yinelenmiş")


def kopyala(ortam):
    subprocess.run(["sh", "-euc", BEKLENEN["kopya"]], check=True, env=ortam, stdin=subprocess.DEVNULL)


def ac(w):
    """Paketi iki kez üret, birini belgedeki komutlarla telefondaki gibi boş bir ev dizinine aç."""
    ev, bin_ = w / "ev", w / "bin"
    indirilen = ev / "storage/downloads"
    indirilen.mkdir(parents=True)
    bin_.mkdir()
    ilk = paketle(indirilen / "kemgu-telefon.tar.gz")
    if paketle(w / "ikinci.tar.gz") != ilk:
        raise ValueError("İki paketin baytları farklı")
    if len(ilk) > 4 * 1024**2:
        raise ValueError(f"Paket büyüdü: {len(ilk)}")
    for ad, govde in (("termux-setup-storage", "#!/bin/sh\n"),
                      ("qemu-system-aarch64", SARMAL.format(python=sys.executable, vnc=VNC, w=w, ortam=dict(os.environ),
                                                            qemu=shutil.which("qemu-system-aarch64")))):
        (bin_ / ad).write_text(govde, encoding="utf-8")
        (bin_ / ad).chmod(0o755)
    ortam = {"HOME": str(ev), "PATH": f"{bin_}:/usr/bin:/bin"}
    kopyala(ortam)
    dizin = ev / "kemgu-telefon"
    if {p.name for p in dizin.iterdir()} != {"OKU.md", "SURUM", "SHA256SUMS", "baslat.sh", "ilk-disk.qcow2", "kem_os.img.gz"}:
        raise ValueError("Paket içeriği farklı")
    return dizin, ortam


@contextmanager
def baslat(dizin, ortam, seri, kip):
    """Belgedeki komut QEMU'ya dönüşür (exec), çıkış kodu QEMU'nundur."""
    with seri.open("wb") as f, subprocess.Popen(BEKLENEN[kip].split(), cwd=dizin, env=ortam,
                                               stdin=subprocess.PIPE, stdout=f) as p:
        try:
            yield ArmKabuk(seri, p), p
        finally:
            if p.poll() is None:
                p.kill()


def reddet(dizin, ortam, ileti):
    r = subprocess.run(["/bin/sh", "baslat.sh"], cwd=dizin, env=ortam, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    if r.returncode != 1 or ileti not in r.stderr.decode():
        raise ValueError(f"baslat.sh {ileti!r} demedi: {r}")


def metin_kos(w, dizin, ortam):
    # İlk açılış dosyayı yazar ve kapat ile biter. Paket üstüne yeniden açılır.
    # İkinci açılış dosyayı okur, Ctrl+A X ile çıkar.
    for tur in range(2):
        kopyala(ortam)
        seri = w / f"metin{tur}.log"
        with baslat(dizin, ortam, seri, "metin") as (c, p):
            acilis = c.bekle(ISTEM, sure=60)
            if not acilis.startswith(b"KEMGU-OS " + (dizin / "SURUM").read_bytes()):
                raise ValueError(f"Sürüm satırı yok: {acilis[:120]}")
            c.komut("echo merhaba", b"merhaba\n")
            if not tur:
                c.komut("yaz /ev/tel.txt kalici", b"")
                c.yaz(b"kapat\n")
            else:
                c.komut("cat /ev/tel.txt", b"kalici\n")
                c.yaz(b"\x01x")
            if p.wait(timeout=20):
                raise ValueError(f"{tur + 1}. çıkış kodu {p.returncode}")
        if not tur and not seri.read_bytes().endswith(b"ARM PSCI SYSTEM_OFF\n"):
            raise ValueError("Konuk kendisi kapanmadı")
    print("Telefon metin: kabuk, kalıcı dosya, kapat ve Ctrl+A X", flush=True)


class Rfb:
    """Parolasız VNC el sıkışması ile tuş iletisi."""
    def __init__(self, yol):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(20)
        self.s.connect(yol)
        if not self.al(12).startswith(b"RFB 003."):
            raise ValueError("VNC sunucusu değil")
        self.s.sendall(b"RFB 003.008\n")
        if 1 not in self.al(self.al(1)[0]):
            raise ValueError("VNC parolasız bağlantı sunmuyor")
        self.s.sendall(b"\1")
        if self.al(4) != bytes(4):
            raise ValueError("VNC bağlantısı reddedildi")
        self.s.sendall(b"\1")
        bas = self.al(24)
        self.boy = struct.unpack(">HH", bas[:4])
        self.al(struct.unpack(">I", bas[20:])[0])

    def al(self, n):
        b = b""
        while len(b) < n:
            d = self.s.recv(n - len(b))
            if not d:
                raise EOFError("VNC kapandı")
            b += d
        return b

    def tus(self, *kodlar):
        for kod in kodlar:
            for bas in (1, 0):
                self.s.sendall(struct.pack(">BBxxI", 4, bas, kod))


def vnc_kos(w, dizin, ortam):
    seri = w / "vnc.log"
    imaj = Path("build/kem_os.img").resolve()
    with baslat(dizin, ortam, seri, "masaustu") as (c, p):
        c.bekle(ISTEM, sure=60)
        c.yaz(b"baslat masaustu oturum\n")
        with qmp_baglan(w / "q", p) as sock, sock.makefile("wb", buffering=0) as fw, sock.makefile("rb") as fr:
            masa = Tablet(w, c, Qmp(fw, fr), imaj)
            hucre(masa, *gor.baslik(), "Terminal 1", arka=ODAK, sure=60)
            hucre(masa, 104, 128, "> ")
            masa.hazir()
            v = Rfb(str(w / "v"))
            if v.boy != (1280, 800):
                raise ValueError(f"VNC ekranı {v.boy}")
            # X11 tuş adları: ı ile i, -k tr olmadan aynı harfe dönüşür.
            yazi = "ıiğş"
            x11 = {"ı": 0x2b9, "ğ": 0x2bb, "ş": 0x1ba}
            for harf in "echo " + yazi:
                v.tus(x11.get(harf, ord(harf)))
                masa.hazir()
            v.tus(0xff0d)
            istem(masa, "echo " + yazi)
            hucre(masa, 104, 144, yazi)
            masa.hazir()
            v.tus(0xff1b)
            c.bekle(ISTEM, sure=20)
            v.s.close()
        c.yaz(b"kapat\n")
        if p.wait(timeout=20):
            raise ValueError(f"VNC çıkış kodu {p.returncode}")
    print("Telefon VNC: 1280×800, Türkçe tuşlar ve kabuğa dönüş", flush=True)


if __name__ == "__main__":
    tarif(BELGE.read_text(encoding="utf-8"))
    eksik = [a for a in ("qemu-system-aarch64", "qemu-img") if not shutil.which(a)]
    if eksik:
        print(f"ATLANDI ({', '.join(eksik)} yok): telefon paketi açılıp koşulmadı")
    else:
        with TemporaryDirectory(prefix="tel-", dir="build") as td:
            w = Path(td).resolve()
            dizin, ortam = ac(w)
            metin_kos(w, dizin, ortam)
            vnc_kos(w, dizin, ortam)
            (w / "bos").mkdir()
            (w / "bos/dirname").symlink_to(shutil.which("dirname"))
            reddet(dizin, dict(ortam, PATH=str(w / "bos")), "pkg install qemu-system-aarch64-headless")
            # Kullanıcının diski özet listesinde değildir. Paketin kendi dosyası bozulunca açılmaz.
            (dizin / "ilk-disk.qcow2").write_bytes(b"bozuk")
            reddet(dizin, ortam, "bozuk")
