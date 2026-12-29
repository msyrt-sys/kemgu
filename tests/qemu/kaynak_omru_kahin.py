"""Kaynak ömrü: bırakılan yuva, ön plan kimliği, bekleme sınırı ve bitmiş çocuğun kaynakları."""

import re
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from bekle import bekle, BeklemeAsimi

ELF = "kaynak_omru.elf"
# "OMUR ad a b" satırları iki mimaride aynıdır.
ORTAK = (
    # Dıştaki bekleme: işleyici çocuğu topladıktan sonra -10. Hedef 100-r ile bildirir.
    ("bekle-sinyal", "0 110"),
    # İşleyicinin 100 ms'lik beklemesi dıştaki 1500 ms'lik sınırı ne kullanır ne bozar.
    ("coklu-sinyal", "0 11"),
    # Sinyal uykuyu kısaltmaz.
    ("uyu-sinyal", "0 1"),
    # Torunu ön plana alıp beklemeden biten çocuk, ön planı dedesine geri verir.
    ("onplan", "5 7"),
    # Bitmiş ama beklenmemiş çocuğun kapısı ve dosya kilidi boştur.
    ("miras", "0 0"),
)
X86 = ORTAK + (
    # Tanıtıcı tablosu dolu kabul -24 döner. Sonraki bekleme kendi 300 ms sınırını kullanır.
    ("kabul", "-24 0"),
)


def satir(veri, ad):
    s = re.findall(rb"^OMUR " + ad.encode() + rb" (-?\d+ -?\d+)$", veri, re.M)
    return s[0].decode() if len(s) == 1 else None


def bildir(mimari, cpu, ad, bulunan, beklenen, hatalar):
    durum = "OK" if bulunan == beklenen else "KIRMIZI"
    print(f"OMUR {mimari} vCPU={cpu} {ad}: {bulunan} (beklenen {beklenen}) {durum}", flush=True)
    if bulunan != beklenen:
        hatalar.append((mimari, cpu, ad, bulunan, beklenen))


def x86(w, cpu, secili, hatalar):
    from dalga12_kahin import boot
    from surec_imaj import imajlar
    from boru_kahin import BoruConsole
    usb, nvme, sata = imajlar(w, {ELF: (w/"kullanici"/ELF).read_bytes()})
    yol = "/diskler/usb0p2/bin/"+ELF

    def kabukta(isler):
        with boot(w, usb[0], nvme, sata, smp=cpu) as (q, p, ser):
            c = BoruConsole(w, q, p, ser)
            for ad, beklenen in isler:
                once = len(c.output())
                if ad == "yuva":
                    # İki boru aşaması ve altı iş sekiz yuvayı doldurur.
                    for i in range(6):
                        n = len(c.output())
                        c.input(f"calistir {yol} yer-tut &")
                        bekle("arka plan işi", lambda: c.output()[n:], lambda s: s.endswith(b"KABUK_HAZIR\n"),
                              sure=30, surec=p)
                    # Altı işi gerçekten canlı görmeden boru sonucunu kabul etme.
                    def yer_tutanlar():
                        ham = c.mem(c.symbols["kdl_dilim_tablo"], 8*272)
                        return {r[21] for r in struct.iter_unpack("<34Q", ham) if r[20] == 5}
                    bekle("altı uyuyan iş", yer_tutanlar, lambda pids: len(pids) == 6, surec=p)
                    once = len(c.output())
                    c.input(f"{yol} doldur | {yol} cik 37")
                else:
                    c.input(f"calistir {yol} {ad}")
                try:
                    veri = bekle(ad, lambda: c.output()[once:], lambda s: s.endswith(b"KABUK_HAZIR\n"),
                                 sure=40, surec=p)
                except BeklemeAsimi as e:
                    print(e.son_durum, flush=True)
                    bildir("x86_64", cpu, ad, "ASILDI", beklenen, hatalar)
                    p.kill()
                    return isler[[x for x, _ in isler].index(ad)+1:]
                if ad == "yuva":
                    m = re.search(rb"boru asamasi cikis (\d+)", veri)
                    bulunan = m[1].decode() if m else None
                else:
                    bulunan = satir(veri, ad)
                if bulunan != beklenen:
                    print(veri, flush=True)
                bildir("x86_64", cpu, ad, bulunan, beklenen, hatalar)
                c.expected += c.output()[len(c.expected):]
            p.kill()
        return ()

    # Asılan senaryo makineyi de götürebilir: kalanlar temiz açılışta sürer.
    kalan = [x for x in X86+(("yuva", "37"),) if not secili or x[0] in secili]
    while kalan:
        kalan = kabukta(kalan)


def arm(kok, imaj, elf, cpu, secili, hatalar):
    from arm_ramfb_kahin import kabuk_ac
    kalan = [x for x in ORTAK if not secili or x[0] in secili]
    sira = 0
    while kalan:
        sira += 1
        with kabuk_ac(kok/f"vm{cpu}-{sira}", imaj, True, dosyalar={"bin": {ELF: elf}},
                      ek=("-no-reboot", "-smp", str(cpu)),
                      ag=("-netdev", "user,id=n0,restrict=on", "-device", "virtio-net-device,netdev=n0")) as (c, _, _):
            while kalan:
                ad, beklenen = kalan.pop(0)
                try:
                    veri = c.komut(f"baslat kaynak_omru {ad}", sure=40)
                except BeklemeAsimi as e:
                    print(e.son_durum, flush=True)
                    bildir("arm64", cpu, ad, "ASILDI", beklenen, hatalar)
                    break
                if satir(veri, ad) != beklenen:
                    print(veri, c.komut("sonuc"), flush=True)
                bildir("arm64", cpu, ad, satir(veri, ad), beklenen, hatalar)


if __name__ == "__main__":
    # kaynak_omru_kahin.py <x86 çalışma dizini | arm64 derleyici> [senaryo…]
    mimari, girdi, *secili = sys.argv[1:] if sys.argv[1] == "arm64" else ["x86_64", *sys.argv[1:]]
    hatalar = []
    if mimari == "arm64":
        from surec_elf import derle
        with TemporaryDirectory(dir="build", prefix="omur-") as td:
            kok = Path(td).resolve()
            derle(girdi, Path("tests/qemu/kaynak_omru.kem"), kok/ELF, arm=True)
            for cpu in (1, 4):
                arm(kok, Path("build/kem_os.img").resolve(), (kok/ELF).read_bytes(), cpu, secili, hatalar)
    else:
        for cpu in (1, 4):
            x86(Path(girdi).resolve(), cpu, secili, hatalar)
    assert not hatalar, hatalar
    print(f"Kaynak ömrü {mimari}, 1 ve 4 vCPU OK")
