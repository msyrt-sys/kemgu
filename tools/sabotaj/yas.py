"""Ölçülen son geniş takım koşusu ve o günden beri değişen kaynaklar."""
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys

KAYIT = Path("docs/drivers/codex158_son_genis.tsv")
BASLIK = "commit\ttarih\tsonuç"
YOLLAR = ("drivers/", "kernel/drivers/", "stdlib/drivers/", "runtime/mimari/",
          "runtime/kullanici/", "test/kullanici/", "test/ornekler/kem_os*", "boot/")


def son(metin, simdi):
    satirlar = metin.splitlines()
    if not satirlar or satirlar[0] != BASLIK:
        raise ValueError("Kayıt başlığı geçersiz")
    sonuncu = None
    for no, satir in enumerate(satirlar[1:], 2):
        kimlik, tarih, sonuc = satir.split("\t")
        zaman = datetime.fromisoformat(tarih)
        if (not re.fullmatch(r"[0-9a-f]{40}", kimlik) or sonuc not in ("GEÇTİ", "KALDI")
                or zaman.tzinfo is None or zaman > simdi or (sonuncu and zaman <= sonuncu[1])):
            raise ValueError(f"Geçersiz koşum kaydı, satır {no}")
        sonuncu = kimlik, zaman, sonuc
    return sonuncu


def degisen(kimlik):
    def git(*args):
        return subprocess.check_output(["git", *args]).decode().strip("\0").split("\0")

    izlenen = git("diff", "--no-renames", "--name-only", "-z", kimlik, "--", *YOLLAR)
    yeni = git("ls-files", "-zo", "--exclude-standard", "--", *YOLLAR)
    return sorted((set(izlenen) | set(yeni)) - {""})


def rapor(metin, simdi):
    kayit = son(metin, simdi)
    if not kayit:
        return "Geniş takım için ölçülmüş kayıt yok. Yaş ve kaynak farkı bilinmiyor."
    kimlik, zaman, sonuc = kayit
    saat = int((simdi-zaman).total_seconds()//3600)
    bilgi = f"Geniş takım {kimlik[:12]} · {zaman.isoformat()} · {sonuc} · {saat//24} gün {saat%24} saat"
    fark = degisen(kimlik)
    if fark:
        return bilgi + f"\nUYARI: kayıttan beri sürücü/masaüstü kaynağı değişti ({len(fark)} dosya)\n" + "\n".join(fark)
    return bilgi + "\nSürücü/masaüstü kaynaklarında fark yok."


if __name__ == "__main__":
    try:
        print(rapor(KAYIT.read_text(encoding="utf-8"), datetime.now(timezone.utc)))
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"Geniş takım yaşı hesaplanamadı: {e}")
