"""Geniş takımın sonuç TSV'sinden son başarılı koşumları izle. Kapı çalıştırmaz."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import math
import os
from pathlib import Path
import platform
import sys
from tempfile import NamedTemporaryFile
import time

BASLIK = 'hedef\trc\tsure_sn\tdurum'


def hedefler():
    # Kayıt denetimiyle aynı kök ve alt make grafiğini kullan.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/kapi'))
    from kayit_denetimi import KOK, SURUCU_MK, alt_make_ulasimi, kapi
    from make_tarifleri import tarifleri_oku
    ana = tarifleri_oku(KOK, 'Makefile')
    alt = tarifleri_oku(KOK, 'Makefile', SURUCU_MK)
    return {ad for ad in alt_make_ulasimi(ana, alt, 'test_surucu_genis') if kapi(ad)}


def kaydet(rapor, kok, makine, adlar, simdi):
    if not makine.strip() or any(c in makine for c in '\n\r\t'):
        raise ValueError('Makine adı gerekli')
    # Atomik yayımlanan raporun kendi tarihini kullan. Tekrar okuma yaşını sıfırlamaz.
    with rapor.open(encoding='utf-8') as f:
        zaman = os.fstat(f.fileno()).st_mtime_ns
        satirlar = f.read().splitlines()
    if zaman > simdi or not satirlar or satirlar[0] != BASLIK:
        raise ValueError('Geçersiz tarih veya geniş takım başlığı')
    gorulen, yesil = set(), []
    for satir in satirlar[1:]:
        ad, rc, sure, durum = satir.split('\t')
        if not ad or ad in gorulen or not math.isfinite(float(sure)) or float(sure) < 0:
            raise ValueError(f'Geçersiz veya yinelenen kayıt {satir}')
        gorulen.add(ad)
        if int(rc) == 0 and durum in ('ortak', 'tarif') and ad in adlar:
            yesil.append(ad)
    if not gorulen.intersection(adlar):
        raise ValueError('Geniş takımdan kapı yok')
    if yesil:
        # Koşum başına bağımsız dosya. Başarısız ve eski koşumlar yeşili silemez.
        kok.mkdir(parents=True, exist_ok=True)
        veri = ''.join(f'{ad}\t{zaman}\t{makine}\n' for ad in sorted(yesil)).encode()
        with NamedTemporaryFile(dir=kok, delete=False) as f:
            f.write(veri)
        Path(f.name).replace(kok / (sha256(veri).hexdigest() + '.tsv'))
    return len(yesil)


def durumlar(kok, adlar, simdi, gun):
    if gun <= 0:
        raise ValueError('Gün sayısı pozitif olmalı')
    son = {}
    for yol in kok.glob('*.tsv'):
        for satir in yol.read_text(encoding='utf-8').splitlines():
            ad, zaman, makine = satir.split('\t')
            if int(zaman) > simdi:
                raise ValueError(f'Gelecekte kayıt {ad}')
            son[ad] = max(son.get(ad, (0, '')), (int(zaman), makine))
    for ad in sorted(adlar):
        if ad not in son:
            yield ad, '-', '-', 'KAYIT YOK'
        else:
            zaman, makine = son[ad]
            tarih = datetime.fromtimestamp(zaman / 1e9, timezone.utc).isoformat(timespec='seconds')
            bayat = simdi - zaman > gun * 86400 * 10**9
            yield ad, tarih, makine, 'BAYAT' if bayat else 'güncel'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rapor', type=Path, help='Yerel surucu_genis.tsv dosyasını içeri al')
    p.add_argument('--makine', default=platform.node())
    p.add_argument('--dizin', type=Path, default=Path('build/genis189'))
    p.add_argument('--gun', type=int, default=7)
    a = p.parse_args()
    adlar = hedefler()
    simdi = time.time_ns()
    if a.rapor:
        kaydet(a.rapor, a.dizin, a.makine, adlar, simdi)
    print('hedef\tson_yeşil_UTC\tmakine\tdurum')
    for satir in durumlar(a.dizin, adlar, simdi, a.gun):
        print(*satir, sep='\t')
        if satir[-1] != 'güncel':
            print('UYARI', satir[0], satir[-1], file=sys.stderr)


if __name__ == '__main__':
    main()
