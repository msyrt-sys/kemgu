"""Make senaryo adlarını ve Python girişlerini QEMU başlatmadan denetle."""
import argparse
from pathlib import Path
import re
import runpy
import subprocess
import sys
from unittest.mock import patch

Q = Path('tests/qemu')
D = Path('tests/drivers')


def oku(p):
    return p.read_text(encoding='utf-8')


def yukle(p):
    if not p.is_file():
        raise ValueError(f'Bilinmeyen QEMU senaryosu: {p}')
    try:
        with patch.object(sys, 'path', [str(p.parent), *sys.path]):
            return runpy.run_path(str(p))
    except ImportError as hata:
        raise ValueError(f'Senaryo yüklenemedi: {p} · {hata}') from hata


def secimler(betik):
    # Gerçek argparse seçeneklerini al, çalışma dizini yaratmadan dön.
    class Secim(Exception):
        pass

    def yakala(parser):
        nonlocal adlar
        adlar = next(a.choices for a in parser._actions if a.dest == 'senaryo')
        raise Secim

    adlar = None
    with patch.object(argparse.ArgumentParser, 'parse_args', yakala):
        try:
            yukle(Q/betik)['main']()
        except Secim:
            return set(adlar)
    raise ValueError(f'Senaryo seçenekleri okunamadı: {betik}')


def tarifler(metin):
    # Çok hedefli Dalga 42 tarifinde $@ her hedef için ayrı açılır.
    degisken = dict(re.findall(r'^(DALGA\d+_\w+)\s*[:?]?=\s*(.+)$', metin, re.M))
    for satir in metin.replace('\\\n', ' ').splitlines():
        if satir and satir[0] not in '\t #':
            hedefler = satir.split(':')[0].split()
        for m in re.finditer(r'bash tests/drivers/(?:ekran/)?dalga(27_x86|28_kabuk|29_x86|3[0-5]_x86|'
                             r'42_masaustu_harness|43_masaustu|43_surec|54)\.sh\s+([^;|]+)', satir):
            tur, arg = m.groups()
            if arg.startswith('$(subst _dalga42-,,$@)'):
                for ad in hedefler:
                    yield tur, ad.removeprefix('_dalga42-')
                continue
            arg = arg.replace('"', '')
            if arg.startswith('$$kapi'):
                arg = re.search(r'for kapi in (.+?);', satir)[1]
            arg = re.sub(r'\$\((DALGA\w+)\)', lambda m: degisken[m[1]], arg)
            if tur == '54':
                ad, *dalga = arg.split()
                yield (dalga or ['54'])[0], ad
            else:
                for ad in arg.split() if 'for kapi in ' in satir else arg.split()[:1]:
                    yield tur, ad
    for no, ad in re.findall(r'DALGA(3[0-4])_X86=([\w-]+)', metin):
        yield no+'_x86', ad


def denetle():
    # Doğrudan çağrılan betiğe başka kâhinin sys.path veya sys.modules
    # kalıntıları yardım edemez. -I dışarıdan gelen PYTHONPATH'i de siler.
    girdi = D/'disk/dalga41_guncel_qemu.py'
    subprocess.run([sys.executable, '-I', '-B', __file__, str(girdi)], check=True)
    sys.path[:0] = [str(Q), 'tools', str(D/'disk'), str(D/'ag'), str(D/'fs'), str(D/'uart'), str(D/'omur140'), 'tools/codex', 'tools/yuk', 'tools/kapi', 'tools/g6', 'tools/disk']
    dosyalar = {p for p in D.rglob('*.py') if 'gorunum139' in oku(p)
                and p.name != 'denetle.py' and '__main__' in oku(p)}
    dosyalar.update(p for p in Q.glob('dalga*.py') if '__main__' in oku(p))
    for p in sorted(dosyalar):
        yukle(p)
    izin = {'42_masaustu_harness': secimler('dalga42_masaustu_kahin.py') | {'saglamlik', 'kilavuz', 'ekran-goruntusu'},
            '43_masaustu': secimler('dalga43_masaustu.py') | {'oturum-d50', 'oturum-tercih-d50', 'tarayici', 'gorev'},
            '43_surec': secimler('dalga43_surec.py')}
    for no in ('27', '34', '35'):
        kod = oku(D/f'dalga{no}_x86.sh').split('case "$senaryo" in')[1].split('esac')[0]
        izin[no+'_x86'] = {ad for grup in re.findall(r'^ +([\w|-]+)\)', kod, re.M) for ad in grup.split('|')}
    mk = '\n'.join(oku(p) for p in sorted((D/'mk').glob('*.mk')))
    esler = set(tarifler(mk))
    if ('29_x86', 'ciz') not in esler or len(esler) < 100:
        raise ValueError('Eksik senaryo taraması')
    for tur, ad in sorted(esler):
        if tur == '29_x86':
            subprocess.run(['bash', str(D/'dalga29_x86.sh'), ad, '--denetle'], check=True)
        if tur in izin:
            if ad not in izin[tur]:
                raise ValueError(f'Bilinmeyen QEMU senaryosu: {tur} {ad}')
            if tur != '35_x86':
                continue
        ek = '' if tur.isdigit() else '_kahin'
        yol = Q/f'dalga{tur[:2]}_{ad}{ek}.py'
        if yol not in dosyalar:
            yukle(yol)
    print(f'SENARYO167 OK · {len(dosyalar)} betik, {len(esler)} senaryo')


if __name__ == '__main__':
    if len(sys.argv) == 2:
        sys.path.insert(0, str(Path(sys.argv[1]).parent))
        yukle(Path(sys.argv[1]))
    else:
        denetle()
