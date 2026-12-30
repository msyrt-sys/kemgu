"""Bağlamadan önce konaktaki Clang sürümünü doğrula."""
import re
import shutil
import subprocess


def denetle():
    # KEMGU IR'si türsüz ptr kullanır. Paket için desteklenen ilk sürüm 15.
    gerekli = "Clang 15 veya yenisini kurup clang komutunu PATH'e ekleyin."
    yol = shutil.which("clang")
    if not yol:
        raise SystemExit(f"clang bulunamadı. {gerekli}")
    try:
        sonuc = subprocess.run([yol, "--version"], capture_output=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        raise SystemExit(f"clang çalıştırılamadı. {gerekli}") from None
    surum = re.search(rb"\bclang version (\d+)\b", sonuc.stdout)
    if sonuc.returncode or not surum:
        raise SystemExit(f"clang sürümü okunamadı. {gerekli}")
    if int(surum[1]) < 15:
        raise SystemExit(f"Clang {int(surum[1])} eski. {gerekli}")
