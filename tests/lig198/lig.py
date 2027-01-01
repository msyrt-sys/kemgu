"""Yalnız yerel kaynaklardan lig ölçümü. Girdiler ve çıktı birimi olcu.c içinde."""
from pathlib import Path
import argparse
import os
import re
import subprocess as sp
import sys
import tempfile

from isler import IS
import uyum

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'hiz195'))
from ortak import derle, bagla, sinirla, oku
from kapi import sayac

TABAN = '6e264a93f9b4857adca27efaf3c72716c7e8451f'
GRUP = {
    'dosya': 'dosya', 'ag': 'ag',
    'uyum': uyum.MOD+' '+uyum.AYGIT, 'cekirdek': uyum.CEK, 'sifre': uyum.SIF,
    'metin': 'metin json regex',
    'dizi': 'temel/denetli sirali dizi arama eslem kuyruk yigin obek tablo rastgele karma matris geometri',
    'sayi': 'temel/denetli sirali istatistik temel/sayisal temel/matematik temel/karsilastir',
}
TIP = {'h':'Dizi<dtam8>','u': uyum.B, 'w': uyum.W, 'i': 'tam64', 'b': 'tam64', 'o': 'tam64', 'd': 'Dizi<tam32>', 'l': 'Dizi<metin>', 's': 'metin'}


def yaz(p, s):
    p.write_text(s, encoding='utf-8', newline='')


def satir_kurali(s):
    """[D-1781] Eski gövde LF'siz son satırın CR'sini de atıyordu. Kural bilerek değişti: eşlik kalan davranışı ölçer."""
    lf = '        eğer veri[n - 1] == 10 { n = n - 1; }\n'
    cr = '        eğer n > 0 ve veri[n - 1] == 13 { n = n - 1; }\n'
    if s.count(lf + cr) != 1:
        raise ValueError('eski satir_oku')
    s = s.replace(lf + cr, lf[:-2] + cr.strip() + ' }\n')
    bicim = [('        eğer baytlar[n - 1] == 13 { son = son - 1; }\n', ''),
             ('eğer son > bas ve (baytlar[son - 1]', 'eğer i < n ve son > bas ve (baytlar[son - 1]')]
    if sum(s.count(x) for x, _ in bicim) != 1:
        raise ValueError('eski oku_satirlar')
    for x, y in bicim:
        s = s.replace(x, y)
    return s


def kaynak(ad, eski):
    p = 'stdlib/' + ad + '.kem'
    s = sp.check_output(['git', 'show', TABAN + ':' + p]).decode() if eski else oku(p)
    if eski and ad == 'dosya':
        s = satir_kurali(s)
    if ad == uyum.SIF:
        return s.replace('stdlib::kripto::cekirdek::sifre_cekirdek', 'sifre_cekirdek')
    return re.sub(r'^kullan stdlib::.*?;$', '', s, flags=re.M)


def kimlik(ad):
    return 'lig_' + ad.replace('/', '_').replace('.', '_')


def govde(grup, isler, eski):
    kod = [kaynak(ad, eski) for ad in GRUP[grup].split()]
    if grup == 'uyum':
        kod.append(kaynak(uyum.CEK, eski))
    for ad in isler:
        k, _, tur, g = IS[ad]
        if g in ('uyum','coz'):
            if grup == 'sifre':
                k=k.replace('sifre_baytlara(', 'sifre_cekirdek::sifre_baytlara(')
            kod.append(f'işlev {kimlik(ad)}({uyum.PARAM}) -> {TIP[tur]} {{ değişken i=0; {k} }}')
            continue
        if grup == 'ag':
            kod.append(f'işlev {kimlik(ad)}(h198: SoketTutamacı, s: metin, n: tam32) -> {TIP[tur]} {{ {k} }}')
            continue
        tx = {'liste': 'metin', 'bayt': 'tam8', 'yaz':'dtam8'}.get(g, 'tam32')
        kod.append(f'işlev {kimlik(ad)}(x: Dizi<{tx}>, y: Dizi<tam32>, s: metin, t: metin, n: tam32) -> {TIP[tur]} {{ {k} }}')
    return '\n'.join(kod)


def ayir(ll):
    ir = oku(ll)
    adlar = set(re.findall(r'^define .*?@([^ (]+)\(', ir, re.M))

    def degis(m):
        ad = m[1]
        if ad not in adlar:
            return m[0]
        return '@"eski_' + ad[1:] if ad.startswith('"') else '@eski_' + ad

    yaz(ll, re.sub(r'@([\w.$]+|"[^"]+")', degis, ir))


def baslik(isler, eski):
    satir = []
    kod = ['#include "metin.h"']
    for ad in isler:
        _, c, tur, g = IS[ad]
        k = kimlik(ad)
        if g in ('al','gonder'):
            tip = 'int64_t' if tur == 'i' else 'S'
            for on in (['','eski_'] if eski else ['']):
                kod.append(f'extern {tip} {on}{k}(KdlBolge *,uint64_t,S,int);')
                kod.append(f'static R f{on}{k}(PARAM){{DON({on}{k}(b,h198,s,n));}}')
        elif g in ('uyum','coz'):
            kod.append('#include "uyum.h"' if '#include "uyum.h"' not in kod else '')
            for on in (['','eski_'] if eski else ['']):
                tip = 'int64_t' if tur=='b' else 'D *'
                kod.append(f'extern {tip} {on}{k}(KdlBolge *, '+ 'D *,'*10 + 'int);')
                kod.append(f'static R f{on}{k}(PARAM){{'+uyum.cagri(ad,on+k)+'}')
        else:
            tip = {'s': 'S', 'l': 'D *', 'h':'D *', 'd': 'D *'}.get(tur, 'int64_t')
            for on in (['', 'eski_'] if eski else ['']):
                kod.append(f'extern {tip} {on}{k}(PARAM);')
                kod.append(f'static R f{on}{k}(PARAM){{DON({on}{k}(ARG));}}')
        kod.append(f'static R c{k}(PARAM){{{c}}}')
        once = 'feski_' + k if eski else 'NULL'
        satir.append(f'{{"{ad}","{tur}","{g}",c{k},f{k},{once}}}')
    return '\n'.join(kod) + '\nstatic Satir isler[]={\n' + ',\n'.join(satir) + '\n};\n'


def kur(d, grup, isler, eski=False, say=False, boz=None, baslik_ek=""):
    ek = [KOK/'olcu.c', '-I'+str(d), '-I'+str(KOK)]
    if grup == 'ag':
        ek.extend(['-DAG', '-pthread'])
    if grup == 'dosya':
        ek.append('-DDOSYA')
    if grup in ('uyum','cekirdek','sifre'):
        ek.extend(['-DUYUM', '-l:libsodium.so.23', '-l:libcrypto.so.3'])
    yaz(d/'isler.h', baslik_ek + baslik(isler, eski))
    if eski:
        if grup == 'sifre':
            yaz(d/'sifre_cekirdek.kem', kaynak(uyum.CEK, True))
        once = derle(d, 'once', govde(grup, isler, True))
        ayir(once)
        ek.append(once)
    if grup == 'sifre':
        yaz(d/'sifre_cekirdek.kem', kaynak(uyum.CEK, False))
    s = govde(grup, isler, False)
    if boz:
        ek.append('-O1')
        a, b = boz
        if s.count(a) != 1:
            raise ValueError(a)
        s = s.replace(a,b)
    ll = derle(d, grup, s)
    return bagla(sayac(ll) if say else ll, *ek)


def sec(grup, desen):
    return [ad for ad in IS if ad.split('.')[0] in GRUP[grup].split()
            and (ad.split('.')[0] != 'sirali' or grup == 'dizi') and re.search(desen, ad)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--sec', default='.')
    p.add_argument('--eski', action='store_true')
    p.add_argument('--prova', action='store_true')
    a = p.parse_args()
    sinirla()
    if hasattr(os, 'sched_getaffinity'):
        cpu = max(os.sched_getaffinity(0), key=lambda i: (int(oku(f'/sys/devices/system/cpu/cpu{i}/cpu_capacity'))
                  if Path(f'/sys/devices/system/cpu/cpu{i}/cpu_capacity').exists() else 0, i))
        os.sched_setaffinity(0, {cpu})
        print(os.uname().machine, cpu, os.getloadavg(), file=sys.stderr)
    with tempfile.TemporaryDirectory(dir='build', prefix='lig198-') as td:
        for grup in GRUP:
            isler = sec(grup, a.sec)
            if isler:
                exe = kur(Path(td), grup, isler, a.eski, a.prova)
                sp.run([exe.resolve()] + (['prova'] if a.prova else []), check=True, timeout=480, cwd=td)


if __name__ == '__main__':
    main()
