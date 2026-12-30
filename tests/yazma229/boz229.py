"""Bozmalar yalnız geçici kopyada derlenir. Derleme kırmızısı kabul edilmez."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from ortak import derle

D = Path(__file__).parent


def konum(w):
    for ad in ['fs', 'ortak']:
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    dosya = w/'konum.kem'
    s = (w/'drivers/fs/fat32_sektor_yaz.kem').read_text(encoding='utf-8')
    s += (D/'konum.kem.in').read_text(encoding='utf-8')
    for eski, yeni, kod in [
        ('', '', 0),
        ('s.yaz_surumu==s.bag_surumu ve ', '', 18),
        ('ve s.yaz_zinciri[0]==ilk', '', 16),
        ('s.yaz_sonraki=k;', 's.yaz_sonraki=0;', 4),
        ('s.yaz_en_buyuk=onceki_en_buyuk;', 's.yaz_en_buyuk=0;', 4),
        ('tut ve s.yaz_surumu==', 'yanlış ve s.yaz_surumu==', 7),
    ]:
        assert not eski or s.count(eski) == 1
        dosya.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')
        p = derle(w, dosya.name, 'dene')
        r = subprocess.run([p], timeout=5).returncode
        assert r == kod, (eski, kod, r)
        print('KONUM229', 'RED' if kod else 'OK', r, eski, flush=True)


def kopya(w):
    # 220'nin bağımsız bayt tanımı, 128 bayt ve iki yanındaki boylar.
    shutil.copytree('drivers/ortak', w/'drivers/ortak')
    shutil.copy('tests/oshiz220/bayt.kem.in', w/'kopya.kem')
    yol = w/'drivers/ortak/bayt.kem'
    s = yol.read_text(encoding='utf-8')
    a = 'bayt_kopya8(dst+k+96,src+k+96,32);'
    b = 'bayt_kopya8(dst+k+96,src+k+64,32);'
    ilk, orta, son = s.split(a)
    for kaynak, kod in [(s, 0), (ilk+b+orta+a+son, 9), (ilk+a+orta+b+son, 7)]:
        yol.write_text(kaynak, encoding='utf-8', newline='')
        p = derle(w, 'kopya.kem', 'kopya')
        r = subprocess.run([p], timeout=5).returncode
        assert r == kod, (kod, r)
        print('KOPYA229', 'RED' if kod else 'OK', r, flush=True)


def tasima(w):
    # Aşama 3, 1, 0 sırasıyla gelen planın son görüntüsünü 212 ile denetle.
    from ortak import kes
    w.mkdir()
    arm = Path('runtime/mimari/arm64')
    b = (arm/'kem_blok_hw.kem').read_text(encoding='utf-8')
    v = (arm/'kem_vfs_hw.kem').read_text(encoding='utf-8')
    s = (kes(b, 'sabit AB_YUVA:', 'işlev ab_parcali_oku(')
         + kes(v, 'işlev av_onbellek_tasi(', 'işlev av_fat_planla(')
         + Path('tests/dizin212/etiket.kem.in').read_text(encoding='utf-8'))
    eski = 'eğer baslangic==j-1 { baslangic=j; }'
    assert s.count(eski) == 1
    for kaynak, kod in [(s, 0), (s.replace(eski, 'baslangic=j;'), 27)]:
        (w/'etiket.kem').write_text(kaynak, encoding='utf-8', newline='')
        p = derle(w, 'etiket.kem', 'etiket')
        r = subprocess.run([p], timeout=5).returncode
        assert r == kod, (kod, r)
        print('TASIMA229', 'RED' if kod else 'OK', r, flush=True)


def arm_onek(w):
    # Ayrı derleme, kısa kapının dışında. Boşaltma sayısını 209 denetler.
    sys.path.insert(0, 'tests/yazma209')
    from ag_arm_derle import derle as cekirdek_derle
    from kapi import dene as iz_dene
    s = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    eski = 'eğer i==bas ve s.asama==asama { bas=bas+n; }'
    assert s.count(eski) == 1
    kaynak = w/'deney.kem'
    kaynak.write_text(s.replace(eski, 'bas=bas+n;'), encoding='utf-8', newline='')
    imaj = cekirdek_derle(w/'arm', Path('build/codegen'), kaynak)
    try:
        iz_dene(w/'iz', imaj, 1)
    except AssertionError as e:
        assert e.args[0][0] == 'boşaltma', e
        print('ONEK229 RED', e, flush=True)
    else:
        raise AssertionError('Eksik aşama kabul edildi')


def dene(w):
    konum(w/'konum')
    kopya(w/'kopya')
    tasima(w/'tasima')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='b229-') as td:
        (arm_onek if sys.argv[1:] == ['arm'] else dene)(Path(td).resolve())
