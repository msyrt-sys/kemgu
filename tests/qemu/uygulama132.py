"""Aynı dosya programını konakta, ARM64 ve x86_64 KEMGU-OS'ta karşılaştır."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

import surec_elf as elf

sys.path.insert(0, "tools/kapi")
from hedef131 import KEM, bellek, calistir

KOK = Path("test/kesirli132")
GIRDI = '{"ad":"çay","fiyat":1.275e1,"etiket":[true,null,3],"oran":0.1}'.encode()


def derle(w, ad, mim):
    bellek()
    konak = mim == "konak"
    arm = mim == "arm64"
    ortak = [KOK / (ad+".kem"), KOK/"dosya.kem"]
    if konak:
        yollar = ortak + [KOK/"konak.kem"]
    else:
        temel = [Path(p.replace("kullanici/x86_64/", "kullanici/arm64/") if arm else p)
                 for p in elf.ORTAK]
        yollar = temel + [elf.KEMGU_TUTAMAC_RT, Path("runtime/kullanici/ortak/kem_dosya_parca.kem"),
                          KOK/"abi.kem", *ortak, KOK/"konuk.kem"]
    kaynak = w / f"{ad}-{mim}.kem"
    kaynak.write_bytes(b"\n".join(p.read_bytes() for p in yollar))
    bayrak = [] if konak else ["--mimari", mim]
    calistir(KEM, "--check", *bayrak, kaynak)
    ham = kaynak.with_suffix(".ham.ll")
    ham.write_text(calistir(KEM, "--llvm", *bayrak, kaynak), encoding="utf-8", newline="")
    hedef = kaynak.with_suffix(".elf")
    if konak:
        calistir("clang", "-O2", ham, "build/kdl_runtime.o", "-pthread", "-lm", "-o", hedef)
    else:
        ll = kaynak.with_suffix(".ll")
        ll.write_text(calistir("awk", "-f", "test/strip_defined_declares.awk", ham),
                      encoding="utf-8", newline="")
        nesne = kaynak.with_suffix(".o")
        # Bu ELF'lerde dört işlem donanım FP komutları gerektirir. Çekirdeğin
        # genel yazmaç kısıtını kullanıcı programına taşımıyoruz.
        calistir("clang", "-target", "aarch64-unknown-none" if arm else "x86_64-unknown-none",
                 "-ffreestanding", "-nostdlib", "-O2", "-Wno-override-module", "-ffunction-sections",
                 "-fdata-sections", "-c", ll, "-o", nesne)
        calistir("ld.lld", "-m", "aarch64linux" if arm else "elf_x86_64", "--gc-sections",
                 "-T", "linker/user-x86_64.ld", "-z", "max-page-size=4096", "-o", hedef, nesne)
        elf.denetle(hedef, arm)
    return hedef


def karsilastir(w, ad, girdi, beklenen):
    giris, sonuc = w/"girdi.txt", w/"sonuc.txt"
    giris.write_bytes(girdi)
    sonuc.unlink(missing_ok=True)
    exe = derle(w, ad, "konak")
    subprocess.run([exe, giris, sonuc], check=True)
    assert sonuc.read_bytes() == beklenen, (sonuc.read_bytes(), beklenen)
    print(ad, "Konak ve Python aynı", len(beklenen), flush=True)
    hatalar = ([b'{"fiyat":1e999}', b'{"fiyat":true}', b'{}'] if ad == "json"
               else [b"(3+4", b"3/0", b"2+4x", b"1..5", b"1+"])
    for veri in hatalar:
        giris.write_bytes(veri)
        sonuc.unlink(missing_ok=True)
        r = subprocess.run([exe, giris, sonuc])
        if r.returncode != 4 or sonuc.exists():
            raise ValueError((veri, r.returncode))
    return {m: derle(w, ad, m).read_bytes() for m in ("x86_64-none", "arm64")}


def ornek():
    nesne = json.loads(GIRDI)
    nesne["fiyat"] += 0.125
    return json.dumps(nesne, ensure_ascii=False, separators=(",", ":")).encode()


def denetle(bolum, dosyalar):
    from acilis_kaydi import icerik
    from dalga12_fat import Fat

    fat = Fat(bolum.read())
    for ad, (_, beklenen, _) in dosyalar.items():
        gercek = icerik(fat, ad+".out")
        if gercek != beklenen:
            raise ValueError((ad, gercek[:200], beklenen[:200]))
        print(ad, "disk eşit", len(gercek), flush=True)


def arm_kos(w, dosyalar):
    from arm_ramfb_kahin import kabuk_ac
    from dalga12_imaj import DATA, ESP, gpt
    from surec_imaj import dosyali_fat

    esp, veri, disk = (w / ad for ad in ("esp.fat", "veri.fat", "disk.img"))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {"bin": {ad+".elf": elfler["arm64"] for ad, (_, _, elfler) in dosyalar.items()},
                      "veri": {ad+".txt": g for ad, (g, _, _) in dosyalar.items()}})
    _, bolum = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    with kabuk_ac(w/"vm", Path("build/kem_os.img").resolve(), True, disk=disk,
                  ek=("-no-reboot",)) as (c, _, _):
        for ad in dosyalar:
            cikti = c.komut(f"baslat {ad} veri/{ad}.txt {ad}.out", sure=25)
            durum = c.komut("sonuc")
            if durum != b"0\n" or cikti:
                raise ValueError((ad, durum, cikti))
    denetle(bolum, dosyalar)


def x86_kos(w, dosyalar):
    from boru_kahin import BoruConsole
    from dalga12_kahin import boot
    from surec_imaj import imajlar

    program = {ad+".elf": e["x86_64-none"] for ad, (_, _, e) in dosyalar.items()}
    veri = {ad+".txt": g for ad, (g, _, _) in dosyalar.items()}
    usb, nvme, sata = imajlar(w, program, dosyalar=veri)
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for ad in dosyalar:
            def dene(s):
                if not re.fullmatch(fr"\[{ad}.elf pid=\d+ cikis=0\]\n".encode(), s):
                    raise ValueError((ad, s))
            c.run(f"calistir /ev/bin/{ad}.elf /ev/veri/{ad}.txt /ev/{ad}.out", dene)
        c.shutdown()
    denetle(usb[1], dosyalar)


def hesaplar():
    # Her satırın beklenen değeri aynı işlem sırasıyla bağımsız hesaplanır.
    satir, cikti = [], []
    for i in range(50):
        a, b, c = i+0.125, (i%11)+1.25, (i%7)+0.375
        for s, x in [(f"({a}+{b})*{c}", (a+b)*c),
                     (f"{a}+{b}*{c}", a+b*c),
                     (f"(-{a}-{b})/({c}+0.5)", (-a-b)/(c+0.5)),
                     (f"{a}/{b}-{c}*({a}-0.25)", a/b-c*(a-0.25))]:
            satir.append(s)
            cikti.append(next(y for n in range(15, 18)
                              if float(y := format(x, f".{n}g")) == x))
    assert len(set(satir)) == 200
    return ("\n".join(satir)+"\n").encode(), ("\n".join(cikti)+"\n").encode()


def kos():
    with TemporaryDirectory(dir="build", prefix="uyg132-") as td:
        w = Path(td).resolve()
        # Bu hazırlık üretim çekirdeğinin içerik anahtarlı önbelleğini kullanır.
        import os
        bellek()
        subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True,
                       env=dict(os.environ, UEFI_CALISMA_DIZINI=str(w), UEFI_DERLEYICI=str(KEM),
                                UEFI_YALNIZ_DERLE="1", UEFI_KAYNAK="test/ornekler/kem_os_x86_kabuk.kem"))
        bas = monotonic()
        dosyalar = {}
        for ad, girdi, beklenen in [("json", GIRDI, ornek()), ("hesap", *hesaplar())]:
            dosyalar[ad] = (girdi, beklenen, karsilastir(w, ad, girdi, beklenen))
        arm_kos(w, dosyalar)
        x86_kos(w, dosyalar)
        sure = monotonic()-bas
        print(f"UYGULAMA132 iki mimari {sure:.2f} s")
        if sure >= 90:
            raise ValueError("90 saniye sınırı aşıldı")


if __name__ == "__main__":
    kos()
