"""İzlenen kaynakları değiştirmeden tabanı, yamaları ve geri alma tanıklarını denetle."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from ornekler import ORNEK, RED

YAMALAR = Path('docs/drivers/codex221_yamalar')
EK = '.exe' if os.name == 'nt' else ''
CG = Path('build/codegen' + EK)
RT = Path('build/kdl_runtime.o')
# Taban tanısı, derleme aşaması ya da doğru dönüş. Dizideki her öğe ayrı bir programdır.
ETKI = {
    '411': {'411': 'T001', '411f': 'T001', '411k': 'T001', '411v': 'T001'},
    '412': dict.fromkeys(('412', '412d', '412s', '412p'), 'IR'),
    '414': {},
    '415': {'415': 'E003'},
    '418': {'398': 'T013', '417d': 'T014', '417a': 'T014',
            **dict.fromkeys(('418', '418a', '418d', '418k', '418v', '418y', '419',
                             '419k', '420', '420a', '421'), 'T013'),
            '419b': 'T014', '421b': 'T014'},
    '422': {'422': 'IR', '422v': 'IR', '422b': 'T014'},
    '423': {'423': 'T014', '423b': 'T014', '423v': 'T014'},
    '427': {'427t': 'T001', '427p': 'P010', '427': '42', '427a': 'M001'},
    '520': {'520': 'ÜRETİM', '520s': 'ÜRETİM'},
    '524': {'524': 'T001'},
}
TANI = {'427t': 'T014', '427': 'T014', '427a': 'T014', '427p': 'P046'}
SABIT = dict.fromkeys(('398c', '400', '411h', '415v', '417', '420t', '427v', '523t',
                       '523bt', '523ct'), '42')
SABIT.update({'412r': 'G006', '420i': 'T043', '424': 'G006', '523': 'T014',
              '523b': 'T014', '523c': 'T020', '524l': 'L001'})
RET = {'398': 'T013', '411': 'T001', '411f': 'T001', '411k': 'T001',
       '412': 'T001', '412d': 'T001', '412s': 'T001', '415': 'E003', '417d': 'T013',
       '418': 'T013', '419': 'T013', '419b': 'T001', '419k': 'T013', '420': 'T013',
       '421': 'T013', '421b': 'T013', '422': 'T001', '422b': 'T013', '423': 'T014',
       '423b': 'T014', '423h': 'T013', '520': 'T010', '520m': 'T001',
       '524': 'T001', '524v': 'T020'}


def kos(*komut, kod=0, sure=60, cikti=sp.PIPE):
    c = sp.run(komut, stdout=cikti, stderr=sp.PIPE, timeout=sure)
    if c.returncode != kod:
        raise RuntimeError(f'{komut} → {c.returncode} (beklenen {kod})\n'
                           + ((c.stdout or b'') + c.stderr).decode('utf-8', 'replace')[-1600:])
    return c


def sinama(kok, cg, ad, metin, bek):
    dosya = kok / (ad + '.kem')
    dosya.write_text(metin, encoding='utf-8', newline='')
    if bek not in ('IR', 'ÜRETİM', '42'):
        c = kos(cg, '--check', dosya, kod=1)
        tanilar = kos(cg, '--checkdump', dosya).stdout.decode().splitlines()
        kodlar = [s.split('\t')[0] for s in tanilar]
        if bek not in kodlar or (ad in TANI and bek == TANI[ad] and
                                (kodlar[0] != bek or 'T001' in kodlar)):
            raise RuntimeError(f'{ad} {bek} bekleniyordu, gelen {tanilar} {c.stderr!r}')
        return
    kos(cg, '--check', dosya)
    ll = dosya.with_suffix('.ll')
    with ll.open('wb') as f:
        c = kos(cg, '--llvm', dosya, kod=int(bek == 'ÜRETİM'), cikti=f)
    if bek == 'ÜRETİM':
        if b'gosterdigi tip bilinmiyor' not in c.stderr:
            raise RuntimeError(c.stderr)
        return
    if bek == 'IR':
        c = kos('clang', '-c', ll, '-o', ll.with_suffix('.o'), kod=1)
        if not any(d in c.stderr for d in (b'invalid indices', b'defined with type')):
            raise RuntimeError(c.stderr)
        return
    exe = kok / (ad + EK)
    exe.unlink(missing_ok=True)
    kos('clang', ll, RT, '-o', exe)
    kos(exe, kod=42, sure=5)


def uretken(kok, arac, yamali):
    c = kos(sys.executable, '-B', '-X', 'utf8', arac / 'uretken.py', '--karma', '--red',
            '--tohum', '1667', '--adet', '1', '--demet', '1', '--is', '1',
            '--derleyici', CG, '--runtime', RT, '--cikti', kok / 'uretken', kod=0 if yamali else 1)
    iz = b'0 kusurlu' if yamali else b'KABUL'
    if iz not in c.stdout + c.stderr:
        raise RuntimeError(c.stdout + c.stderr)


def derle(kok, secim):
    kaynak = 'selfhost/codegen.kem'
    (kok / 'selfhost').mkdir()
    for yol in (kaynak, 'selfhost/konak.kem'):
        shutil.copyfile(yol, kok / yol)
    arac = Path('tools/derleme')
    if '414' in secim:
        (kok / arac).mkdir(parents=True)
        for dosya in arac.glob('*.py'):
            shutil.copyfile(dosya, kok / arac / dosya.name)
        uretken(kok, arac, False)
    for no in secim:
        yama = YAMALAR / f'G{no}.patch'
        hedef = str(arac / 'uretken_karma.py').replace(os.sep, '/') if no == '414' else kaynak
        if kos('git', 'apply', '--numstat', yama).stdout.decode().split('\t')[2:] != [hedef + '\n']:
            raise RuntimeError(f'Beklenmeyen yama hedefi {yama}')
        kos('git', 'apply', '--directory=' + kok.as_posix(), yama)
    if '414' in secim:
        uretken(kok, kok / arac, True)
    if set(secim) == {'414'}:
        return CG
    ll = kok / 'derleyici.ll'
    with ll.open('wb') as f:
        kos(CG, '--llvm', '--tahliye', kok / kaynak, cikti=f, sure=180)
    exe = kok / ('derleyici' + EK)
    kos('clang', '-O0', ll, RT, '-o', exe, sure=120)
    return exe


def denetle(kok, secim):
    ilk = {ad: kod for no in secim for ad, kod in ETKI[no].items()}
    if set(secim) == set(ETKI):
        if set(ORNEK) != set(ilk) | set(SABIT) or set(RED) != set(RET):
            raise RuntimeError('Beklentisiz örnek var')
    for ad, bek in ilk.items():
        sinama(kok, CG, ad, ORNEK[ad], bek)
    cg = derle(kok, secim)
    for ad in ilk:
        sinama(kok, cg, ad, ORNEK[ad], TANI.get(ad, '42'))
    for ad, bek in SABIT.items():
        sinama(kok, cg, ad, ORNEK[ad], bek)
    ret = RET.copy()
    if '418' not in secim:
        ret.update({'417d': 'T001', '421b': 'T001'})
    if '520' not in secim:
        del ret['520m']  # Tabanda yanlış kabul, G520 ile T001
    for ad, bek in ret.items():
        sinama(kok, cg, 'red' + ad, RED[ad], bek)
    print(f'YAMA221 OK · {len(secim)} yama, {len(ilk)} değişim, {len(SABIT)} sabit, '
          f'{len(ret)} ret, G414={"1667" if "414" in secim else "seçilmedi"}')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--tek', choices=ETKI)
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='yama221-') as dizin:
        denetle(Path(dizin).resolve().relative_to(Path.cwd()),
                [a.tek] if a.tek else list(ETKI))
