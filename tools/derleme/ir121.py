"""D.patch deneyi. Kopyadaki son IR üzerinde boyu karşılaştır, LLVM ile doğrula."""
from pathlib import Path
import re
import subprocess as sp
import sys
from boy121 import olc
from deney121 import BELGE, TABAN, calistir


def dogrula(ir, yol):
    # test/strip_defined_declares.awk ile aynı amaç. Birleşik çalışma zamanı
    # önceden bildirilmiş yerleşikleri bu birimde de tanımlıyor.
    tanim = set(re.findall(rb'^define [^\n]*?@([a-zA-Z_0-9]+)\(', ir, re.M))
    veri = re.sub(rb'^declare [^\n]*?@([a-zA-Z_0-9]+)\(.*\n',
                  lambda m: b'' if m[1] in tanim else m[0], ir, flags=re.M)
    yol.write_bytes(veri)
    calistir(["opt", "-passes=verify", "-disable-output", yol])


def dene(d, c):
    d.mkdir(parents=True, exist_ok=False)
    arac = d / "ir_daralt.py"
    with (BELGE / "D.patch").open("rb") as f:
        calistir(["patch", "--fuzz=0", arac], stdin=f)
    sinir = d / "sinir.kem"
    s = (BELGE / sinir.name).read_text(encoding="utf-8")
    sinir.write_text("kullan drivers::ortak::bayt::{oku_u8};\n" + s.replace(
        "    temizle(a, 0);", "    değişken x: Dizi<dtam8> = [1];\n"
        "    eğer oku_u8(x, 0) != 1 { ver 1; }\n    temizle(a, 0);"), encoding="utf-8")
    for ad, ek in (
        ("kabuk", ["--mimari", "x86_64-none", TABAN / "comb.kem"]),
        ("masa", ["--mimari", "x86_64-none", TABAN / "masa.kem"]),
        ("os", ["--tahliye", "--mimari", "arm64", TABAN / "os.kem"]),
        ("dil", ["test/ornekler/18_fonksiyon_dili.kem"]),
        ("D", [BELGE / "D.kem"]), ("sinir", [sinir])
    ):
        ham = d / (ad + ".ll")
        yeni = d / (ad + "-dar.ll")
        with ham.open("wb") as f:
            calistir([c, "--llvm", *ek], stdout=f)
        calistir([sys.executable, "-B", arac, "--kapali-birim", ham, yeni])
        once, sonra = ham.read_bytes(), yeni.read_bytes()
        n, gruplar = olc(once)
        print(ad, n, len(once), len(sonra), [(len(g), sum(len(m[0]) for m in g)) for g in gruplar], flush=True)
        for i, ir in enumerate((once, sonra)):
            ll = d / f"{ad}{i}.ll"
            dogrula(ir, ll)
            if ad in ("kabuk", "masa", "os"):
                hedef = "aarch64" if ad == "os" else "x86_64"
                nesne = ll.with_suffix(".o")
                calistir(["clang", "-x", "ir", "-c", "-O0", "-target",
                          hedef + "-unknown-none-elf", ll, "-o", nesne])
                calistir(["llvm-size", nesne])
            if ad not in ("D", "sinir"):
                continue
            assert len(sonra) < len(once) and b"@drivers.ortak.bayt.oku_u8(" in sonra
            assert b"@drivers.ortak.bayt.oku_le64(" not in sonra
            if ad == "D":
                assert len(re.findall(rb'^define .*@ayni\$', ir, re.M)) == 1
            ll.write_bytes(re.sub(rb"^(define .*?)\{\s*$", rb"\1sanitize_address {", ir, flags=re.M))
            exe = ll.with_suffix("")
            calistir(["clang", "-O1", "-fsanitize=address", ll, TABAN / "as.o", "-o", exe])
            for j in range(1 if ad == "D" else 5):
                x = sp.run([exe] + ["x"]*j, capture_output=True, timeout=30)
                bek = (0, b"42\n" if ad == "D" else b"2147483647\n-2\n36\n1024\n", b"")
                if j:
                    bek = (-6, b"", "PANIK: dizi sınır ihlali (i=3, boyut=3)\n".encode())
                if (x.returncode, x.stdout, x.stderr) != bek:
                    raise RuntimeError(x)


if __name__ == "__main__":
    dene(Path(sys.argv[1]), sys.argv[2])
