"""Paket girdilerini ayrı bir çalışma dizininde, önbelleksiz üret."""
from concurrent.futures import ThreadPoolExecutor
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]


def bellek():
    satir = next(s for s in Path("/proc/meminfo").read_text().splitlines()
                 if s.startswith("MemAvailable:"))
    if int(satir.split()[1]) < 10 * 1024**2:
        raise SystemExit("Derleme için en az 10 GiB kullanılabilir bellek gerekli.")


def kos(*komut, **ek):
    bellek()
    subprocess.run(komut, check=True, **ek)


def derle(dizin, *, yalniz_imaj=False):
    # Konak derleyicisi kök yapımının ürünü. İkinci paketleyiciyle yarışma.
    with (KOK / "build/surum143.lock").open("ab") as kilit:
        fcntl.flock(kilit, fcntl.LOCK_EX)
        kos("make", "-j1", "build/kemgu", cwd=KOK)
        (dizin / "build").mkdir()
        shutil.copyfile(KOK / "build/kemgu", dizin / "build/kemgu")
        (dizin / "build/kemgu").chmod(0o755)
    # Çekirdekler ve çalışma zamanı her paketlemede baştan kurulur.
    for ad in ("Makefile", "linker", "runtime", "tohum", "tools",
               "test", "tests", "drivers", "stdlib", "kütüphane"):
        (dizin / ad).symlink_to(KOK / ad)
    # Çekirdeğin gömdüğü kılavuzdaki sanal ağ örneğini TEST-NET-1 ile
    # değiştir. Dizin bayt ofsetlerini ve depodaki kaynağı aynen koru.
    (dizin / "boot").mkdir()
    for yol in (KOK / "boot").iterdir():
        if yol.name != "kilavuz.dat":
            (dizin / "boot" / yol.name).symlink_to(yol)
    kilavuz = (KOK / "boot/kilavuz.dat").read_bytes()
    eski = b"   `10.0.2.42/24 10.0.2.2 10.0.2.3`"
    yeni = b" `192.0.2.4/24 192.0.2.1 192.0.2.2`"
    if len(eski) != len(yeni):
        raise ValueError("Kılavuz örneğinin boyu değişti")
    (dizin / "boot/kilavuz.dat").write_bytes(kilavuz.replace(eski, yeni))
    ortam = {k: os.environ[k] for k in ("PATH", "HOME") if k in os.environ}
    ortam.update(LC_ALL="C.UTF-8", PYTHONDONTWRITEBYTECODE="1", SOURCE_DATE_EPOCH="0",
                 KEMGU_CEKIRDEK_ONBELLEK="0", DEBUGINFOD_URLS="")
    secenek = ["--imaj"] if yalniz_imaj else []
    kos(sys.executable, "-B", Path(__file__).resolve(), *secenek, cwd=dizin, env=ortam)


def girdiler():
    sys.path[:0] = ["tests/qemu", "tools"]

    kos("make", "-j2", "-f", "Makefile", "-f", "tests/drivers/mk/143-surum.mk",
        "surum143_girdiler")
    if sys.argv[1:] == ["--imaj"]:
        # Ortak nesneler hazır. Ayrı çalışma dizinleri ve bağımsız çekirdekler.
        with ThreadPoolExecutor(max_workers=1) as havuz:
            arm = havuz.submit(arm_imaji)
            usb_imaji()
            arm.result()
    else:
        kos("clang", "-std=c11", "-O3", "-c", "runtime/kdl_runtime.c", "-o", "build/kdl_runtime.o")
        usb_imaji()
        arm_imaji()


def usb_imaji():
    from surec_imaj import usb_hazirla

    # UEFI başlığındaki bağlama saatini sıfırla. Yazıcı EFI'yi iki kez gömer.
    kos("bash", "test/bm_x86_uefi_harness.sh",
        env=dict(os.environ, UEFI_YALNIZ_DERLE="1", UEFI_CALISMA_DIZINI="build/usb",
                 UEFI_DERLEYICI="build/kemgu", UEFI_KAYNAK="test/ornekler/kem_os_x86_kabuk.kem"))
    kos("lld-link", "-timestamp:0", "-subsystem:efi_application", "-entry:efi_main",
        "-nodefaultlib", "-out:build/usb/esp/EFI/BOOT/BOOTX64.EFI", "build/usb/stub.obj")
    usb_hazirla(Path("build/usb"), {})


def arm_imaji():
    from ag_arm_derle import derle as arm_derle
    from dalga12_imaj import DATA, gpt
    from surec_imaj import dosyali_fat

    # ARM kaynak sırası kök tarifinden gelir (hazir121.py ile aynı yöntem).
    satir, = (s for s in Path("Makefile").read_text(encoding="utf-8").splitlines()
              if " > $(BUILD)/kem_os_comb.kem" in s and "@cat " in s)
    kaynak = Path("build/kem_os_comb.kem")
    kaynak.write_bytes(b"".join(Path(p).read_bytes() for p in
                                satir.split("@cat ")[1].split(" > ")[0].split()))
    kos(sys.executable, "test/x86_heap_bagla.py", "--arm", kaynak)
    bellek()
    arm_derle(Path("build/arm"), Path("build/kemgu"), kaynak)
    veri = Path("build/arm/veri.fat")
    dosyali_fat(veri, {"ev": {}})
    gpt(Path("build/arm/veri.img"), [(veri, 0, DATA)])


if __name__ == "__main__":
    girdiler()
