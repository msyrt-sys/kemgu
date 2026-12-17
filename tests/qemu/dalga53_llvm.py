"""Konuk LLVM metnini ve çıkış kodunu konak derleyicisiyle karşılaştırır."""

import os
from pathlib import Path
import subprocess
import sys

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, Console
from dalga52_kemgu_kahin import PROGRAM, DENETIM, KAYNAKLAR
from surec_elf import derle
from surec_imaj import imajlar


KOMUT = "calistir /diskler/usb0p2/bin/kemgu.elf --llvm /ev/ornek.kem"


def kos(w, derleyici):
    hedef = w / "kemgu.elf"
    derle(derleyici, Path("test/kullanici/kemgu.kem"), hedef)
    subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True, env={
        **os.environ, "UEFI_YALNIZ_DERLE": "1", "UEFI_DERLEYICI": derleyici,
        "UEFI_CALISMA_DIZINI": str(w), "UEFI_KAYNAK": "test/ornekler/kem_os_x86_kabuk.kem",
    })
    kaynaklar = {ad: (KAYNAKLAR | DENETIM)[ad] for ad in
                 ("ornek.kem", "turkce.kem", "tip.kem", "sentaks.kem", "ondalik.kem")}
    veri = {ad: baytlar for ad, baytlar in kaynaklar.items() if ad != "ornek.kem"}
    usb, nvme, sata = imajlar(w, {hedef.name: hedef.read_bytes()}, dosyalar=veri,
                             ek_dizinler={"": {"ornek.kem": kaynaklar["ornek.kem"]}})
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, seri):
        c = Console(w, q, p, seri)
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
        c.shutdown()
    print(f"DALGA53 LLVM OK {derleyici}, 3 IR + 3 tanı", flush=True)


if __name__ == "__main__":
    with calisma_dizini(prefix="d53llvm-") as tmp:
        kos(Path(tmp), sys.argv[1])
