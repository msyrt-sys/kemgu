"""Kısa kapı: kuralların izi IR'da, olumsuz ikizlerinde yok; açık/kapalı/ASan rastgele eşlik; taban çıktısı."""
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
from rastgele import ADIM_IZ, KAPALI, RUNTIME, cc, hepsi, yaz

KORPUS = Path('test/cg_korpus/cg_lig680.kem')
IZ = {'serit': r'^  %sr\d+\.i = phi i32 ', 'secim': r'select i1 %\S+, i32 %\S+, i32 %\S+\n  store i32 ', 'kalan': r'^  %kl\d+\.0 = phi i64 ',
      'ilerle': r'icmp slt i64 \S+, 2147483\d{3}$', 'kopya': r'load <4 x i64>', 'uyum': r'call i64 @llvm\.cttz\.i64', 'adim': ADIM_IZ,
      'golge': r'icmp eq ptr', 'ikiuc': r'load i32, ptr \S+, !tbaa', 'ekle': r'call void @"?kdl\.eklk\S*\(ptr \S+ i64 \S+ [%{]', 'bas': r'\$bas\(ptr %rho, ptr %a0',
      'basiki': r'\$bas\([^)]*, ptr %\S+, i32 %\S+, ptr %\S+, i32 %\S+\)'}


def denetle(derleyici):
    p = sp.run([derleyici, '--llvm', KORPUS], capture_output=True, encoding='utf-8', timeout=60, check=True)
    say = 0
    for govde in re.findall(r'^define .*?^}', p.stdout, re.M | re.S):
        ad = re.search(r'@"?(?:\w+\.)?(evet|hayir)_([a-z]+)', govde.split('\n')[0])
        if ad:
            say += 1
            if bool(re.search(IZ[ad[2]], govde, re.M)) != (ad[1] == 'evet'):
                raise ValueError(('Kural izi', govde.split('\n')[0]))
    if say != 29:
        raise ValueError(('İşlev sayısı', say))
    with tempfile.TemporaryDirectory(dir='build', prefix='kapi680-') as td:
        d = Path(td)
        cikti = []
        for ek in ('', KAPALI):
            yaz(d/'k.kem', KORPUS.read_text(encoding='utf-8')+ek)
            yaz(d/'k.ll', sp.run([derleyici, '--llvm', d/'k.kem'], capture_output=True, encoding='utf-8', timeout=60, check=True).stdout)
            cc('-O2', d/'k.ll', RUNTIME, '-lm', '-o', d/'k')
            r = sp.run([d/'k'], capture_output=True, encoding='utf-8', timeout=10)
            cikti.append((r.returncode, r.stdout, r.stderr))
        if cikti[0] != cikti[1] or cikti[0][0] != 42 or cikti[0][1].count('\n') != 31:
            raise ValueError(cikti)
    print('29 işlevde kural izi, 31 değer eşit')
    hepsi(680, 2, derleyici)


if __name__ == '__main__':
    denetle(sys.argv[1] if len(sys.argv) > 1 else 'build/kemgu')
    print('Lig 680 geçti')
