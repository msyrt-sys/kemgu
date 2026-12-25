"""Bütün ret/kabul çiftlerinin tam hükmünü karşılaştır."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess

DIZIN = Path("test/kural_korpus")
MODULLER = {DIZIN / "den.kem", Path("test/kural_korpus/ikiz.kem"), Path("test/kural_korpus/alt/ikiz.kem"),
            Path("test/kural_korpus/alt/ara.kem")}


def beklentiler(dizin=DIZIN):
    yollar = set(dizin.rglob("*.kem"))
    if not yollar:
        raise ValueError("Boş kural korpusu")
    numaralar = set()
    for yol in sorted(yollar):
        bas = yol.read_text(encoding="utf-8").splitlines()[0]
        if bas == "// OK MODUL" and yol in MODULLER:
            yield yol, "OK", None
            continue
        if yol.stem.endswith("_ok"):
            if yol.with_name(yol.stem[:-3] + ".kem") not in yollar:
                raise ValueError(f"Yalnız kabul {yol}")
            continue
        m = re.fullmatch(r"// RET ([A-Z]+\d+[a-z]?) (\d+) (\d+) (\d+)", bas)
        if not m or not yol.stem.startswith(m[1] + "_") or m[4] in numaralar:
            raise ValueError(f"Geçersiz başlık veya yinelenen nokta {yol}")
        numaralar.add(m[4])
        iyi = yol.with_name(yol.stem + "_ok.kem")
        if iyi not in yollar or iyi.read_text(encoding="utf-8").splitlines()[0] != f"// OK {m[4]}":
            raise ValueError(f"Kabul ikizi eksik veya uyuşmuyor {yol}")
        yield yol, "\t".join(m.groups()[:3]), int(m[4])
        yield iyi, "OK", int(m[4])


def denetle():
    der = shutil.which("build/codegen")
    if not der:
        raise ValueError("build/codegen bulunamadı")

    def dene(girdi):
        yol, bek, _ = girdi
        r = subprocess.run([der, "--checkdump", "--mimari", "arm64", yol],
                           capture_output=True, timeout=15, encoding="utf-8")
        if r.returncode or r.stdout.splitlines() != [bek]:
            raise ValueError(f"{yol} beklenen {bek!r}, gelen {r.stdout!r} {r.stderr!r}")

    liste = list(beklentiler())
    with ThreadPoolExecutor(4) as h:
        list(h.map(dene, liste))
    cift = sum(bek != "OK" for _, bek, _ in liste)
    print(f"Kural korpusu geçti. {cift} çift, {len(liste)} tam hüküm.")


if __name__ == "__main__":
    denetle()
