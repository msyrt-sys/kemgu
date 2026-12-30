"""Rastgele program eşliği: kural açık/kapalı, -O1/-O3/ASan, tahliye eşiği 0. Kullanım: rastgele.py [ilk] [adet] [derleyici]"""
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'lig211'))
from eslik import ASAN, aracla
from lig import CLANG, RUNTIME, yaz
from uretec import KAPALI, program, tablo

KOK = Path(__file__).resolve().parent
ADET = 12
ADIM_IZ = r' = load (i32|i64), ptr \S+\n  \S+ = zext i1 \S+ to \1\n  \S+ = (?:add|sub) \1 '
TURLER = ('elle', 'serit', 'yazma', 'kalan', 'ilerle', 'kopya', 'uyum', 'adim', 'golge', 'ikiuc', 'ekle', 'bas')


def ir_uret(derleyici, f):
    p = sp.run([derleyici, '--llvm', *(['--tahliye'] if TAHLIYE else []), f], capture_output=True, encoding='utf-8', timeout=60)
    return p.stdout if p.returncode == 0 and p.stdout.startswith('target triple') else None


TAHLIYE = True


def cc(*a):
    p = sp.run([*CLANG, '-w', *a], capture_output=True, encoding='utf-8', timeout=300)
    if p.returncode:
        raise ValueError((a, p.stderr[:2000]))


def kosum(exe, tur):
    # Aynı süreçte bozulan bellek sonraki satırları da değiştirir: çıktı bütünüyle karşılaştırılır.
    p = sp.run([exe, str(tur)], capture_output=True, encoding='utf-8', timeout=120,
               env=dict(os.environ, KEMGU_TAHLIYE_ESIK='0', ASAN_OPTIONS='detect_leaks=0:handle_abort=0'))
    return p.returncode, p.stdout, p.stderr


def dene(d, tohum, tur, derleyici, rt, kosucu, asan=True):
    kod = program(tohum, tur, ADET)
    f = d/'p.kem'
    ll = []
    for ek in ('', KAPALI):
        yaz(f, kod+ek)
        ir = ir_uret(derleyici, f)
        if ir is None:
            return None
        ll.append(ir)
    ates = {'elle': ll[0].count(' = phi i32 ['), 'serit': ll[0].count(' = phi i32 [')-ll[1].count(' = phi i32 ['), 'yazma': ll[0].count(', !tbaa') - ll[1].count(', !tbaa'),
            'kalan': ll[0].count('.y = phi') + ll[0].count('.0 = phi i64'),
            'ilerle': len(re.findall(r'icmp slt i64 \S+, 2147[34]\d{5}$', ll[0], re.M)),
            'uyum': ll[0].count('call i64 @llvm.cttz.i64'), 'adim': len(re.findall(ADIM_IZ, ll[0])),
            'golge': ll[0].count('icmp eq ptr') - ll[1].count('icmp eq ptr'), 'ikiuc': ll[0].count(', !tbaa') - ll[1].count(', !tbaa'),
            'ekle': len(re.findall(r'call void @"?kdl\.eklk\S*\(ptr \S+ i64 \S+ [%{]', ll[0])),
            'bas': ll[0].count('$bas(ptr %rho, ptr %a0'),
            'kopya': ll[0].count('load <4 x i64>')//2}[tur]
    yaz(d/'acik.ll', ll[0])
    yaz(d/'kapali.ll', ll[1])
    yaz(d/'tablo.c', tablo(ADET))
    cc('-O3', d/'acik.ll', d/'tablo.c', kosucu, RUNTIME, '-lm', '-o', d/'acik')
    cc('-O1', d/'kapali.ll', d/'tablo.c', kosucu, RUNTIME, '-lm', '-o', d/'kapali')
    bek = kosum(d/'kapali', 40)
    if bek[0]:
        raise ValueError((tohum, tur, 'kapalı', bek[0], bek[2][-500:]))
    kume = [d/'acik']
    if asan:
        cc(*ASAN, aracla(d/'acik.ll'), d/'tablo.c', KOK/'kosucu.c', rt, '-lm', '-o', d/'asan')
        kume.append(d/'asan')
    for exe in kume:
        p = kosum(exe, 40)
        if p != bek:
            for x, y in zip(p[1].splitlines(), bek[1].splitlines()):
                if x != y:
                    raise ValueError((tohum, tur, exe.name, 'kural açık', x, 'kapalı', y))
            raise ValueError((tohum, tur, exe.name, p[0], p[2][:1500]))
    return ates, sum(x.split()[2] == '1' for x in bek[1].splitlines())


def hepsi(ilk, adet, derleyici, asan=True, turler=TURLER):
    with tempfile.TemporaryDirectory(dir='build', prefix='eslik680-') as td:
        d = Path(td)
        cc(*ASAN, '-c', 'runtime/kdl_runtime.c', '-o', d/'rt.o')
        cc('-O2', '-c', KOK/'kosucu.c', '-o', d/'kosucu.o')
        for tur in turler:
            r = [dene(d, t, tur, derleyici, d/'rt.o', d/'kosucu.o', asan) for t in range(ilk, ilk+adet)]
            g = [x for x in r if x]
            print(tur, len(g), 'program', len(r)-len(g), 'derlenmeyen;', sum(x[0] for x in g), 'kural izi;', sum(x[1] for x in g), 'panik; eşit', flush=True)
            if len(g)*2 < len(r) or (adet >= 2 and not sum(x[0] for x in g)):
                raise ValueError((tur, 'ölçmüyor'))


if __name__ == '__main__':
    a = sys.argv[1:]
    hepsi(int(a[0]) if a else 0, int(a[1]) if len(a) > 1 else 20, a[2] if len(a) > 2 else 'build/kemgu', turler=a[3:] or TURLER)
