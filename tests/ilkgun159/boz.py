"""Kısa kapının dışındaki dört derlenebilir bozma. İzlenen kaynak değişmez."""
from pathlib import Path
import subprocess
import sys
import tempfile

KOK = Path(__file__).resolve().parents[2]
ILK = "tests/ilkgun159/dene.py"
LSP = "tests/lsp159/komsu.py"
KOSUL = "ay_metin_listede(dizi_al(iz.bag, i), yol)"


def sinama(dizin, kaynak, ad, eski, yeni, betik, iz):
    if kaynak.count(eski) != 1:
        raise ValueError((ad, "beklenen tek yer bulunamadı"))
    with tempfile.TemporaryDirectory(dir=dizin) as td:
        yol = Path(td)
        kem = yol / "codegen.kem"
        ir = yol / "codegen.ll"
        ikili = yol / "codegen"
        kem.write_bytes(kaynak.replace(eski, yeni).encode())
        if eski.encode() in kem.read_bytes():
            raise ValueError(ad)
        with ir.open("wb") as f:
            subprocess.run(["build/kurucu", "--llvm", "--tahliye", kem], stdout=f, check=True)
        subprocess.run(["clang", "-O0", "-x", "ir", ir, "-x", "none", "build/kdl_runtime.o",
                        "-o", ikili], check=True)
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", betik, ikili],
                           encoding="utf-8", capture_output=True, timeout=60)
        if p.returncode != 1 or iz not in p.stderr:
            raise ValueError((ad, p.returncode, p.stdout, p.stderr))
        print(ad, "→ kırmızı", next(s for s in p.stderr.splitlines() if iz in s), flush=True)


if __name__ == "__main__":
    kaynak = (KOK / "selfhost/codegen.kem").read_bytes().decode()
    satir = next(s for s in kaynak.splitlines() if 'metin_esit(anahtar, "fn")' in s)
    for bozma in [
        ("satır silme", satir, "", ILK, "ValueError: (33, 'fn'"),
        ("yanlış öneri", "Örneğin 'değil a' yazın.", "Örneğin 've a' yazın.", ILK, "ValueError: (1, '!a'"),
        ("bildirim yok", KOSUL, "yanlış", LSP, "FAIL: test_iz_kayit"),
        ("ilgisiz belge", KOSUL, "doğru", LSP, "FAIL: test_iz_yuk"),
    ]:
        sinama(KOK / "build", kaynak, *bozma)
