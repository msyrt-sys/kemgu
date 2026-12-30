"""H0 için karşılaştırmalı ölçüm. Her derlemede temiz, özel çalışma dizini."""
import csv
import os
import platform
import re
import subprocess
from pathlib import Path

from kahin import beklenen

KOK = Path(__file__).resolve().parents[2]
IS = KOK / 'tests/hiz172'
RT = KOK / 'build/kdl_runtime.o'
KEM = KOK / 'build/kemgu'
# Döngü hizası iki tarafta da sabit: yoksa aynı makine kodu yalnız yerleşimden %20 oynuyor.
CC = ['clang', '-O2', '-falign-loops=64', '-Wall', '-Werror', '-Wno-override-module']
# x86'da işlevin 64 baytlık satırdaki yeri `tarama`yı tek başına 1,05 → 1,45 kat yapıyordu: üç ikili de hizalı kurulur.
if platform.machine() in ('x86_64', 'AMD64'):
    CC += ['-mllvm', '-align-all-functions=6']
KIP = ('c', 'g', 'k')
TOHUM = 24


def oku(p):
    return p.read_text(encoding='utf-8')


def tablo(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def isler():
    satir = tablo(IS / 'isler.tsv')
    d = {r['iş']: (int(r['n']), int(r['küçük'])) for r in satir}
    c = {p.stem for p in IS.glob('*.c')}
    k = {p.name.removesuffix('.kem.in') for p in IS.glob('*.kem.in')} - {'ana'}
    if len(d) != len(satir) or len(d) < 22 or set(d) != c or c != k:
        raise ValueError('Eksik veya yinelenen iş çifti')
    return d


def sabitle():
    def hiz(i):
        cpu = Path(f'/sys/devices/system/cpu/cpu{i}')
        for dosya in ['cpufreq/cpuinfo_max_freq', 'cpu_capacity']:
            if (cpu / dosya).exists():
                return int(oku(cpu / dosya))
        return 0

    aday = os.sched_getaffinity(0)
    hizlar = {i: hiz(i) for i in aday}
    en = max(hizlar.values())
    uygun = sorted(i for i in aday if hizlar[i] == en)
    cpu = uygun[os.getpid() % len(uygun)]
    os.sched_setaffinity(0, {cpu})
    print(f'CPU {cpu}, en yüksek hız sınıfı {en}, {len(uygun)} eş çekirdek', flush=True)


def komut(*args, **kw):
    return subprocess.run(args, check=True, timeout=90, cwd=KOK, **kw)


def hazirla(w):
    sabitle()
    (w / 'veri.txt').write_bytes(bytes(32 + i % 95 for i in range(8192)))
    komut(*CC, KOK / 'tools/hiz/sayac.c', '-o', w / 'sayac')


def bagla(ll, hedef, *ek):
    komut(*CC, ll, RT, *ek, '-lm', '-pthread', '-o', hedef)


def kem_derle(w, ad, kaynak):
    p = w / (ad + '.kem')
    p.write_text(kaynak, encoding='utf-8', newline='')
    komut(KEM, '--check', p, stdout=subprocess.DEVNULL)
    ll = p.with_suffix('.ll')
    with ll.open('wb') as f:
        komut(KEM, '--llvm', p, stdout=f)
    bagla(ll, w / (ad + '-k'))


def derle(w, ad):
    kem_derle(w, ad, oku(IS / (ad + '.kem.in')) + oku(IS / 'ana.kem.in'))
    for kip, ek in [('c', []), ('g', ['-fwrapv', '-DDENETLE'])]:
        komut(*CC, *ek, IS / (ad + '.c'), '-pthread', '-o', w / (ad + '-' + kip))


def kos(w, ad, kip, n, t=TOHUM):
    p = w / f'{ad}-{kip}'
    r = subprocess.run([w / 'sayac', p, str(n), str(t)], cwd=w, capture_output=True,
                       timeout=45, check=True)
    if not re.fullmatch(rb'-?[0-9]+\n', r.stdout):
        raise ValueError((ad, kip, r.stdout, r.stderr))
    us, sistem, rss = map(int, r.stderr.split())
    return r.stdout, us, sistem, rss, p.stat().st_size


def dogrula(w, ad, kucuk, kipler=KIP):
    sonuclar = set()
    for t in (11, TOHUM):
        ciktilar = {k: kos(w, ad, k, kucuk, t)[0] for k in kipler}
        if len(set(ciktilar.values())) != 1:
            raise ValueError((ad, t, ciktilar))
        v = int(next(iter(ciktilar.values())))
        if v != beklenen(ad, kucuk, t):
            raise ValueError(f'{ad} bağımsız kâhinle uyuşmadı, tohum {t}')
        sonuclar.add(v)
    if len(sonuclar) != 2:
        raise ValueError(f'{ad} girdiye duyarsız')
    for k in kipler:
        r = subprocess.run([w / f'{ad}-{k}', '0', '24'], cwd=w, capture_output=True, timeout=5)
        if r.returncode != 2 or r.stdout:
            raise ValueError(f'{ad}-{k} geçersiz boyutu reddetmedi')


def olc(w, ad, n, tekrar=3, kipler=KIP):
    """Aynı işin üç biçimini dönüşümlü ölç. Bütün örneklerin çıktısı aynı olmalı."""
    ornekler = {k: [] for k in kipler}
    cikti = None
    for i in range(tekrar):
        j = i % len(kipler)
        for k in kipler[j:] + kipler[:j]:
            sonuc, *degerler = kos(w, ad, k, n)
            if cikti is not None and sonuc != cikti:
                raise ValueError((ad, n, k, sonuc, cikti))
            cikti = sonuc
            ornekler[k].append(degerler)
    return {'iş': ad, 'n': n, 'çıktı': int(cikti), 'örnekler': ornekler}


def sure(satir, k):
    return min(x[0] for x in satir['örnekler'][k])


def oranlar(satir):
    return [sure(satir, 'k') / sure(satir, k) for k in ('c', 'g')]


def satir_yaz(s):
    print(s['iş'], *[f'{sure(s,k)/1000:.3f}' for k in s['örnekler']],
          *[f'{r:.4f}×' for r in oranlar(s)], flush=True)
