"""ARM64 Model B kullanıcı ELF'inde değişmemiş KEMGU lexer'ını çalıştır."""

import argparse
from pathlib import Path
from struct import pack_into, unpack_from
import subprocess

from ag_arm_derle import arac
import deney_nesne
from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga52_kemgu_kahin import KAYNAKLAR
from surec_elf import KEMGU_LEXER, kullanici_bayraklari
from qemu_arm import hizlandirici

RUNTIME = Path("runtime/mimari/arm64/kullanici/kem_token.kem")
ORTAK = (Path("runtime/kem_heap.kem"), Path("runtime/kem_dizi_genis.kem"),
         Path("runtime/mimari/x86_64/kullanici/kem_metin_elf.kem"),
         Path("runtime/mimari/arm64/kem_dosya_abi.kem"),
         Path("runtime/mimari/arm64/kullanici/kem_arac_svc.kem"))
BAS = b"ARM TOKEN BAS"
SON = b"ARM TOKEN SON"


def nesne(w, derleyici, kaynak, ad, *, ek=()):
    with (w / f"{ad}.ham.ll").open("wb") as f:
        subprocess.run([derleyici, "--llvm", "--mimari", "arm64", kaynak], stdout=f, check=True)
    ir = w / f"{ad}.ll"
    with ir.open("wb") as f:
        subprocess.run([arac("awk"), "-f", "test/strip_defined_declares.awk", w / f"{ad}.ham.ll"],
                       stdout=f, check=True)
    sonuc = w / f"{ad}.o"
    komut = [arac("clang"), "-target", "aarch64-unknown-none", "-ffreestanding", "-nostdlib",
             "-O2", "-Wno-override-module", "-ffunction-sections", "-fdata-sections",
             *kullanici_bayraklari(True), *ek, "-x", "ir", ir, "-c", "-o", sonuc]
    deney_nesne.derle(kaynak, derleyici, ("arm64", False), ir, sonuc, komut)
    return sonuc


def elf_derle(w, derleyici, runtime):
    kaynak = w / "token.kem"
    kaynak.write_bytes(b"\n".join(p.read_bytes() for p in (*ORTAK, runtime)))
    arac_nesnesi = nesne(w, derleyici, kaynak, "token")
    lexer = nesne(w, derleyici, KEMGU_LEXER, "lexer")
    subprocess.run([arac("llvm-objcopy"), "--redefine-sym", "main=kemgu_lexer_main", lexer], check=True)
    elf = w / "kemgu.elf"
    subprocess.run([arac("ld.lld"), "-m", "aarch64linux", "-z", "max-page-size=4096",
                    "-T", "linker/user-aarch64.ld", "--gc-sections", "-o", elf, arac_nesnesi, lexer],
                   check=True)
    veri = elf.read_bytes()
    giris, phoff = unpack_from("<QQ", veri, 24)
    phboy, adet = unpack_from("<HH", veri, 54)
    assert giris == 0x54000000
    for i in range(adet):
        tur, bayrak, _, va, _, _, boy, _ = unpack_from("<II6Q", veri, phoff + i * phboy)
        if tur == 1:
            assert bayrak & 3 != 3 and giris <= va <= va + boy <= 0x54020000
    print(f"ARM kullanıcı ELF'i {len(veri)} bayt", flush=True)
    return elf


def disk_yaz(yol, elf, kaynak, kip, ad):
    assert len(kaynak) < 512 and len(kip) < 16 and len(ad) == 4
    veri = bytearray(max(65536, (8 * 512 + len(elf) + 511) // 512 * 512))
    veri[:5] = b"MFS1\x01"
    veri[512:516] = b"KAYN"
    pack_into("<II", veri, 512 + 16, len(kaynak), 2)
    veri[1024:1024 + len(kaynak)] = kaynak
    veri[3584:3584 + len(kip)] = kip
    veri[3600:3604] = ad
    veri[4096:4096 + len(elf)] = elf
    yol.write_bytes(veri)


def kos(w, derleyici, runtime):
    elf = elf_derle(w, derleyici, runtime)
    cekirdek = deney_derle(w, "dalga52_arm_token_konuk.kem", derleyici=Path(derleyici))
    bicim = hizlandirici()
    vakalar = []
    for ad, kaynak in KAYNAKLAR.items():
        dosya = w / ad
        dosya.write_bytes(kaynak)
        beklenen = subprocess.check_output(["build/codegen", "--token", "--mimari", "arm64", dosya])
        vakalar.append((ad, kaynak, b"--token", b"KAYN", beklenen, 0))
    vakalar.extend((
        ("eksik", b"", b"--token", b"YOKK", b"kemgu: kaynak okunamadi\n", 1),
        ("kip", b"", b"--parse", b"KAYN", b"Kullanim: kemgu --token <MiniFS-adi>\n", 2),
    ))
    for ad, kaynak, kip, dosya_adi, beklenen, kod in vakalar:
        tur = w / (ad + "-konuk")
        tur.mkdir()
        disk = tur / "disk.img"
        disk_yaz(disk, elf.read_bytes(), kaynak, kip, dosya_adi)
        with makine(tur, cekirdek, elf, 1, bicim, 3, disk=disk, netdev=None) as (q, p, seri):
            veri = bekle(ad, seri.read_bytes, lambda b: SON + b"\n" in b or b"ARM TOKEN HATA" in b,
                         sure=15, surec=p, bildirim=seri)
            assert SON + b"\n" in veri, (ad, veri[-800:])
            # Çekirdek işaretleri arasındaki ELF çıktısını ham baytlarla kıyasla.
            assert veri.split(BAS + b"\n", 1)[1].split(SON + b"\n", 1)[0] == beklenen, (ad, veri[-800:])
            bekle(ad + " çıkış kodu", seri.read_bytes,
                  lambda b: SON + b"\n" + str(kod).encode() + b"\n" in b, sure=3, surec=p, bildirim=seri)
    print(f"DALGA52 ARM TOKEN OK {derleyici} {bicim}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--runtime", type=Path, default=RUNTIME)
    a = p.parse_args()
    with calisma_dizini(prefix="d52-arm-token-") as tmp:
        kos(Path(tmp), a.derleyici, a.runtime)
