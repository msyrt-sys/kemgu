"""İzlenen her .kem için aynı göreli yolda iki biçimleme ve iki LLVM üretimi."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path("tools/arac222").resolve()))
from bicim import KEMGU, bicimle
from arac import kosucu_kaynagi


def derle(kok, yol):
    p = subprocess.run([KEMGU, "--llvm", yol], cwd=kok, capture_output=True, timeout=120)
    if p.returncode not in (0, 1) or (not p.returncode and not p.stdout):
        raise ValueError((yol, p.returncode, p.stderr[:400]))
    return p.returncode, p.stdout if not p.returncode else None


def tara(kok):
    liste = subprocess.check_output(["git", "ls-files", "-z", "--", "*.kem"]).decode()
    yollar = [Path(x) for x in liste.split("\0") if x]
    for yol in yollar:
        hedef = kok / yol
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_bytes(yol.read_bytes())
    # Alt make ile çalışan aracın iki parçalı şablonunu da aynı kapıdan geçir.
    uretici = Path("tools/arac222/arac222-uret.kem")
    (kok / uretici).parent.mkdir(parents=True, exist_ok=True)
    (kok / uretici).write_bytes(kosucu_kaynagi())
    print(len(yollar), "izlenen kaynak ve bir üretilmiş sınama aracı", flush=True)
    yollar.append(uretici)
    say = Counter()
    hatalar = []
    for i, yol in enumerate(yollar, 1):
        hedef = kok / yol
        veri = hedef.read_bytes()
        yeni = bicimle(veri)
        if bicimle(yeni) != yeni:
            hatalar.append((yol, "ikinci biçim"))
        once = derle(kok, yol)
        hedef.write_bytes(yeni)
        sonra = derle(kok, yol)
        hedef.write_bytes(veri)
        if once != sonra:
            hatalar.append((yol, "LLVM", once[0], sonra[0]))
        say[once[0], yeni != veri] += 1
        if i % 500 == 0:
            print(i, say, len(hatalar), flush=True)
    print(len(yollar), say, "fark", len(hatalar), *hatalar[:20])
    if not yollar or not say[0, True] or hatalar:
        raise SystemExit(1)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build", prefix="bicim222-") as td:
        tara(Path(td))
