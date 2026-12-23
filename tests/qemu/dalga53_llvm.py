"""Konuk LLVM metnini ve çıkış kodunu konak derleyicisiyle karşılaştırır."""

import argparse
import os
from pathlib import Path
import re
import subprocess
from time import perf_counter_ns

from calisma_dizini import calisma_dizini
from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga52_kemgu_kahin import PROGRAM, DENETIM, KAYNAKLAR
from surec_elf import derle, KEMGU_ARAC_RT
from surec_imaj import imajlar


KOMUT = "calistir /diskler/usb0p2/bin/kemgu.elf --llvm /ev/ornek.kem"
KOMUT_DOSYA = "/diskler/usb0p2/bin/kemgu.elf --llvm /ev/ornek.kem > /ev/ornek.ll"
KESIRLI32 = 'işlev main() -> tam32 { değişken x: kesirli32 = 0.1; ver 0; }\n'.encode()
ORTA = ("".join(f"işlev deneme_{i}() -> tam32 {{ değişken n: tam32 = {i}; ver n; }}\n"
                for i in range(72)) + "işlev main() -> tam32 { ver deneme_0(); }\n").encode()


def konak_olc(w, komut):
    kayit = w / "konak.rss"
    bas = perf_counter_ns()
    sonuc = subprocess.run(["/usr/bin/time", "-f", "%M", "-o", kayit, *komut],
                           capture_output=True, check=False)
    ms = (perf_counter_ns() - bas) / 1_000_000
    rss = int(kayit.read_text(encoding="ascii"))
    assert sonuc.returncode == 0 and rss > 0 and not sonuc.stderr, sonuc.stderr
    return sonuc.stdout, ms, rss


def konuk_olc(c, w, kaynaklar, derleyici, tekrar):
    pid = 0
    for ad, veri in kaynaklar.items():
        kaynak = w / ad
        kaynak.write_bytes(veri)
        komut = KOMUT if ad == "ornek.kem" else f"calistir {PROGRAM} --llvm /ev/veri/{ad}"
        for tur in range(1, tekrar + 1):
            pid += 1
            ir, ms, rss = konak_olc(w, ["build/codegen", "--llvm", "--mimari", "x86_64-none", kaynak])
            assert ir.endswith(b"\n") and b"define i32 @" in ir
            desen = re.escape(ir) + rb"KEMGU OLCUM heap-bayt ve tik\n(\d+)\n(\d+)\n"
            desen += re.escape(f"[kemgu.elf pid={pid} cikis=0]\n".encode())

            def olc(cikti):
                sonuc = re.fullmatch(desen, cikti)
                assert sonuc, (ad, cikti[-320:])
                heap, tik = map(int, sonuc.groups())
                assert 0 < heap <= 8388608, ("konuk heap", heap)
                print(f"DALGA53 OLCUM {derleyici} {ad} {tur} {len(veri)} {len(ir)} {heap} {tik} {ms:.3f} {rss}",
                      flush=True)

            c.run(komut, olc)


def kos(w, derleyici, *, tekrar=0, runtime=KEMGU_ARAC_RT):
    hedef = w / "kemgu.elf"
    if tekrar:
        kod = runtime.read_text(encoding="utf-8")
        bayrak = "sabit KEM_ARAC_OLC: mantıksal = yanlış;"
        assert kod.count(bayrak) == 1
        runtime = w / "kemgu-olc.kem"
        runtime.write_text(kod.replace(bayrak, bayrak.replace("yanlış", "doğru")), encoding="utf-8")
    derle(derleyici, Path("test/kullanici/kemgu.kem"), hedef, kemgu_arac_rt=runtime)
    subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True, env={
        **os.environ, "UEFI_YALNIZ_DERLE": "1", "UEFI_DERLEYICI": derleyici,
        "UEFI_CALISMA_DIZINI": str(w), "UEFI_KAYNAK": "test/ornekler/kem_os_x86_kabuk.kem",
    })
    if tekrar:
        kaynaklar = {"ornek.kem": KAYNAKLAR["ornek.kem"], "orta.kem": ORTA}
    else:
        havuz = KAYNAKLAR | DENETIM
        kaynaklar = {ad: havuz[ad] for ad in
                     ("ornek.kem", "turkce.kem", "tip.kem", "sentaks.kem", "ondalik.kem")}
    veri = {ad: baytlar for ad, baytlar in kaynaklar.items() if ad != "ornek.kem"}
    if not tekrar:
        # 1 + 2^-24 ve 1 + 3*2^-24 eşit uzaklıkta, ters yönlere yuvarlanır.
        sinir = ("işlev main() -> tam32 { " + "".join(
            f"değişken x{i}: kesirli32 = {x}; " for i, x in enumerate((
                "1.000000059604644775390625", "1.000000178813934326171875",
                "1.401298464324817e-45", "5.0e-324", "-0.85", "65536.0", "0.0",
                "3.4028234663852886e38"))) + "ver 0; }\n").encode()
        kesirler = {"kesir32.kem": KESIRLI32, "sinir.kem": sinir}
        veri.update(kesirler)
    usb, nvme, sata = imajlar(w, {hedef.name: hedef.read_bytes()}, dosyalar=veri,
                             ek_dizinler={"": {"ornek.kem": kaynaklar["ornek.kem"]}})
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        if tekrar:
            konuk_olc(c, w, kaynaklar, derleyici, tekrar)
            c.shutdown()
            return
        for pid, (ad, veri) in enumerate(kaynaklar.items(), 1):
            kaynak = w / ad
            kaynak.write_bytes(veri)
            host = subprocess.run(["build/codegen", "--llvm", "--mimari", "x86_64-none", kaynak],
                                  capture_output=True, check=False)
            if ad in ("tip.kem", "sentaks.kem"):
                assert host.returncode == 1 and not host.stdout and host.stderr
            else:
                assert host.returncode == 0 and b"define i32 @main(" in host.stdout and not host.stderr
            komut = KOMUT if ad == "ornek.kem" else f"calistir {PROGRAM} --llvm /ev/veri/{ad}"
            cikis = f"[kemgu.elf pid={pid} cikis={host.returncode}]\n".encode()
            c.run(komut, host.stdout + host.stderr + cikis)
        c.run(f"calistir {PROGRAM} --llvm /ev/yok.kem",
              b"kemgu: kaynak okunamadi (sinir 1 MiB)\n[kemgu.elf pid=6 cikis=1]\n")
        for pid, (ad, veri) in enumerate(kesirler.items(), 7):
            kaynak = w / ad
            kaynak.write_bytes(veri)
            ir = subprocess.check_output(["build/codegen", "--llvm", "--mimari", "x86_64-none", kaynak])
            assert b"store float" in ir
            c.run(f"calistir {PROGRAM} --llvm /ev/veri/{ad}",
                  ir + f"[kemgu.elf pid={pid} cikis=0]\n".encode())
        c.run(KOMUT_DOSYA)
        c.shutdown()
    beklenen = subprocess.check_output(["build/codegen", "--llvm", "--mimari", "x86_64-none", w / "ornek.kem"])
    assert icerik(Fat(usb[1].read()), "ornek.ll") == beklenen
    print(f"DALGA53 LLVM OK {derleyici}, 5 IR + 3 tanı + FAT belge", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("derleyici", choices=("build/codegen", "build/codegen.exe"))
    ap.add_argument("--tekrar", type=int, default=0, help="Her kaynak için performans koşusu sayısı")
    ap.add_argument("--runtime", type=Path, default=KEMGU_ARAC_RT)
    args = ap.parse_args()
    if args.tekrar < 0:
        ap.error("tekrar negatif olamaz")
    with calisma_dizini(prefix="d53llvm-") as tmp:
        kos(Path(tmp), args.derleyici, tekrar=args.tekrar, runtime=args.runtime)
