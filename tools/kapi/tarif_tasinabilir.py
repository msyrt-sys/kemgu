"""Make tariflerindeki işletim sistemine bağlı sabit yolları bul."""
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
SORUN = re.compile(r"""\bPYTHONPATH\s*[:?+]?=\s*(?:"[^"]*:[^"]*"|'[^']*:[^']*'|[^\s;'"]+:[^\s;'"]+)|(?<![\w./])/(?:dev/fd|tmp)(?=/|[\s'";)]|$)""")


def sorunlar(metin):
    devam = False
    for no, satir in enumerate(metin.splitlines(), 1):
        tarif = devam or satir.startswith("\t") or bool(re.match(r"^[^#\s:]+:(?!=).*;", satir))
        devam = tarif and satir.endswith("\\")
        if tarif and not satir.lstrip("\t @+-").startswith("#"):
            for eslesme in SORUN.finditer(satir):
                yield no, eslesme.group()


def main():
    for komut in ("PYTHONPATH=a:b python3 x", 'export PYTHONPATH="a:b"', "cat /dev/fd/2", "x=/tmp/a"):
        if not list(sorunlar("\t@" + komut)):
            raise ValueError("Kaçan örnek: " + komut)
    if list(sorunlar("# /tmp\n\t# /dev/fd\n\t@PYTHONPATH=tools python3 build/tmp/x.py")):
        raise ValueError("Geçerli tarif reddedildi")
    surucu = KOK / "tests/drivers"
    parcalar = sorted((surucu / "mk").glob("*.mk"))
    if not parcalar:
        raise ValueError("Sürücü tarifleri bulunamadı")
    hatalar = []
    for yol in [KOK / "Makefile", surucu / "Makefile.drivers", *parcalar]:
        for no, iz in sorunlar(yol.read_text(encoding="utf-8")):
            hatalar.append(f"{yol.relative_to(KOK)}:{no}: {iz}")
    if hatalar:
        print(*hatalar, sep="\n", file=sys.stderr)
        return 1
    print(f"Taşınabilir tarifler: {len(parcalar) + 2} dosya")
    return 0


if __name__ == "__main__":
    sys.exit(main())
