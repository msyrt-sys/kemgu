"""Git ağacının kaynak baytlarını say. Linguist sunucusuna bağlanmaz."""
import argparse
from collections import Counter
import json
from pathlib import Path, PurePosixPath
import subprocess

KOK = Path(__file__).resolve().parents[2]
DILLER = {".kem": "KEMGU", ".c": "C", ".h": "C", ".inc": "C", ".py": "Python",
          ".sh": "Shell", ".ps1": "PowerShell", ".lean": "Lean", ".s": "Assembly",
          ".js": "JavaScript", ".java": "Java", ".vim": "Vim Script", ".ld": "Linker Script",
          ".dts": "Device Tree Source", ".mk": "Makefile"}
HARIC = {"vendor", "vendored", "third_party", "third-party", "node_modules", "generated",
         "build", "docs", "belgeler", "doc", "documentation", "dist"}
# Üreteçlerin veri tabloları, gömülü fikstürler ve dağıtım kopyaları.
URETILEN = {
    "boot/efi/menu_font.h", "drivers/ekran/font_tr16.kem", "drivers/ortak/harf_veri.kem",
    "drivers/usb/hid_tus_tablosu.kem", "test/ornekler/kem_os_kilavuz_indeks.kem",
    "tests/drivers/acilis/mb2_fikstur.kem", "tests/drivers/ekran/veri/psf_gercek.kem",
    "tests/drivers/ekran/veri/psf_sentetik.kem", "tests/drivers/fs/sektor_fikstur.kem",
    "tests/drivers/fs/veri/linux_fat32.kem", "tests/drivers/sinir/dalga4_test.kem",
    "tests/drivers/usb/xhci_qemu_fikstur.kem", "tools/editor/vim/syntax/kemgu.vim",
}


def dil(yol):
    p = PurePosixPath(yol)
    if yol in URETILEN or yol.startswith("tools/linguist/samples/"):
        return None
    if HARIC.intersection(s.lower() for s in p.parts[:-1]):
        return None
    if p.name == "Makefile" or p.name.startswith("Makefile."):
        return "Makefile"
    return DILLER.get(p.suffix.lower())


def agac(ref):
    # İzlenen Git nesnesinin uzunluğu platformun CRLF ayarından bağımsızdır.
    veri = subprocess.check_output(["git", "ls-tree", "-rlz", "--full-tree", ref], cwd=KOK)
    for satir in veri.split(b"\0"):
        if satir:
            bilgi, yol = satir.split(b"\t", 1)
            kip, _, _, boy = bilgi.split()
            if kip in (b"100644", b"100755"):
                yield yol.decode(), int(boy)


def say(dosyalar):
    adet, boy = Counter(), Counter()
    for yol, n in dosyalar:
        ad = dil(yol)
        if ad:
            adet[ad] += 1
            boy[ad] += n
    toplam = sum(boy.values())
    if not toplam:
        raise ValueError("Ölçülecek kaynak yok")
    return [{"dil": ad, "dosya": adet[ad], "bayt": n, "yuzde": round(100*n/toplam, 2)}
            for ad, n in boy.most_common()]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ref", default="HEAD", help="Git revizyonu (varsayılan HEAD)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    ref = subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options",
                                   a.ref + "^{commit}"], cwd=KOK).decode().strip()
    satirlar = say(agac(ref))
    if a.json:
        print(json.dumps({"commit": ref, "diller": satirlar}, ensure_ascii=False))
    else:
        print(f"Git `{ref[:12]}` · yerel kaynak dağılımı\n")
        print("| Dil | Dosya | Bayt | Pay (%) |\n|---|---:|---:|---:|")
        for s in satirlar:
            print("| {dil} | {dosya} | {bayt} | {yuzde:.2f} |".format(**s))
