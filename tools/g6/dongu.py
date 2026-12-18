"""İmzalı imajı üret, yayımla, G6'yı yeniden başlat ve SOL raporunu ayır."""
import argparse
import json
from sure import olc
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from guc import uygula, parola_al
from imaj import KOK, uret
from rapor import sol_oku, donanim
from sol import kaydet, oturum


def yayinla(w, yayin):
    # Hedef dosya sistemi farklı olabilir. Yarım dosya TFTP'de görünmesin.
    with tempfile.TemporaryDirectory(dir=yayin) as ara:
        for ad in ('KEMGU.KGU', 'KEMGU.EFI'):
            yol = Path(ara)/ad
            shutil.copyfile(w/ad, yol)
            yol.chmod(0o644)
            yol.replace(yayin/ad)


def dongu(yayin, parola, anahtar, surum, cikti, derleyici='kemgu'):
    if any(yayin.resolve() in p.resolve().parents for p in (Path.home()/".config/kemgu/amt_g6", anahtar, cikti)):
        raise ValueError('Özel dosyalar yayın dizininde olamaz')
    cikti.mkdir(mode=0o700, parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(dir=KOK/'build') as yer:
        w = Path(yer)
        subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, cwd=KOK, env=dict(
            os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
            UEFI_DERLEYICI='build/'+derleyici, UEFI_KAYNAK='test/ornekler/kem_os_x86_kabuk.kem'))
        uret(w/'k.elf', w, anahtar, surum, derleyici=derleyici)
        yayinla(w, yayin)
    gunluk = cikti/'sol.jsonl'
    uygula('sol', parola)
    with oturum(parola) as fd:
        kaydet(fd, gunluk, baslat=lambda: uygula('yeniden-baslat', parola))
    (cikti/'DONANIM.TXT').write_bytes(donanim(sol_oku(gunluk)))
    (cikti/'sure.json').write_text(json.dumps(olc(gunluk), indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for ad in ('yayin', 'anahtar', 'cikti'):
        p.add_argument('--'+ad, type=Path, required=True)
    p.add_argument('--surum', type=int, required=True)
    p.add_argument('--derleyici', choices=['kemgu', 'codegen'], default='kemgu')
    try:
        a = p.parse_args()
        dongu(**vars(a), parola=parola_al())
    except Exception:
        p.exit(1, 'G6 döngüsü tamamlanamadı. Derleme, yayın, SOL ve dosya izinlerini inceleyin.\n')
