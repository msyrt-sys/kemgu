"""Tek Linux kapısında çakışmayan duvar süreleri, saniye."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys
from time import monotonic

from evre233 import seri, sirala
from profil import ornekle, sinif

EVRE = ('imaj', 'açılış', 'iş', 'kapanış')


def paylastir(ornekler):
    """İlk konuğa hazırlığı ve son konuktan sonra kalan kuyruğu ayır."""
    sonuc = Counter()
    son = max((i for i, (_, _, var) in enumerate(ornekler) if var), default=-1)
    for i, (sure, evre, _) in enumerate(ornekler):
        if son >= 0 and i > son:
            evre = 'kapanış'
        elif evre == 'hazırlık':
            evre = 'imaj' if son >= 0 else 'iş'
        sonuc[evre] += sure
    return [sonuc[e] for e in EVRE]


def izle(komut):
    ornekler, konuklar, acilan = [], {}, set()
    tepe = 0
    bas = son = monotonic()
    with subprocess.Popen(komut) as p:
        while p.poll() is None:
            qemu = set()
            imaj = False
            # guestfwd, nc çalıştırmadan önce QEMU'yu çatallar. Geçici
            # çocuğun exe ve seri yolu ebeveyniyle aynı, ayrı konuk değil.
            for kimlik, ad, _ in ornekle(p.pid, yapraklar=konuklar):
                tur = sinif(ad)
                if tur == 'imaj':
                    imaj = True
                if tur != 'qemu':
                    continue
                if kimlik not in konuklar:
                    try:
                        if not (Path('/proc') / kimlik[0] / 'exe').readlink().name.startswith('qemu-system'):
                            continue
                    except OSError:
                        continue
                    konuklar[kimlik] = seri(kimlik[0])
                qemu.add(kimlik)
                yol = konuklar[kimlik]
                if yol and kimlik not in acilan:
                    try:
                        if yol.stat().st_size:
                            acilan.add(kimlik)
                    except OSError:
                        pass
            tepe = max(tepe, len(qemu))
            if any(konuklar[k] for k in qemu - acilan):
                evre = 'açılış'
            elif imaj:
                evre = 'imaj'
            elif not konuklar:
                evre = 'hazırlık'
            else:
                evre = 'iş'
            try:
                p.wait(timeout=.04)
            except subprocess.TimeoutExpired:
                pass
            simdi = monotonic()
            ornekler.append((simdi - son, evre, bool(qemu)))
            son = simdi
    return (*paylastir(ornekler), son - bas, len(konuklar), len(acilan), tepe, p.returncode)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('hedef', choices=dict(sirala()))
    a.add_argument('komut', nargs=argparse.REMAINDER)
    args = a.parse_args()
    if not args.komut:
        a.error('komut gerekli')
    sonuc = izle(args.komut)
    print(args.hedef, *(f'{s:.3f}' for s in sonuc[:5]), *sonuc[5:], sep='\t', file=sys.stderr)
    sys.exit(sonuc[-1])
