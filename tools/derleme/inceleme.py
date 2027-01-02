"""Bağımsız inceleme programları (H3): her tur kendi klasöründe, beklenen `test/inceleme/beklenen.tsv`de.

Satır: `dosya<TAB>sınıf<TAB>beklenen<TAB>not`. Beklenen, programın amacından elle çıkarılır, derleyici çıktısından kopyalanmaz.
  ret    `KOD:satır,..`  bu tanıların hepsi çıkmalı (fazlası serbest)
  kabul  çıkış kodu      ASan altında koşar, kod tutmalı (`panik`: çalışma zamanı paniğiyle durmalı)
  uret   ileti parçası   denetim kabul eder, üretim bu iletiyle reddeder
  acik   `ret KOD:satır` / `kabul N`   bilinen kusur: beklenen BUGÜN tutmaz. Tutarsa kapı kırmızı olur, satır asıl sınıfına taşınır
  parca  -               başka programın modülü
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import sinirli

KOK = Path('test/inceleme')


def kos(k, **a):
    return subprocess.run([str(x) for x in k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300, **a)


def metin(r):
    return r.stdout.decode('utf-8', 'replace')


def oku():
    satirlar = []
    for i, s in enumerate((KOK/'beklenen.tsv').read_text(encoding='utf-8').splitlines(), 1):
        if s and not s.startswith('#'):
            a = s.split('\t')
            if len(a) != 4 or a[1] not in ('ret', 'kabul', 'uret', 'acik', 'parca'):
                sys.exit(f'beklenen.tsv:{i}: bozuk satır')
            satirlar.append(a)
    var = {p.relative_to(KOK).as_posix() for p in Path().glob('test/inceleme/*/*.kem')}
    ad = [a[0] for a in satirlar]
    if var != set(ad) or len(ad) != len(set(ad)):
        sys.exit(f'beklenen.tsv ile klasör ayrı: {sorted(var ^ set(ad))} yinelenen: {[k for k, n in Counter(ad).items() if n > 1]}')
    return satirlar


class Kapi:
    def __init__(self, a, is_yeri):
        self.derleyici = Path(a.derleyici).resolve()
        self.cc = a.cc
        self.w = is_yeri
        self.on = ['setarch', '-R'] if shutil.which('setarch') else []
        self.rt = []
        for ad in ('kdl_runtime', 'kdl_runtime_mmio'):
            o = is_yeri/(ad+'.o')
            r = kos([a.cc, '-w', '-fsanitize=address', '-c', f'runtime/{ad}.c', '-o', o])
            if r.returncode:
                sys.exit('çalışma zamanı derlenemedi\n'+metin(r))
            self.rt.append(o)

    def cagir(self, kip, dosya, **a):
        """Kendi klasöründe derler; `stdlib::` kullanan program kökten derlenir."""
        yol = KOK/dosya
        kok = 'stdlib::' in yol.read_text(encoding='utf-8')
        return subprocess.run([str(self.derleyici), kip, str(yol) if kok else yol.name], cwd=None if kok else yol.parent,
                              timeout=300, **a)

    def dene(self, dosya, sinif, bek):
        """Beklenen tutuyorsa boş dizgi, tutmuyorsa neden."""
        r = self.cagir('--check', dosya, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        o = metin(r)
        if r.returncode not in (0, 1):
            return f'denetleyici rc={r.returncode}'
        tani = {f'{k}:{s}' for k, s in re.findall(r'hata\[([A-Z]+\d+)\][^\n]*\n\s*--> [^\n]*?:(\d+):\d+', o)}
        if sinif == 'ret':
            eksik = set(bek.split(',')) - tani
            return f'eksik {sorted(eksik)}, çıkan {sorted(tani)}' if eksik or not r.returncode else ''
        if r.returncode:
            return f'reddedildi {sorted(tani)}'
        taban = self.w/dosya.replace('/', '_')
        with open(f'{taban}.ll', 'wb') as f:
            u = self.cagir('--llvm', dosya, stdout=f, stderr=subprocess.PIPE)
        if sinif == 'uret':
            return '' if u.returncode and bek in u.stderr.decode('utf-8', 'replace') else f'üretim rc={u.returncode}'
        if u.returncode:
            return 'üretim reddi: '+u.stderr.decode('utf-8', 'replace')[:160]
        c = kos([self.cc, '-w', '-fsanitize=address', f'{taban}.ll', *self.rt, '-lm', '-lpthread', '-o', f'{taban}.exe'])
        if c.returncode:
            return 'IR derlenmedi: '+metin(c)[:200]
        k = sinirli.kos([*self.on, f'{taban}.exe'], sure=60, asan=True)
        if bek == 'panik':   # çıkış kodu platforma göre 134, -6, 127
            return '' if k.kod and 'PANIK' in str(k.hata) else f'panik yok, çıkış {k.kod}'
        return '' if k.kod == int(bek) else f'çıkış {k.kod} {k.durum}, beklenen {bek}: {str(k.hata)[-200:]}'

    def satir(self, a):
        dosya, sinif, bek, _ = a
        if sinif == 'parca':
            return ''
        if sinif != 'acik':
            return self.dene(dosya, sinif, bek)
        ic, bek = bek.split(' ', 1)
        return '' if self.dene(dosya, ic, bek) else f'artık geçiyor: satırı `{ic}` sınıfına taşı'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--derleyici', required=True)
    p.add_argument('--cc', default='clang')
    p.add_argument('--is', type=int, default=4, dest='isci')
    p.add_argument('--tur', help='yalnız bu klasör')
    a = p.parse_args()
    if os.name == 'nt':
        print('ATLANDI (Windows: iki yüz ASan bağlaması): inceleme; aynı tablo Linux ve ARM64 takımında ölçülür')
        return 0
    os.environ['ASAN_OPTIONS'] = 'detect_leaks=0'
    satirlar = [s for s in oku() if not a.tur or s[0].startswith(a.tur+'/')]
    with tempfile.TemporaryDirectory(dir='build', prefix='inceleme-') as w, ThreadPoolExecutor(a.isci) as ex:
        kapi = Kapi(a, Path(w).resolve())
        kirmizi = 0
        for s, neden in zip(satirlar, ex.map(kapi.satir, satirlar)):
            if neden:
                kirmizi += 1
                print(f'✗ {s[0]} ({s[1]} {s[2]}): {neden}')
    say = Counter(s[1] for s in satirlar)
    ozet = ', '.join(f'{k} {say[k]}' for k in ('ret', 'kabul', 'uret', 'acik', 'parca'))
    print(f'=== inceleme: {len(satirlar)-kirmizi}/{len(satirlar)} ({ozet}) ===')
    return 1 if kirmizi or not say['ret'] or not say['kabul'] else 0


if __name__ == '__main__':
    sys.exit(main())
