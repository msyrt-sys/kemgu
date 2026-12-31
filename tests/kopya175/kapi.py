"""kem_heap.kem memcpy/memmove/memset: libc ile aynı sonuç (ASan) ve sözcük gövdesi. Bozma: üç kusurlu kopya kırmızı olmalı."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ADLAR = ("memcpy", "memmove", "memset")
KAYNAK = Path("runtime/kem_heap.kem").read_text(encoding="utf-8")


def parca():
    bas = KAYNAK.index("çıplak işlev memcpy(")
    s = KAYNAK[bas:KAYNAK.index("// ====", bas)]
    for ad in ADLAR:
        s = s.replace(f"işlev {ad}(", f"işlev yeni_{ad}(")
    return s


def dene(d, s):
    (d / "k.kem").write_text(s, encoding="utf-8", newline="")
    ir = subprocess.run([sys.argv[1], "--llvm", d / "k.kem"], check=True, capture_output=True).stdout
    (d / "k.ll").write_bytes(ir)
    subprocess.run(["clang", "-O1", "-w", "-fno-builtin", "-fsanitize=address,undefined", "tests/kopya175/karsilastir.c",
                    "-x", "ir", d / "k.ll", "-o", d / "k"], check=True)
    q = subprocess.run([d / "k"], capture_output=True, text=True, timeout=60)
    return q.returncode == 0 and q.stdout.startswith("doğru ")


def main():
    s = parca()
    govde = len(re.findall(r"\*wd = |\*yd = ", s))
    if govde != 4:
        raise SystemExit(f"sözcük gövdesi sayısı {govde}, beklenen 4: kopya yine bayt bayt")
    if s.count("((da ^ sa) & 7) == 0") != 2:   # MMU kapalı ARM64'te hizasız sözcük erişimi istisnadır; konak bunu göstermez
        raise SystemExit("eş hizalama koşulu eksik")
    with tempfile.TemporaryDirectory(dir="build") as t:
        d = Path(t)
        if not dene(d, s):
            raise SystemExit("kopya işlevleri libc'den farklı")
        for ad, a, b in (("yön", "(da olarak dtam64) <= (sa olarak dtam64)", "doğru"),
                         ("sözcük sonu", "iken i + 8 <= n {", "iken i < n {"),
                         ("hizasız sözcük", "(64 - kay)", "(56 - kay)"),
                         ("dolgu baytı", "w = w | (w << 32);", "")):
            if a not in s:
                raise SystemExit(f"bozma uygulanamadı: {ad}")
            if dene(d, s.replace(a, b)):
                raise SystemExit(f"bozma yakalanmadı: {ad}")
    print("Çekirdek kopyası: 122688 karşılaştırma aynı, 4 bozma kırmızı")


main()
