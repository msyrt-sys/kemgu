"""Üretim işlevlerini sayaç ve yerel aygıt modeli ile yeniden derle."""
from pathlib import Path
import shutil
import subprocess
import tempfile

DIZIN = Path(__file__).parent
ARM = Path("runtime/mimari/arm64")
X86 = Path("runtime/mimari/x86_64")


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def kes(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def dene(ad, kod):
    with tempfile.TemporaryDirectory(dir="build", prefix="h174_") as yer:
        p = Path(yer) / ad
        kaynak = p.with_suffix(".kem")
        kaynak.write_text(kod, encoding="utf-8")
        ir = p.with_suffix(".ll")
        with ir.open("wb") as cikti:
            subprocess.run(["build/kemgu", "--llvm", kaynak], stdout=cikti, check=True)
        subprocess.run(["clang", "-Wno-override-module", "-x", "ir", ir, "-x", "none",
                        "build/kdl_runtime.o", "build/kdl_runtime_mmio.o", "-o", p], check=True)
        print(ad, flush=True)
        subprocess.run([shutil.which(str(p)) or p], check=True, timeout=45)


def blok():
    v = oku("runtime/kem_virtio_blk.kem")
    b = oku(ARM / "kem_blok_hw.kem")
    # Yalnız uçtaki MMIO ve DMA erişimlerini modelle. Zincir ve gönderim gerçek.
    dene("virtio", kes(v, "sabit VM_MAGIC", "// --- Çıplak") +
         kes(v, "çıplak işlev vblk_dsb", "// Cihaz tara") +
         v[v.index("çıplak işlev vblk_zincir"):] +
         kes(b, "işlev ab_kapasite", "// H5 profili") + oku(DIZIN / "virtio.kem.in"))


def fat():
    s = oku("drivers/fs/fat32_sektor.kem")
    nokta = "işlev sonraki(s: &değişken FatSektor, c: tam64) -> sonuç<tam64,metin> {"
    assert s.count(nokta) == 1
    dene("fat", s.replace(nokta, nokta + " s.cozum_sayisi=s.cozum_sayisi+1;") +
         oku(DIZIN / "fat.kem.in"))


def cerceve():
    s = oku("drivers/bellek/cerceve.kem")
    nokta = "işlev bit_oku(b: Dizi<dtam8>, n: tam32) -> mantıksal {"
    assert s.count(nokta) == 1
    dene("cerceve", s.replace(nokta, nokta + " bakis=bakis+1;") + oku(DIZIN / "cerceve.kem.in"))


def onbellek():
    s = oku("drivers/blok/onbellek.kem")
    nokta = "eğer k.lba==lba { ver i; }"
    assert s.count(nokta) == 1
    dene("onbellek", s.replace(nokta, "güvensiz { arama=arama+1; } " + nokta) +
         oku(DIZIN / "onbellek.kem.in"))


def onden():
    dene("onden", oku("drivers/fs/fat32_sektor.kem") +
         kes(oku(ARM / "kem_vfs_hw.kem"), "işlev kd_doldur(", "işlev av_bagla(") +
         oku(DIZIN / "onden.kem.in"))


if __name__ == "__main__":
    dene("yoklama", oku(DIZIN / "yoklama.kem"))
    blok()
    fat()
    cerceve()
    onbellek()
    onden()
    dene("dma", kes(oku(ARM / "kem_blok_hw.kem"), "işlev arm_gc_dma_oku", "işlev arm_gc_yurut")
         + oku(DIZIN / "dma.kem.in"))
