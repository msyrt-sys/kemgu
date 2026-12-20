"""Kâhini depo içi modül yollarıyla başlat. Kullanım: konak.py mimari dizin ... -- betik arg ..."""
from pathlib import Path
import os
import runpy
import shutil
import sys

KOK = Path(__file__).resolve().parents[2]


def main():
    ayir = sys.argv.index("--")
    mimari, *yollar = sys.argv[1:ayir]
    betik = KOK / sys.argv[ayir + 1]
    if not betik.is_file():
        raise FileNotFoundError(betik)
    if os.name == "nt" and mimari != "konak" and not shutil.which("qemu-system-" + mimari):
        print(f"ATLANDI (Windows, {mimari} QEMU yok): {betik.name}")
        return
    # Doğrudan python betik.py çağrısındaki ilk dizini ve arama sırasını koru.
    dizinler = [str(KOK / yol) for yol in yollar]
    sys.path[:1] = [str(betik.parent), *dizinler]
    # Kâhinin başlattığı Python alt süreçleri de aynı yolları görmeli.
    os.environ["PYTHONPATH"] = os.pathsep.join(dizinler)
    sys.argv = sys.argv[ayir + 1:]
    runpy.run_path(str(betik), run_name="__main__")


if __name__ == "__main__":
    main()
