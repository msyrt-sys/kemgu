"""İki derleyici için tanı akışlarını ve çıplak hedeflerin IR'ını karşılaştır."""
from collections import Counter
from pathlib import Path
import subprocess
import sys


def sonuc(ikili, p, ek):
    r = subprocess.run([ikili, *ek, p], capture_output=True, timeout=45)
    if r.returncode not in (0, 1) or (not r.returncode and not r.stdout):
        raise ValueError((ikili, p, ek, r.returncode, r.stderr[:120]))
    return r.returncode, r.stdout, r.stderr


def denetle(taban, aday):
    for dizin, kipler in [("check_korpus", [("--checkdump",), ("--check",)]),
                          ("cg_korpus", [("--llvm", "--mimari", m) for m in ("arm64", "x86_64-none")])]:
        yollar = sorted(Path("test", dizin).glob("*.kem"))
        if not yollar:
            raise ValueError(dizin)
        for ek in kipler:
            say = Counter()
            for p in yollar:
                ilk = sonuc(taban, p, ek)
                if sonuc(aday, p, ek) != ilk:
                    raise ValueError((p, ek, "durum veya çıktı farklı"))
                say[ilk[0]] += 1
            if not say[0]:
                raise ValueError("Başarılı örnek yok")
            print(ek, len(yollar), dict(say), flush=True)


if __name__ == "__main__":
    denetle(*sys.argv[1:])
