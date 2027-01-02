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
    '414': {},
    '415': {'415': 'E003'},
    '418': {'398': 'T013', '417d': 'T014', '417a': 'T014',
            **dict.fromkeys(('418', '418a', '418d', '418k', '418v', '418y', '419',
                             '419k', '420', '420a', '421'), 'T013'),
            '419b': 'T014', '421b': 'T014'},
    '420': dict.fromkeys(('420i', '420n', '420c', '420g'), 'T043'),
    '422': {'422': 'IR', '422v': 'IR', '422b': 'T014'},
    '423-sonuc': dict.fromkeys(('423', '423v', '423r', '423h', '423t'), 'T014'),
    '423': {'423b': 'T014', '423i': 'T014'},
    '427': {'427t': 'T001', '427p': 'P010', '427': '42', '427a': 'M001'},
    '520': {'520': 'ÜRETİM', '520s': 'ÜRETİM'},
    '523': dict.fromkeys(('523', '523b', '523v', '523r', '523d', '523y'), 'T014'),
    '524': {'524': 'T001'},
}
TANI = {'427t': 'T014', '427': 'T014', '427a': 'T014', '427p': 'P046'}
SABIT = dict.fromkeys(('398c', '400', '411h', '415v', '417', '418p', '420t', '420r', '427v', '523t',
                       '523bt', '523ct', '400o', '420t2', '424a', '524a',
                       # G412 D-1746 ile kapandı, yaması kaldırıldı.
                       '412', '412d', '412s', '412p'), '42')
SABIT.update({'412r': 'G006', '420m': 'T043', '424': 'G006', '523c': 'T020', '524l': 'L001', '427z': 'T001'})
RET = {'398': 'T013', '411': 'T001', '411f': 'T001', '411k': 'T001',
       '412': 'T001', '412d': 'T001', '412s': 'T001', '415': 'E003', '417d': 'T013',
       '418': 'T013', '419': 'T013', '419b': 'T001', '419k': 'T013', '420': 'T013',
       '421': 'T013', '421b': 'T013', '422': 'T001', '422b': 'T013', '423': 'T014',
       '423b': 'T014', '423h': 'T013', '520': 'T010', '520m': 'T001',
       '420i': 'T043', '420n': 'T013', '523': 'T014', '523b': 'T014', '523c': 'T014',
       '523n': 'T014', '523u': 'T014', '523h': 'T020', '524': 'T001', '524v': 'T020'}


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
        kos(sys.executable, '-B', '-X', 'utf8', Path(__file__).with_name('tohum.py'), kok / arac, kok, CG)
        kos(sys.executable, '-B', '-X', 'utf8', kok / arac / 'uretken.py', '--karma',
            '--tohum', '1667', '--adet', '1', '--demet', '1', '--is', '1',
            '--derleyici', CG, '--runtime', RT, '--cikti', kok / 'gecerli')
    if set(secim) == {'414'}:
        return CG
    ll = kok / 'derleyici.ll'
    with ll.open('wb') as f:
        kos(CG, '--llvm', '--tahliye', kok / kaynak, cikti=f, sure=180)
    exe = kok / ('derleyici' + EK)
    kos('clang', '-O0', ll, RT, '-o', exe, sure=120)
    return exe


def karsilastir(cg):
    yollar = kos('git', 'ls-files', '-z', '--', '*.kem').stdout.decode('utf-8').split('\0')[:-1]
    if not yollar:
        raise RuntimeError('Taranacak kaynak yok')
    kabul = fark = 0
    for yol in yollar:
        kodlar = []
        for derleyici in (CG, cg):
            c = sp.run([derleyici, '--check', yol], stdout=sp.DEVNULL, stderr=sp.DEVNULL, timeout=180)
            if c.returncode not in (0, 1):
                raise RuntimeError(f'{derleyici} {yol} → {c.returncode}')
            kodlar.append(c.returncode)
        kabul += kodlar[0] == 0
        if kodlar[0] != kodlar[1]:
            print(f'{yol} {kodlar[0]} → {kodlar[1]}')
            fark += 1
    print(f'Taban {kabul} kabul, {len(yollar) - kabul} ret, {fark} fark')
    if fark:
        raise RuntimeError('Kabul/ret farkları incelenmeli')


def denetle(kok, secim, tara=False):
    ilk = {ad: kod for no in secim for ad, kod in ETKI[no].items()}
    if set(secim) == set(ETKI):
        if {p.stem for p in YAMALAR.glob('*.patch')} != {'G' + n for n in ETKI}:
            raise RuntimeError('Yama listesi ile dosyalar ayrıştı')
        if set(ORNEK) != set(ilk) | set(SABIT) or set(RED) != set(RET):
            raise RuntimeError('Beklentisiz örnek var')
    for ad, bek in ilk.items():
        sinama(kok, CG, ad, ORNEK[ad], bek)
    for ad, bek in SABIT.items():
        sinama(kok, CG, ad, ORNEK[ad], bek)
    cg = derle(kok, secim)
    if tara:
        karsilastir(cg)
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
    for no in reversed(secim):
        kos('git', 'apply', '--reverse', '--directory=' + kok.as_posix(), YAMALAR / f'G{no}.patch')
    yollar = [Path('selfhost/codegen.kem')]
    if '414' in secim:
        yollar.append(Path('tools/derleme/uretken_karma.py'))
    for yol in yollar:
        if (kok / yol).read_bytes() != yol.read_bytes():
            raise RuntimeError(f'Geri alma sonrasında fark var {yol}')
    print(f'YAMA221 OK · {len(secim)} yama, {len(ilk)} değişim, {len(SABIT)} sabit, '
          f'{len(ret)} ret, G414={"1667" if "414" in secim else "seçilmedi"}')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument('--tek', choices=ETKI)
    g.add_argument('--temel', action='store_true', help='Eski T014 beklentisini değiştiren G423-sonuc hariç')
    p.add_argument('--tara', action='store_true', help='İzlenen tüm .kem dosyalarını iki derleyiciyle karşılaştır')
    a = p.parse_args()
    secim = [a.tek] if a.tek else list(ETKI)
    if a.temel:
        secim.remove('423-sonuc')
    with TemporaryDirectory(dir='build', prefix='yama221-') as dizin:
        denetle(Path(dizin).resolve().relative_to(Path.cwd()), secim, a.tara)
