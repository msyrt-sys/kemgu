"""Telefon kılavuzundaki iki QEMU komutunu bu makinede aç. Telefonda sınama değildir."""
import os
from pathlib import Path
import re
import shlex
import shutil
import socket
import struct
import subprocess
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ArmKabuk, ISTEM
from arm_ramfb_kahin import Qmp, qmp_baglan
from bekle import BeklemeAsimi
from kurulum77 import arm_disk
from masa100 import ODAK
from oturum104 import Tablet, hucre
from qemu_arm import qemu_ac

BELGE = Path("belgeler/kurulum/telefon.md")
BLOK = re.compile(r"^<!-- telefon (\w+) -->\n```bash\n(.*?)\n```$", re.M | re.S)
ORTAK = ["qemu-system-aarch64", "-accel", "tcg", "-M", "virt,gic-version=2", "-cpu", "cortex-a72",
         "-smp", "1", "-m", "128M"]
DISK = ["-kernel", "kem_os.img.gz", "-no-reboot", "-nic", "none", "-global", "virtio-mmio.force-legacy=false",
        "-drive", "file=kemgu.qcow2,format=qcow2,if=none,id=d0", "-device", "virtio-blk-device,drive=d0"]
VNC = ["-display", "vnc=127.0.0.1:1"]
BEKLENEN = {
    "metin": [*ORTAK, "-nographic", *DISK],
    "vnc": [*ORTAK, *DISK, "-device", "ramfb", "-device", "virtio-tablet-device",
            "-device", "virtio-keyboard-device", *VNC, "-k", "tr", "-serial", "mon:stdio"],
}
PAKET = ["mkdir -p build/telefon", "gzip -9nc build/kem_os.img > build/telefon/kem_os.img.gz",
         'qemu-img convert -c -O qcow2 "$D/gpt.img" build/telefon/kemgu.qcow2']


def tarif(metin):
    if "**Bu tarif telefonda sınanmadı.**" not in metin:
        raise ValueError("Telefonda sınanmadığı yazmıyor")
    bloklar = BLOK.findall(metin)
    if [ad for ad, _ in bloklar] != ["paket", "termux", "kopya", "metin", "vnc"] or metin.count("```") != 10:
        raise ValueError("Telefon blokları eksik, işaretsiz veya yinelenmiş")
    kod = dict(bloklar)
    # Belgeden keyfî komut çalıştırma: yalnız bilinen satırlar yürür.
    if kod["paket"].splitlines() != PAKET:
        raise ValueError("Paket komutları farklı")
    for ad, beklenen in BEKLENEN.items():
        if shlex.split(kod[ad].replace("\\\n", " ")) != beklenen:
            raise ValueError(f"{ad} QEMU tarifi farklı")
    return kod


def paketle(kod, w):
    arm_disk(w)
    komut = kod["paket"].replace("build/telefon", shlex.quote(str(w / "telefon")))
    subprocess.run(["bash", "-euc", komut], check=True, env={**os.environ, "D": str(w)})
    boy = {p.name: p.stat().st_size for p in (w / "telefon").iterdir()}
    if set(boy) != {"kem_os.img.gz", "kemgu.qcow2"} or sum(boy.values()) > 4 * 1024**2:
        raise ValueError(f"Telefon dosyaları beklenenden farklı: {boy}")
    print("Telefon dosyaları", boy, flush=True)


def metin_kos(w):
    # İlk açılış dosyayı yazar ve kapat ile biter. İkincisi okur, Ctrl+A X ile çıkar.
    for tur in range(2):
        seri = w / f"metin{tur}.log"
        with seri.open("wb") as f, qemu_ac(BEKLENEN["metin"], cwd=w / "telefon",
                                          stdin=subprocess.PIPE, stdout=f) as p:
            c = ArmKabuk(seri, p)
            c.bekle(ISTEM, sure=60)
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


def vnc_kos(w):
    seri = w / "vnc.log"
    imaj = Path("build/kem_os.img").resolve()
    cmd = list(BEKLENEN["vnc"])
    # Sabit TCP kapısı başka bir koşumla çakışmasın.
    cmd[cmd.index(VNC[1])] = "vnc=unix:../v"
    cmd += ["-qmp", "unix:../q,server=on,wait=off"]
    with seri.open("wb") as f, qemu_ac(cmd, cwd=w / "telefon", stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM, sure=60)
        c.yaz(b"baslat masaustu oturum\n")
        with qmp_baglan(w / "q", p) as sock, sock.makefile("wb", buffering=0) as fw, sock.makefile("rb") as fr:
            masa = Tablet(w, c, Qmp(fw, fr), imaj)
            hucre(masa, 72, 68, "Terminal 1", arka=ODAK, sure=60)
            hucre(masa, 72, 92, "> ")
            masa.hazir()
            v = Rfb(str(w / "v"))
            if v.boy != (1280, 800):
                raise ValueError(f"VNC ekranı {v.boy}")
            # X11 tuş adları: ı ile i, -k tr olmadan aynı harfe dönüşür.
            yazi = "ıiğş"
            x11 = {"ı": 0x2b9, "ğ": 0x2bb, "ş": 0x1ba}
            # Masaüstü yeni açılmışken ilk tuş ara sıra konukta kayboluyor (yüklü makinede yaklaşık 25 açılışta bir).
            # Kök neden bilinmiyor. Yalnız ilk harfi bir kez yinele ve bunu gizleme.
            v.tus(ord("e"))
            try:
                hucre(masa, 72, 92, "> e", sure=3)
            except BeklemeAsimi:
                print("UYARI: masaüstünün ilk tuşu kayboldu, bir kez yinelendi", flush=True)
                v.tus(ord("e"))
                hucre(masa, 72, 92, "> e")
            for harf in "cho " + yazi:
                v.tus(x11.get(harf, ord(harf)))
                masa.hazir()
            v.tus(0xff0d)
            hucre(masa, 72, 92, "> echo " + yazi)
            hucre(masa, 72, 108, yazi)
            masa.hazir()
            v.tus(0xff1b)
            c.bekle(ISTEM, sure=20)
            v.s.close()
        c.yaz(b"kapat\n")
        if p.wait(timeout=20):
            raise ValueError(f"VNC çıkış kodu {p.returncode}")
    print("Telefon VNC: 1280×800, Türkçe tuşlar ve kabuğa dönüş", flush=True)


if __name__ == "__main__":
    kod = tarif(BELGE.read_text(encoding="utf-8"))
    eksik = [a for a in ("qemu-system-aarch64", "qemu-img") if not shutil.which(a)]
    if eksik:
        print(f"ATLANDI ({', '.join(eksik)} yok): telefon kılavuzunun QEMU komutları koşulmadı")
    else:
        with TemporaryDirectory(prefix="tel-", dir="build") as td:
            w = Path(td).resolve()
            paketle(kod, w)
            metin_kos(w)
            vnc_kos(w)
