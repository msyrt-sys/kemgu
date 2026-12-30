"""Tek kapının Linux süreç ağacını örnekle. Süreleri üst üste bindirme."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys
from time import monotonic

from profil import ornekle, sinif

KOK = Path(__file__).resolve().parents[2]
EVRE = ('derleme', 'açılış', 'bekleme', 'denetim')


def sirala():
    tablo = KOK / 'test/olcum/agirlik182.tsv'
    satirlar = [s.split('\t') for s in tablo.read_text(encoding='utf-8').splitlines()
                if s and not s.startswith('#')]
    return sorted(((ad, float(sn)) for ad, _, _, sn in satirlar),
                  key=lambda x: -x[1])[:30]


def seri(pid):
    kok = Path('/proc') / pid
    try:
        argv = (kok / 'cmdline').read_bytes().split(b'\0')
        yol = argv[argv.index(b'-serial') + 1].decode()
        if yol == 'stdio':
            cikti = (kok / 'fd/1').resolve()
            if cikti.is_relative_to(KOK / 'build') and cikti.is_file():
                return cikti
        if yol.startswith('file:'):
            return (kok / 'cwd' / yol[5:]).resolve()
    except (OSError, ValueError, IndexError):
        pass
    return None


def evre(turler, aciliyor, ilerleme):
    if turler & {'llvm', 'kemgu', 'kurucu', 'cc1', 'ld', 'as'}:
        return 'derleme'
    if aciliyor:
        return 'açılış'
    if 'sleep' in turler or not ilerleme:
        return 'bekleme'
    return 'denetim'


def olc(komut):
    sure = Counter()
    onceki, konuklar = {}, {}
    acilan = set()
    tepe = 0
    bas = son = monotonic()
    with subprocess.Popen(komut) as p:
        while p.poll() is None:
            turler = set()
            yeni = {}
            qemu = set()
            for kimlik, ad, tik in ornekle(p.pid):
                yeni[kimlik] = tik
                tur = sinif(ad)
                turler.add(ad if tur == 'diger' else tur)
                if tur == 'qemu':
                    if kimlik not in konuklar:
                        # Aynı adlı kabuk sarmalını ve onun dirname alt
                        # sürecini, gerçek QEMU başlamadan sayma.
                        try:
                            ikili = (Path('/proc') / kimlik[0] / 'exe').readlink()
                        except OSError:
                            continue
                        if not ikili.name.startswith('qemu-system'):
                            continue
                        konuklar[kimlik] = seri(kimlik[0])
                    qemu.add(kimlik)
                    yol = konuklar[kimlik]
                    if kimlik not in acilan and yol:
                        try:
                            if yol.stat().st_size:
                                acilan.add(kimlik)
                        except FileNotFoundError:
                            pass
            tepe = max(tepe, len(qemu))
            aciliyor = any(konuklar[k] for k in qemu - acilan)
            ad = evre(turler, aciliyor, yeni != onceki)
            onceki = yeni
            try:
                p.wait(timeout=.04)
            except subprocess.TimeoutExpired:
                pass
            simdi = monotonic()
            sure[ad] += simdi - son
            son = simdi
    return p.returncode, [*(sure[e] for e in EVRE), son - bas], len(konuklar), len(acilan), tepe


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('hedef', choices=dict(sirala()))
    a.add_argument('komut', nargs=argparse.REMAINDER)
    args = a.parse_args()
    if not args.komut:
        a.error('komut gerekli')
    rc, sureler, konuk, seri_adet, tepe = olc(args.komut)
    print(args.hedef, dict(sirala())[args.hedef], *(f'{s:.3f}' for s in sureler),
          konuk, seri_adet, tepe, rc, sep='\t', file=sys.stderr)
    sys.exit(rc)
