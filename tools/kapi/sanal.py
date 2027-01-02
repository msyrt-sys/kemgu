"""Kılavuzdan QEMU komutlarını al. Paket ve fiziksel kurulum adımlarını asla çalıştırma."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
KILAVUZ = KOK / "belgeler/kurulum/qemu.md"
BLOK = re.compile(r"^<!-- (sanal|konuk) (\w+) -->\n```(bash|text)\n(.*?)\n```$", re.M | re.S)


def tarif(yol=KILAVUZ):
    metin = yol.read_text(encoding="utf-8")
    bulunan = BLOK.findall(metin)
    beklenen = [("sanal", ad, "bash") for ad in ("paket", "imaj", "dizin")]
    for ad in ("arm", "x86"):
        beklenen.extend([("sanal", ad, "bash"), ("konuk", ad, "text")])
    if [x[:3] for x in bulunan] != beklenen or metin.count("```") != 2*len(beklenen):
        raise ValueError("Sanal makine blokları eksik, tekrarlı veya işaretsiz")
    kod = {(tur, ad): s for tur, ad, _, s in bulunan}
    if kod["sanal", "imaj"] != "make kurulum_imajlari" or kod["sanal", "dizin"] != "read -r D":
        raise ValueError("İmaj veya dizin komutu geçersiz")
    paketler = kod["sanal", "paket"].split()
    if (paketler[:3] != ["sudo", "apt-get", "install"] or
            sorted(paketler[3:]) != sorted("qemu-system-arm qemu-system-x86 qemu-system-gui "
                                           "libclang-rt-dev python3-cryptography python3-pil "
                                           "device-tree-compiler dosfstools mtools gdisk util-linux time".split())):
        raise ValueError("Sanal makine paketleri eksik")
    return kod


def atlananlar(ad, kod):
    fiziksel = KILAVUZ.with_name("donanim.md").read_text(encoding="utf-8")
    bloklar = re.findall(r"^<!-- fiziksel (\w+) -->\n```bash\n(.+?)\n```$", fiziksel, re.M | re.S)
    if not bloklar or fiziksel.count("```") != 2*len(bloklar):
        raise ValueError("Fiziksel komut işaretsiz veya eksik")
    paketler = [kod[ad, "paket"], tarif()["sanal", "paket"]]
    # Bu komutlar gerçek aygıt ister. Kapının kapsamında değiller, ortam eksikliği de değil (H8.3).
    print("KAPSAM DIŞI yönetici", len(paketler), [k.split()[0] for k in paketler],
          "gerçek aygıt", len(bloklar), [k for k, _ in bloklar], flush=True)


def klon_ortami():
    # Her Makefile kendi QEMU sarmalını ekler. Dış sarmalı aktarırsak iki
    # sarmal gerçek ikili yerine dönüşümlü olarak birbirini başlatır.
    ortam = {k: v for k, v in os.environ.items()
             if k not in {"MAKEFLAGS", "MFLAGS", "MAKELEVEL", "MAKE", "PYTHONPATH", "KEMGU_QEMU_KAYDI"}}
    ortam["PATH"] = os.pathsep.join(
        yol for yol in os.get_exec_path()
        if Path(yol).resolve().parts[-4:-1] != ("tests", "qemu", "sarmal"))
    return ortam


def imaj_dizini(depo, cikti):
    # fsck da aynı önekle geçici FAT dosyasının yolunu yazıyor.
    desen = re.escape(str(depo / "build/kurulum-")) + r"[a-z0-9_]+"
    yollar = [s for s in cikti.splitlines() if re.fullmatch(desen, s)]
    if len(yollar) != 1:
        raise ValueError(f"Tek bir kurulum dizini bekleniyordu: {yollar}")
    return yollar[0]


def imaj(depo, temel):
    kod = tarif(depo / "belgeler/kurulum/qemu.md")
    ortam = dict(temel, PATH=klon_ortami()["PATH"])
    sonuc = subprocess.run(shlex.split(kod["sanal", "imaj"]), cwd=depo, env=ortam,
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
    if sonuc.returncode:
        sys.stderr.write(sonuc.stdout)
        sonuc.check_returncode()
    dizin = imaj_dizini(depo, sonuc.stdout)
    oku = kod["sanal", "dizin"] + ' && printf "%s" "$D"'
    d = subprocess.check_output(["bash", "-c", oku], input=dizin+"\n", text=True, cwd=depo, env=ortam)
    if Path(d).resolve().parent != depo / "build":
        raise ValueError("İmaj dizini build dışında")
    print("Temiz kopyada imajlar ve sanal PXE hazır", flush=True)
    subprocess.run([sys.executable, "-B", depo / "tools/kapi/konak.py", "x86_64",
                    "tests/qemu", "tests/drivers/uart", "tests/drivers/disk", "tests/drivers/ag",
                    "tools/codex", "tools/kapi", "tools/belge",
                    "--", "tools/kapi/sanal.py", d], cwd=depo, env=ortam, check=True)


def komut(kod, ad, w):
    # Yalnız bilinen sanal aygıtlara izin ver. Kabuk genişletmesi yapma.
    satir = kod["sanal", ad].replace("\\\n", " ")
    argv = [a.replace("$D", str(w)) for a in shlex.split(satir)]
    if ad == "arm":
        beklenen = ["qemu-system-aarch64", "-accel", "tcg", "-M", "virt,gic-version=2",
                    "-cpu", "cortex-a72", "-kernel", "build/kem_os.img", "-no-reboot",
                    "-m", "512M", "-nic", "none", "-global", "virtio-mmio.force-legacy=false",
                    "-drive", f"file={w}/gpt.img,format=raw,if=none,id=d0,snapshot=on",
                    "-device", "virtio-blk-device,drive=d0", "-device", "ramfb",
                    "-device", "virtio-tablet-device", "-device", "virtio-keyboard-device"]
    else:
        beklenen = ["qemu-system-x86_64", "-M", "q35", "-accel", "tcg", "-m", "512M", "-vga", "std",
                    "-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
                    "-drive", f"if=pflash,format=raw,file={w}/vars.fd,snapshot=on",
                    "-no-reboot", "-nic", "none", "-device", "qemu-xhci,id=x",
                    "-drive", f"file={w}/kem_os_usb.img,format=raw,if=none,id=u,snapshot=on",
                    "-device", "usb-storage,bus=x.0,drive=u,bootindex=1"]
    if argv != beklenen + ["-monitor", "none", "-serial", "stdio"]:
        raise ValueError(f"{ad} sanal aygıtlar veya imaj yolu farklı")
    return argv


def arm(kod, w):
    from arm_kabuk_parite import ArmKabuk, ISTEM
    from arm_ramfb_kahin import Qmp, qmp_baglan
    from gorunum139 import baslik
    from oturum104 import Tablet, ODAK, hucre
    from ilk_arm97 import kos as ilk_oturum
    from qemu_arm import qemu_ac
    ac, tus, kapat = kod["konuk", "arm"].splitlines()
    seri = w / "masa-arm.log"
    soket = w / "qmp105"
    ek = ["-display", "none", "-qmp", f"unix:{soket},server=on,wait=off"]
    with seri.open("wb") as f, qemu_ac(komut(kod, "arm", w) + ek,
                                      stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        if c.bekle(ISTEM, sure=60).count(ISTEM) != 1:
            raise ValueError("ARM64 açılışı yinelendi")
        ilk_oturum(c)
        c.yaz(ac.encode()+b"\n")
        if tus != "Esc":
            raise ValueError("ARM64 masaüstünden çıkış tuşu farklı")
        with qmp_baglan(soket, p) as sock, sock.makefile("wb", buffering=0) as fw, sock.makefile("rb") as fr:
            masa = Tablet(w, c, Qmp(fw, fr), Path("build/kem_os.img"))
            hucre(masa, *baslik(), "Terminal 1", arka=ODAK, sure=60)
            masa.hazir()
            masa.vurus("esc")
            if c.bekle(ISTEM) != ac.encode()+b"\n"+ISTEM or masa.bos() != 3584:
                raise ValueError("ARM64 kabuğa dönmedi")
        c.yaz(kapat.encode()+b"\n")
        if p.wait(timeout=15) or not seri.read_bytes().endswith(b"ARM PSCI SYSTEM_OFF\n"):
            raise ValueError("ARM64 kapanmadı")
    print("ARM64 ELF 1280×800, kabuk ve PSCI kapanışı", flush=True)


def x86(kod, w):
    from kullanici import konuk
    from dalga36_pty_qemu import qemu_pty, SeriKosucu, bekle
    ilk, ac, cik, kapat = kod["konuk", "x86"].splitlines()
    # QMP kapanış nedenini ölçmek için stdio yerine ayrı seri uç kullan.
    cmd = komut(kod, "x86", w)[1:-4] + ["-display", "none", "-no-shutdown"]
    with qemu_pty(w, cmd) as (p, q, hedef), (w / "masa-x86.jsonl").open("w", encoding="utf-8") as log:
        with SeriKosucu(hedef, log) as c:
            q.call("cont")
            if c.bekle(sure=90).count(b"KEMGU EFI GIRIS") != 1:
                raise ValueError("x86 açılışı yinelendi")
            for i, satir in enumerate((ilk, cik)):
                if i and b"HATA" in c.komut(ac):
                    raise ValueError("Masaüstü yeniden açılmadı")
                c.bekle(b"MASAUSTU HAZIR 1024x768\n", sure=60)
                c.gonder(satir.encode()+b"\r")
                c.bekle(b"cikis=0]\n")
                c.bekle()
            konuk(c)
            c.gonder(kapat.encode()+b"\r")
            c.bekle("Sistem kapatılıyor.\n".encode(), sure=15)
            bekle("S5", lambda: q.call("query-status")["status"],
                  lambda s: s == "shutdown", sure=15, surec=p)
            if not any(o["event"] == "SHUTDOWN" and o["data"]["reason"] == "guest-shutdown"
                       for o in q.olaylar):
                raise ValueError("Konuk kapanışı eksik")
    print("x86_64 1024×768, iki masaüstü ve S5 kapanışı", flush=True)


if __name__ == "__main__":
    w = Path(sys.argv[1]).resolve()
    if w.parent != Path("build").resolve() or not w.name.startswith("kurulum-"):
        raise SystemExit("Yalnız build/kurulum-* dizini seçilebilir")
    kod = tarif()
    from parca208 import birlikte
    birlikte('kurulum', {'arm': lambda: arm(kod, w), 'x86': lambda: x86(kod, w)})
