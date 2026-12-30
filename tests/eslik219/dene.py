"""Dörtlü eşlik. Süreç çıktısının tamamını ve her programın sayısal sonucunu sına."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import resource
import signal
import subprocess as sp
import sys

from uretec import KAPALI, birim

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'lig211'))
from eslik import ASAN, aracla
from lig import CLANG, RUNTIME, yaz

KIPLER = {'kapali': ['-O1'], 'uc': ['-O3'], 'sifir': ['-O0'], 'asan': ASAN}


def cc(*args):
    p = sp.run([*CLANG, *args], capture_output=True, timeout=120)
    if p.returncode:
        raise ValueError(p.stderr.decode()[:2000])


def llvm(d, kaynak, hedef=()):
    yol = d/'p.kem'
    yaz(yol, kaynak)
    p = sp.run(['build/kemgu', '--llvm', '--tahliye', *hedef, yol],
               capture_output=True, encoding='utf-8', timeout=60)
    if p.returncode or not p.stdout.startswith('target triple'):
        raise ValueError((p.returncode, p.stderr[:1000]))
    return p.stdout


def tablo(ps):
    adlar = [f'ornek{p.no}' for p in ps]
    return ('#include "kosucu.c"\nextern Is ' + ','.join(adlar) + ';\n'
            + 'Is *const isler[] = {' + ','.join(adlar) + '};\n'
            + f'const int adet = {sum(not p.panik for p in ps)};\n')


class Fark(ValueError):
    """Yeniden çalıştırma için program numarası ve bozuk kip."""


def calistir(exe, ps):
    ortam = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:handle_abort=0', KEMGU_TAHLIYE_ESIK='0')
    sonuc = []
    for i in [None] + [j for j, p in enumerate(ps) if p.panik]:
        cmd = [exe] if i is None else [exe, str(i)]
        p = sp.run(cmd, capture_output=True, timeout=10, env=ortam)
        sonuc.append((p.returncode, p.stdout, p.stderr))
    return sonuc


def derle(d, kip, ps):
    rt = d/'rt.o' if kip == 'asan' else RUNTIME
    ll = d/('kapali.ll' if kip == 'kapali' else 'acik.ll')
    exe = d/kip
    cc(*KIPLER[kip], aracla(ll) if kip == 'asan' else ll, '-Iruntime', '-I', KOK,
       d/'tablo.c', rt, '-lm', '-o', exe)
    return calistir(exe, ps)


def hazirla(d):
    # panik182.sh: Linux borusunda 0 da döküm yardımcısını başlatır.
    _, ust = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (1 if ust else 0, ust))
    cc(*ASAN, '-c', 'runtime/kdl_runtime.c', '-o', d/'rt.o')


def karsilastir(ps, sonuclar):
    baz = sonuclar['kapali']
    for kip, cikti in sonuclar.items():
        if cikti != baz:
            for i, (x, y) in enumerate(zip(baz[0][1].splitlines(), cikti[0][1].splitlines())):
                if x != y:
                    raise Fark((ps[i].no, kip, x, y))
            for q, x, y in zip((q for q in ps if q.panik), baz[1:], cikti[1:]):
                if x != y:
                    raise Fark((q.no, kip, x, y))
            # Satır tamponlu koşucu sayesinde ilk tamamlanmamış çağrı bilinir.
            sira = min(len(baz[0][1].splitlines()), len(cikti[0][1].splitlines()))
            if sira < sum(not q.panik for q in ps):
                raise Fark((ps[sira].no, kip, baz[0], cikti[0]))
            raise ValueError(('Süreç çıktısı', kip, baz, cikti))
    if baz[0][0] or baz[0][2] or len(baz[0][1].splitlines()) != sum(not p.panik for p in ps):
        raise ValueError(('Ortak koşum hatası', baz[0]))
    for q, (rc, _, hata) in zip((q for q in ps if q.panik), baz[1:], strict=True):
        if rc != -signal.SIGABRT or not hata.startswith(b'PANIK: '):
            raise ValueError(('Panik bekleniyordu', q.no, rc, hata))
    for i, satir in enumerate(baz[0][1].splitlines()):
        no, deger, *dizi = map(int, satir.split())
        p = ps[i]
        if no != i or len(dizi) != 9 or (p.bek is not None and p.bek != deger):
            raise ValueError((p.no, p.bek, satir, p.govde))


def dene(d, ps):
    ps = sorted(ps, key=lambda p: p.panik)
    kod = birim(ps)
    yaz(d/'tablo.c', tablo(ps))
    acik, kapali = llvm(d, kod), llvm(d, kod + KAPALI)
    yaz(d/'acik.ll', acik)
    yaz(d/'kapali.ll', kapali)
    with ThreadPoolExecutor(2) as havuz:
        cikti = dict(zip(KIPLER, havuz.map(lambda kip: derle(d, kip, ps), KIPLER)))
    try:
        karsilastir(ps, cikti)
    except Fark as hata:
        from kucult import kaydet
        no, kip, *_ = hata.args[0]
        kaydet(d, ps, no, kip)
        raise
    return acik, kapali
