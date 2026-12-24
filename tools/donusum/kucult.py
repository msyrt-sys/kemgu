"""Tek bir kayıtta aynı kip ve tanıyı koruyan adım, işlev ve satır silme."""
import argparse
import json
import re
import tempfile
from dataclasses import replace
from pathlib import Path

from kos import DER, beklenen, gozle, komut, sapma, yaz
from uret import KOK, Deney, belirtec, paket


def parcalar(s):
    """Üretilen işlevlerin dış ayraçları, sonra satırlar."""
    for m in re.finditer(r'(?m)^(?:genel )?işlev [^\n{]+\{', s):
        seviye = 1
        for i in range(m.end(), len(s)):
            seviye += (s[i] == '{') - (s[i] == '}')
            if not seviye:
                yield s[:m.start()] + s[i+1:]
                break
    for m in re.finditer(r'(?m)^.+(?:\n|$)', s):
        yield s[:m.start()] + s[m.end():]


def ayir(k):
    """Özel tip adları ayrıldığında aynı program geçerli kalmalı."""
    sonuc = k.copy()
    for ad, s in k.items():
        if ad.endswith('b') and ad[:-1] in k:
            tip = 'Kutu' + ad[1:-1]
            if 'yapı '+tip+' ' in s and 'yapı '+tip+' ' in k[ad[:-1]]:
                sonuc[ad] = re.sub(r'\b'+tip+r'\b', tip+'B', s)
    return sonuc


def yalın(d, k):
    # Yalnız modül adımı kaldıysa ölçüm sarmalayıcılarını özgün çağrıya indir.
    s, _, _, j = belirtec(d.kaynak)
    kok = ' '.join(s[:j+1]) + ' md0_0::ald0_0(' + ' '.join(s[j+1:-2]) + '); }'
    return dict(k, kok='kullan md0_0;\n'+kok)


def kucult(h, der=DER):
    d = Deney(h['kaynak'], tuple(h['adim']), h['fark'])
    bek = beklenen([d])

    def suruyor(k, esad):
        ayrik = ayir(k) if esad else None
        if ayrik == k:
            return False
        with tempfile.TemporaryDirectory(dir=KOK/'build', prefix='az91-') as td:
            dizin = Path(td)
            yol = yaz(dizin, k)
            try:
                for p in dizin.glob('*.kem'):
                    if komut([der, '--ast', p]).returncode:
                        return False
                sonuc = gozle(dizin, yol, h['kip'], h['asan'], der)
            except RuntimeError:
                return False
            if sapma(sonuc, bek) != h['sapma']:
                return False
            if ayrik:
                yol = yaz(dizin, ayrik)
                if sapma(gozle(dizin, yol, h['kip'], h['asan'], der), bek):
                    return False
            return True

    if not suruyor(paket([d]), 'esad' in d.adim):
        raise ValueError('Tekil koşumda aynı sapma yok')
    while True:
        for i in range(len(d.adim)):
            aday = replace(d, adim=d.adim[:i]+d.adim[i+1:])
            if suruyor(paket([aday]), 'esad' in aday.adim):
                d = aday
                break
        else:
            break
    k = paket([d])
    if d.adim == ('esad',):
        aday = yalın(d, k)
        if suruyor(aday, True):
            k = aday
    # Çıkış karşılaştırmasında satır silmek anlamı değiştirebilir. Yalnız
    # derleme tanıları için gövdeyi buda. Son örnek elle de doğrulanır.
    if set(h['sapma']) & {'ret', 'clang', 'derleyici'}:
        while True:
            for ad in k:
                for s in parcalar(k[ad]):
                    aday = dict(k, **{ad: s})
                    if 'işlev main(' in aday['kok'] and suruyor(aday, 'esad' in d.adim):
                        k = aday
                        break
                else:
                    continue
                break
            else:
                break
    return d, k


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('rapor', type=Path)
    p.add_argument('no', type=int, help='rapordaki türev numarası')
    p.add_argument('--kip', choices=('duz', 'tahliye'))
    p.add_argument('--asan', action='store_true')
    p.add_argument('dizin', type=Path)
    a = p.parse_args()
    hata = json.loads(a.rapor.read_text(encoding='utf-8'))['hata']
    secim = [h for h in hata if h['no'] == a.no and h['asan'] == a.asan
             and (not a.kip or h['kip'] == a.kip)]
    if not secim:
        p.error('Bu numara ve kip için sapma yok')
    d, k = kucult(secim[0])
    a.dizin.mkdir(parents=True, exist_ok=False)
    print(d, yaz(a.dizin, k))


if __name__ == '__main__':
    main()
