"""Üretim işlevlerini sayaç ve yerel aygıt modeli ile yeniden derle."""
from pathlib import Path
import random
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
        subprocess.run([p], check=True, timeout=45)


def blok():
    v = oku("runtime/kem_virtio_blk.kem")
    b = oku(ARM / "kem_blok_hw.kem")
    # Yalnız uçtaki MMIO ve DMA erişimlerini modelle. Zincir ve gönderim gerçek.
    kod = (kes(v, "sabit VM_MAGIC", "// --- Çıplak") +
           kes(v, "çıplak işlev vblk_dsb", "// Cihaz tara") +
           v[v.index("çıplak işlev vblk_zincir"):] +
           kes(b, "işlev ab_kapasite", "// H5 profili") + oku(DIZIN / "virtio.kem.in"))
    dene("virtio", kod)
    # Bozma: saklanan geometri nesli yok sayarsa küçülen istek sınırı kaçar.
    nokta = "ab_geo_nesil==nesil"
    assert kod.count(nokta) == 1
    try:
        dene("geometri", kod.replace(nokta, "doğru"))
    except subprocess.CalledProcessError as e:
        assert e.returncode == 3, e
    else:
        raise AssertionError("bayat geometri yakalanmadı")


def fat():
    s = oku("drivers/fs/fat32_sektor.kem")
    nokta = "işlev sonraki(s: &değişken FatSektor, c: tam64, iz: &değişken FatIz) -> sonuç<tam64,metin> {"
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
         kes(oku(ARM / "kem_vfs_hw.kem"), "// Planın birlikte istediği", "çıplak işlev kd_ext2_onbellek_taban(") +
         oku(DIZIN / "onden.kem.in"))


def baslat():
    s = oku(X86 / "kem_apic_hw.kem")
    s = kes(s, "işlev smp_baslat(", "çıplak işlev smp_cevrimici_say")
    dene("baslat", oku(DIZIN / "baslat.kem.in") + s[s.index("        no = 1;"):])


def arm():
    s = oku(ARM / "kem_smp_hw.kem")
    dene("arm", kes(s, "çıplak işlev kas_kosan_sure", "çıplak işlev kas_baslat") +
         oku(DIZIN / "arm.kem.in") + kes(s, "        değişken aff: tam64 = kg_oku64(p + 8);",
                                        "// Aynı duvar saati"))


def hpet():
    s = oku(X86 / "kem_acpi_uefi.kem")
    i = s.index("çıplak işlev hpet_fark(")
    j = s.index("\n}", s.index("işlev uefi_hpet_kalibre()")) + 2
    model = oku(DIZIN / "hpet.kem.in")
    if "uefi_hpet_basla();" in kes(s, "işlev uefi_acpi_dok(", "eşleş uefi_apic_kur(b)"):
        model = model.replace("// BASLA", "uefi_hpet_basla();")
    dene("hpet", s[i:j] + "\n" + model)


def fd():
    vfs = oku(ARM / "kem_vfs_hw.kem")
    dene("fd", oku("drivers/fs/fat32_sektor.kem") +
         kes(oku("test/ornekler/kem_os_vfs_ortak.kem"), "işlev kv_bag_guncelle(", "// ARM ve x86 kabuğunun") +
         kes(oku(ARM / "kem_fd_hw.kem"), "işlev afd_oku(", "işlev afd_yaz(") +
         kes(vfs, "işlev av_fat_planla(", "// Ortak kabuk çıktısı") + oku(DIZIN / "fd.kem.in"))


def lru():
    # Eski düz liste modeli, sabit tohumla hem isabet hem atma üretir.
    rng = random.Random(174)
    kod = [oku("drivers/blok/onbellek.kem"), oku(DIZIN / "lru.kem.in"),
           "işlev main() -> tam32 {"]
    for n in (1, 2, 3, 7, 16, 65):
        sira, iz = [], []
        for i in range(1500):
            lba = rng.randrange(2 * n)
            if i % 29 == 0:
                sira = [-1] * len(sira)
            if lba in sira:
                sira.remove(lba)
            if len(sira) == n:
                sira.pop(0)
            sira.append(lba)
            iz.extend((lba, sira[0]))
        kod.append(f"eğer sira174({n},{iz})!=0 {{ ver {n}; }}")
    dene("lru", "\n".join(kod + ["ver 0; }"]))


if __name__ == "__main__":
    dene("yoklama", oku(DIZIN / "yoklama.kem"))
    blok()
    fat()
    fd()
    cerceve()
    onbellek()
    lru()
    onden()
    baslat()
    arm()
    hpet()
    dene("dma", kes(oku(ARM / "kem_blok_hw.kem"), "işlev arm_gc_dma_oku", "işlev arm_gc_yurut")
         + oku(DIZIN / "dma.kem.in"))
