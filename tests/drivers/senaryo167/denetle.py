"""Make senaryo adlarını ve Python girişlerini QEMU başlatmadan denetle."""
import argparse
import ast
from pathlib import Path
import re
import runpy
import subprocess
import sys
from unittest.mock import patch

Q = Path('tests/qemu')
D = Path('tests/drivers')
# Anahtar, komutu taşıyan kabuk betiğidir. case dalları ve varsayılan
# adlar doğrudan bu dosyalardan okunur.
KABUK = ('dalga24_kabuk_harness', 'fs/dalga24_depolama_harness', 'dalga25_kapi',
         'dalga28_ext2', 'ekran/dalga43_arm', 'uart/dalga44_donanim',
         'fs/dalga46_esp', 'fs/dalga47_x86', 'fs/dalga51_yuva')


def kabuk(p):
    kod = oku(D/(p+'.sh'))
    adlar = {ad for grup in re.findall(r'^ +([\w|-]+)\)', kod, re.M) for ad in grup.split('|')}
    adlar.update(re.findall(r'"\$(?:kip|senaryo)" == ([\w-]+)', kod))
    varsayilan = re.search(r'\$\{1:-([\w-]+)\}', kod)
    if varsayilan:
        adlar.add(varsayilan[1])
    if p == 'dalga28_ext2':
        adlar.add('dizin')
    return adlar


def oku(p):
    return p.read_text(encoding='utf-8')


def yukle(p):
    if not p.is_file():
        raise ValueError(f'Bilinmeyen QEMU senaryosu: {p}')
    try:
        with patch.object(sys, 'path', [str(p.parent), *sys.path]):
            if '__main__' in oku(p):
                return runpy.run_path(str(p))
            # Eski doğrudan girişler (ör. Dalga 46) yüklenir yüklenmez
            # konuk açar. Bütün dosyayı derle, yalnız içe aktarmaları yürüt.
            agac = ast.parse(oku(p), filename=str(p))
            compile(agac, str(p), 'exec')
            agac.body = [a for a in agac.body if isinstance(a, (ast.Import, ast.ImportFrom))]
            exec(compile(agac, str(p), 'exec'), {})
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
    betikler = '|'.join(map(re.escape, KABUK))
    for satir in metin.replace('\\\n', ' ').splitlines():
        if satir and satir[0] not in '\t #':
            hedefler = satir.split(':')[0].split()
        for m in re.finditer(r'bash tests/drivers/('+betikler+r')\.sh(?:\s+([^;|\s]+))?', satir):
            betik, ad = m.groups()
            if ad is None:
                ad = re.search(r'\$\{1:-([\w-]+)\}', oku(D/(betik+'.sh')))[1]
            ad = re.sub(r'\$\((DALGA\w+)\)', lambda t: degisken[t[1]], ad.strip('"'))
            yield betik, ad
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
            dongu = re.fullmatch(r'\$\$(\w+)', arg.strip())
            if dongu:
                # Kabuk döngüsündeki her senaryoyu ayrı say.
                liste = re.search(rf'for {dongu[1]} in (.+?);', satir)[1]
                liste = re.sub(r'\$\((DALGA\w+)\)', lambda m: degisken[m[1]], liste)
                for ad in liste.split():
                    yield tur, ad
                continue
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
    for girdi in ('disk/dalga41_guncel_qemu.py', 'ses/dalga44_masa_ses_qemu.py'):
        subprocess.run([sys.executable, '-IB', '-X', 'utf8', __file__, str(D/girdi)], check=True)
    sys.path[:0] = [str(Q), 'tools', 'tools/codex', 'tools/yuk', 'tools/kapi',
                    'tools/g6', 'tools/disk', 'tools/donanim']
    sys.path[:0] = [str(D/ad) for ad in ('disk', 'ag', 'fs', 'uart', 'omur140', 'ses')]
    dosyalar = {p for p in D.rglob('*.py') if p.name != 'denetle.py' and '__main__' in oku(p)
                and ('gorunum139' in oku(p) or p.name.startswith('dalga') or 'qemu' in p.name)}
    for betik in KABUK:
        kod = oku(D/(betik+'.sh'))
        dosyalar.update(map(Path, re.findall(r'(tests/(?:drivers|qemu)/[\w/-]+\.py)\b', kod)))
    dosyalar.update(Q/f'dalga46_{ad}.py' for ad in kabuk('fs/dalga46_esp'))
    dosyalar.update(p for p in Q.glob('dalga*.py') if '__main__' in oku(p))
    for p in sorted(dosyalar):
        yukle(p)
    izin = {'42_masaustu_harness': secimler('dalga42_masaustu_kahin.py') | {'saglamlik', 'kilavuz', 'ekran-goruntusu'},
            '43_masaustu': secimler('dalga43_masaustu.py') | {'oturum-d50', 'oturum-tercih-d50', 'tarayici', 'gorev'},
            '43_surec': secimler('dalga43_surec.py')}
    izin.update((p, kabuk(p)) for p in KABUK)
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
