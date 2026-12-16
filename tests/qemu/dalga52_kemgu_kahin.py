"""KEMGU kullanıcı ELF'inin çıktısını konak derleyicisiyle karşılaştırır."""

import argparse
import os
from pathlib import Path
import subprocess

from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, Console
from surec_elf import derle, KEMGU_ARAC_RT
from surec_imaj import imajlar

PROGRAM = "/diskler/usb0p2/bin/kemgu.elf"
KAYNAKLAR = {
    "ornek.kem": b"// Birinci ornek\nislev main() -> tam32 { ver 52; }\n",
    "turkce.kem": "işlev main() -> tam32 { değişken ölçü: tam32 = 52; ver ölçü; }\n".encode(),
    "bos.kem": b"",
}


def konuk(w, derleyici, rt):
    hedef = w / "kemgu.elf"
    derle(derleyici, Path("test/kullanici/kemgu.kem"), hedef, kemgu_arac_rt=rt)
    subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True, env={
        **os.environ, "UEFI_YALNIZ_DERLE": "1", "UEFI_DERLEYICI": derleyici,
        "UEFI_CALISMA_DIZINI": str(w), "UEFI_KAYNAK": "test/ornekler/kem_os_x86_kabuk.kem",
    })
    usb, nvme, sata = imajlar(w, {hedef.name: hedef.read_bytes()}, ek_dizinler={"": KAYNAKLAR})
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = Console(w, q, p, ser)
        pid = 1
        for ad, veri in KAYNAKLAR.items():
            kaynak = w / ad
            kaynak.write_bytes(veri)
            beklenen = subprocess.check_output(["build/codegen", "--token", kaynak])
            assert beklenen.endswith(b"\t0\n") and b"DOSYA_SONU\t" in beklenen
            c.run(f"calistir {PROGRAM} --token /ev/{ad}",
                  beklenen + f"[kemgu.elf pid={pid} cikis=0]\n".encode())
            pid += 1
        for arg, tani, kod in (
            ("--token /ev/yok.kem", b"kemgu: kaynak okunamadi (sinir 1 MiB)\n", 1),
            ("--yok /ev/ornek.kem", b"Kullanim: kemgu --token <kaynak.kem>\n", 2),
        ):
            c.run(f"calistir {PROGRAM} {arg}", tani + f"[kemgu.elf pid={pid} cikis={kod}]\n".encode())
            pid += 1
        c.shutdown()
    print(f"DALGA52 TOKEN OK {derleyici}, 3 olumlu 2 olumsuz", flush=True)


if __name__ == "__main__":
    ayr = argparse.ArgumentParser(description=__doc__)
    ayr.add_argument("derleyici", choices=("build/kemgu", "build/codegen"))
    ayr.add_argument("--runtime", type=Path, default=KEMGU_ARAC_RT)
    args = ayr.parse_args()
    with calisma_dizini(prefix="d52k-") as tmp:
        konuk(Path(tmp), args.derleyici, args.runtime)
