"""Son geniş takımın sınadığı masaüstü ve ekran kâhini hâlâ aynı mı?"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sabotaj import yas

# Yerleşim yardımcılarını ve içe aktarılan sabitleri eksik yakalamamak için
# bütün birimleri izle. Bu seçim yerleşim dışı değişimde de uyarabilir.
YOLLAR = ('tests/qemu/gorunum139.py', 'test/kullanici/masaustu.kem', 'drivers/ekran/pencere.kem')


def karma(commit=None):
    h = sha256()
    for yol in YOLLAR:
        if commit is None:
            icerik = Path(yol).read_bytes()
        else:
            icerik = subprocess.check_output(['git', 'show', f'{commit}:{yol}'], stderr=subprocess.PIPE)
        h.update(yol.encode() + b'\0' + sha256(icerik).digest())
    return h.hexdigest()


def denetle(kayit):
    simdi = karma()
    if not kayit:
        return False, f'Geniş koşum kaydı yok, yerleşim doğrulanmadı ({simdi}).'
    kimlik, _, sonuc = kayit
    if sonuc != 'GEÇTİ':
        return False, f'Son geniş koşum {kimlik[:12]} {sonuc}.'
    try:
        once = karma(kimlik)
    except subprocess.CalledProcessError:
        return False, f'{kimlik[:12]} kaydındaki yerleşim kaynakları okunamadı.'
    if once != simdi:
        return False, f'Yerleşim karması değişti ({kimlik[:12]} {once} → {simdi}).'
    return True, f'Yerleşim son geçen geniş koşumla aynı ({kimlik[:12]} {simdi}).'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--zorunlu', action='store_true', help='Eşleşmeyen teslimi reddet')
    a = p.parse_args()
    kayit = yas.son(yas.KAYIT.read_text(encoding='utf-8'), datetime.now(timezone.utc))
    uygun, bilgi = denetle(kayit)
    print(bilgi if uygun else f'UYARI: {bilgi} Geniş takım gerekli.')
    if not uygun and a.zorunlu:
        sys.exit(1)
