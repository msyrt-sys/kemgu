"""H2 koşucusu. Tekil karşılaştırma ve toplu yürütme aynı gözlemi kullanır."""
import argparse
import json
import os
import re
import subprocess
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path

from uret import GIRDI, KOK, TUR, belirtec, paket, plan

KIP = ('duz', 'tahliye')
DER = KOK / 'build/kemgu'


def komut(argv, veri=None, ortam=None):
    return subprocess.run(argv, input=veri, capture_output=True, timeout=25, cwd=KOK,
                          env=ortam, stdin=None if veri is not None else subprocess.DEVNULL)


def yaz(dizin, dosya):
    for ad, s in dosya.items():
        (dizin / (ad+'.kem')).write_text(s, encoding='utf-8')
    return dizin / 'kok.kem'


def gozle(dizin, yol, kip, asan=False, der=DER):
    """Tek derleme. Tahliye ikilisi hem normal hem sıfır eşikte koşar."""
    bayrak = ['--tahliye' if kip == 'tahliye' else '--tahliye-yok']
    try:
        r = komut([der, '--llvm', *bayrak, yol])
    except subprocess.TimeoutExpired:
        return {'derleyici': 'zaman'}
    if r.returncode:
        if r.returncode != 1:
            return {'derleyici': str(r.returncode)}
        tani = sorted(re.findall(rb'(?m)^([A-Z]+[0-9]+)\s', r.stderr+r.stdout))
        if not tani:
            raise RuntimeError((r.stdout+r.stderr)[:600])
        return {'ret': ','.join(t.decode() for t in tani)}
    ir = r.stdout
    ek = []
    if asan:
        # LLVM girdisinde clang ön yüzü atlanır, niteliği kendimiz vermeliyiz.
        ir, sayi = re.subn(rb'(?m)^(define [^\n]+) \{$', rb'\1 sanitize_address {', ir)
        if not sayi:
            raise ValueError('ASan işlev bulamadı')
        ek = ['-fsanitize=address', '-fno-omit-frame-pointer']
    ikili = dizin / ('program.exe' if os.name == 'nt' else 'program')   # Windows bağlayıcısı uzantıyı kendisi ekler
    c = komut(['clang', '-w', '-O0', *ek, '-x', 'ir', '-', '-x', 'none',
               KOK/'build/kdl_runtime.o', '-lm', '-lpthread', '-o', ikili], ir)
    if c.returncode:
        if b'<stdin>:' not in c.stderr:
            raise RuntimeError(c.stderr[:800])
        return {'clang': c.stderr.split(b'error:')[-1].splitlines()[0].decode(errors='replace').strip()}
    if asan and b'__asan_report_' not in ikili.read_bytes():
        raise RuntimeError('ASan erişim denetimi bulunamadı')
    ortam = os.environ.copy()
    ortam.pop('KEMGU_TAHLIYE_ESIK', None)
    if asan:
        ortam['ASAN_OPTIONS'] = 'detect_leaks=0:halt_on_error=1'
    sonuc = {}
    for ad in ([kip, 'esik0'] if bayrak else [kip]):
        if ad == 'esik0':
            ortam['KEMGU_TAHLIYE_ESIK'] = '0'
        try:
            p = komut([ikili], ortam=ortam)
        except subprocess.TimeoutExpired:
            sonuc[ad] = 'zaman'
            continue
        if p.returncode < 0 or b'AddressSanitizer' in p.stderr:
            sonuc[ad] = 'asan' if b'AddressSanitizer' in p.stderr else f'sinyal {p.returncode}'
        else:
            # Windows'ta stdout metin kipinde; satır sonu programın davranışı değildir.
            sonuc[ad] = (p.returncode, p.stdout.replace(b'\r\n', b'\n') if os.name == 'nt' else p.stdout)
    return sonuc


def beklenen(ds):
    if len(ds) == 1:
        return GIRDI[ds[0].kaynak][1:]
    return 0, b''.join(GIRDI[d.kaynak][2]+str(GIRDI[d.kaynak][1]).encode()+b'\n' for d in ds)


def sapma(sonuc, bek):
    fark = {}
    for kip, deger in sonuc.items():
        if kip in ('ret', 'clang', 'derleyici'):
            fark[kip] = deger
        elif isinstance(deger, str):
            fark[kip+'/coktu'] = deger
        elif deger != bek:
            fark[kip+'/fark'] = repr(deger)
    return fark


def kok(ad, der):
    yol, rc, cikti = GIRDI[ad]
    belirtec(ad)
    with tempfile.TemporaryDirectory(dir=KOK/'build', prefix='kok91-') as td:
        for kip in KIP:
            fark = sapma(gozle(Path(td), yol, kip, der=der), (rc, cikti))
            if fark:
                raise ValueError((ad, kip, fark))


def grup(satir, kip, asan, der):
    ds = [d for _, d in satir]
    with tempfile.TemporaryDirectory(dir=KOK/'build', prefix='d91-') as td:
        dizin = Path(td)
        yol = yaz(dizin, paket(ds))
        fark = sapma(gozle(dizin, yol, kip, asan, der), beklenen(ds))
    if not fark:
        return [], 1
    if len(ds) == 1:
        return [dict(no=satir[0][0], kip=kip, asan=asan, sapma=fark, **asdict(ds[0]))], 1
    orta = len(ds)//2
    sol, a = grup(satir[:orta], kip, asan, der)
    sag, b = grup(satir[orta:], kip, asan, der)
    if not sol and not sag:
        raise RuntimeError(('Yalnız toplu koşumda sapma', satir[0][0], len(ds), kip, fark))
    return sol+sag, 1+a+b


def kontrol(d):
    # İkinci dosyada yalnız özel tipin adı değişir. Böylece ilk ret,
    # aynı örnekteki diğer dönüşümlerin sonucunu gizleyemez.
    return replace(d, adim=tuple('bol' if a == 'esad' else a for a in d.adim))


def kumeler(satirlar, boy):
    toplu = []
    for no, d in satirlar:
        if 'esad' in d.adim:
            yield [(no, d)]
            toplu.append((no, kontrol(d)))
        else:
            toplu.append((no, d))
    for i in range(0, len(toplu), boy):
        yield toplu[i:i+boy]


def tara(ds, isci, der=DER, boy=32):
    if not ds or not 1 <= isci <= 4 or boy < 1:
        raise ValueError('Boş plan, geçersiz işçi veya paket sayısı')
    bas = time.monotonic()
    with ThreadPoolExecutor(max_workers=isci) as havuz:
        list(havuz.map(lambda ad: kok(ad, der), sorted({d.kaynak for d in ds})))
        ara = time.monotonic()
        isler = [(k, kip, False) for k in kumeler(enumerate(ds), boy) for kip in KIP]
        ornek = list(enumerate(ds))[::97]
        isler.extend((k, 'tahliye', True) for k in kumeler(ornek, boy))
        hata, sayi = [], 0
        for kayit, n in havuz.map(lambda a: grup(*a, der), isler):
            hata.extend(kayit)
            sayi += n
    sure = time.monotonic()-ara
    hata.sort(key=lambda h: (h['no'], h['asan'], h['kip']))
    ozet = dict(adet=len(ds), asan=len(ornek), kontrol=sum('esad' in d.adim for d in ds),
                derleme=sayi, saniye=round(sure, 3),
                kok_saniye=round(ara-bas, 3), ms_derleme=round(1000*sure/sayi, 3),
                sinif=Counter((k+' '+v) for h in hata for k, v in h['sapma'].items()))
    return ozet, hata


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tohum', type=int, default=91)
    p.add_argument('--adet', type=int, default=TUR)
    p.add_argument('--is', dest='isci', type=int, choices=range(1, 5), default=4)
    p.add_argument('--rapor', type=Path, required=True)
    a = p.parse_args()
    if a.adet < 1:
        p.error('pozitif adet gerekli')
    ds = list(plan(a.tohum, a.adet))
    ozet, hata = tara(ds, a.isci)
    print(ozet)
    a.rapor.write_text(json.dumps(dict(tohum=a.tohum, **ozet, hata=hata), ensure_ascii=False), encoding='utf-8')
    return int(bool(hata))


if __name__ == '__main__':
    raise SystemExit(main())
