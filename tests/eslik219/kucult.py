"""İki geçerli derlemede aynı türde kalan farkı satır, ifade ve sabit düzeyinde küçült."""
from dataclasses import replace
import os
import re
import signal
import subprocess as sp
import tempfile
from pathlib import Path

from dene import KIPLER, KOK, RUNTIME, aracla, cc, llvm, tablo, yaz
from uretec import KAPALI, birim


def adaylar(kod):
    satir = kod.splitlines(keepends=True)
    boy = len(satir) // 2
    while boy:
        for i in range(len(satir) - boy + 1):
            yield ''.join(satir[:i] + satir[i+boy:])
        boy //= 2
    for desen in (r'\(([^()\n]+)\)', r'\b(\w+)\s*(?:\+|-|\*|%|&|\^)\s*(\w+)\b'):
        for m in re.finditer(desen, kod):
            for parca in m.groups():
                yield kod[:m.start()] + parca + kod[m.end():]
    for m in re.finditer(r'\b\d+\b(?!\.)', kod):
        for yeni in range(min(2, int(m[0]))):
            yield kod[:m.start()] + str(yeni) + kod[m.end():]


def azalt(kod, koru):
    if not koru(kod):
        raise ValueError('Fark tek başına yinelenmedi')
    denendi = {kod}
    while True:
        for aday in adaylar(kod):
            if aday not in denendi:
                denendi.add(aday)
                if koru(aday):
                    kod = aday
                    break
        else:
            return kod


def cift(d, p, kip, boz=None):
    yaz(d/'tek.c', tablo([p]))
    sonuc = []
    for ad in ('kapali', kip):
        kod = birim([p]) + (KAPALI if ad == 'kapali' else '')
        ir = llvm(d, kod)
        if boz and ad == kip:
            ir = boz(ir)
        ll = d/'tek.ll'
        yaz(ll, ir)
        rt = d/'rt.o' if ad == 'asan' else RUNTIME
        cc(*KIPLER[ad], aracla(ll) if ad == 'asan' else ll, '-Iruntime', '-I', KOK,
           d/'tek.c', rt, '-lm', '-o', d/'tek')
        r = sp.run([d/'tek', '0'], capture_output=True, timeout=2,
                   env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0:handle_abort=0',
                            KEMGU_TAHLIYE_ESIK='0'))
        sonuc.append((r.returncode, r.stdout, r.stderr))
    return tuple(sonuc)


def sinif(cift):
    a, b = cift
    if a == b:
        return None
    if a[0] != b[0]:
        return ('çıkış', a[0], b[0])
    if a[0] == -signal.SIGABRT and all(x[2].startswith(b'PANIK: ') for x in cift):
        return 'panik'
    if not a[0] and not a[2] and not b[2]:
        return 'çıktı'
    return None


def kucult(d, p, kip, boz=None):
    once = cift(d, p, kip, boz)
    neden = sinif(once)
    if not neden:
        raise ValueError('Yinelenen fark yok')

    def koru(kod):
        try:
            return sinif(cift(d, replace(p, govde=kod), kip, boz)) == neden
        except (ValueError, sp.TimeoutExpired):
            return False

    kisa = replace(p, govde=azalt(p.govde, koru))
    return kisa, cift(d, kisa, kip, boz)


def kaydet(d, ps, no, kip):
    # Toplu derleme etkisi varsa ilk girdiyi de sakla.
    hedef = Path(tempfile.mkdtemp(dir='build', prefix='fark219-'))
    yaz(hedef/'toplu.kem', birim(ps))
    yaz(hedef/'tablo.c', tablo(ps))
    print('Fark', no, kip, hedef, flush=True)
    p = next(q for q in ps if q.no == no)
    kisa, sonuc = kucult(d, p, kip)
    yaz(hedef/'kisa.kem', birim([kisa]))
    yaz(hedef/'tek.c', tablo([kisa]))
    yaz(hedef/'sonuc.txt', f'{kip} {sonuc!r}\n')
