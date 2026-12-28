"""Sabit konuk beklemelerini kök takım tüketicilerine göre listele."""
import argparse
import ast
from collections import defaultdict
from pathlib import Path
from kapi_haritasi import KOK, kaynak_grafi


def sinir(cagri):
    ad = ast.unparse(cagri.func).split('.')[-1]
    for k in cagri.keywords:
        if k.arg in ('sure', 'timeout', 'seconds'):
            return k.value
    # Konumsal süre ve bu depodaki yardımcının varsayılanı. Aynı adlı
    # sınıf metotlarına bekle() işlevinin varsayılanını yakıştırma.
    if ad in ('settimeout', 'wait') and cagri.args:
        return cagri.args[0]
    if isinstance(cagri.func, ast.Name):
        if ad == 'bekle':
            return ast.Constant(15)
        if ad == 'wait_for':
            return cagri.args[2] if len(cagri.args) > 2 else ast.Constant(15)
        if ad == 'qmp_baglan':
            return ast.Constant(10)
        if ad == 'tam_seri' and len(cagri.args) > 4:
            return cagri.args[4]
        if ad == 'hlt_bekle':
            return cagri.args[2] if len(cagri.args) > 2 else ast.Constant(5)


def tara(ozet=False):
    graf = kaynak_grafi(KOK)
    satirlar = defaultdict(set)
    for p in sorted((KOK / 'tests').rglob('*.py')):
        yol = p.relative_to(KOK).as_posix()
        if ozet and not yol.startswith(('tests/qemu/', 'tests/drivers/')):
            continue
        for cagri in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if not isinstance(cagri, ast.Call):
                continue
            deger = sinir(cagri)
            if isinstance(deger, ast.Constant) and type(deger.value) in (float, int) and deger.value > 0:
                for kapi in graf.get(yol) or ['alt takım']:
                    satirlar[kapi, yol].add(deger.value)
    if ozet:
        # Bir kaynak için aynı sabitler yüzlerce kez yinelenebilir.
        gruplar = defaultdict(set)
        for (kapi, yol), degerler in sorted(satirlar.items()):
            gruplar[yol, tuple(sorted(degerler))].add(kapi)
        numaralar = {}
        print('kapı grubu\tkaynak\tsabit bekleme (sn)')
        for (yol, degerler), kapilar in sorted(gruplar.items()):
            no = numaralar.setdefault(tuple(sorted(kapilar)), len(numaralar)+1)
            print(no, yol, ', '.join(map(str, degerler)), sep='\t')
        print('\nkapı grubu\ttüketiciler')
        for adlar, no in numaralar.items():
            print(no, ', '.join(adlar), sep='\t')
        return
    print('kapı\tkaynak\tsabit bekleme (sn)')
    for (kapi, yol), degerler in sorted(satirlar.items()):
        print(kapi, yol, ', '.join(map(str, sorted(degerler))), sep='\t')


def olcumler(kayitlar):
    # Girdi TSV'si: kaynak adı, satır, bekleme adı, sınır, konak süresi,
    # isteğe bağlı QMP ve UART bilgisi. Komut metni ile kayıt içeriğini yayımlama.
    sureler = defaultdict(list)
    for kayit in kayitlar:
        kapi, yol = kayit.split('=', 1)
        for satir in Path(yol).read_text(encoding='utf-8').splitlines():
            kaynak, no, _, sinir, sure, *_ = satir.split('\t')
            sureler[kapi, kaynak, int(no), float(sinir)].append(float(sure))
    print('\nkapı\tkaynak\tsatır\tsınır (sn)\törnek\ten uzun (sn)\tpay')
    for (kapi, kaynak, no, sinir), dizi in sorted(sureler.items()):
        ust = max(dizi)
        print(kapi, kaynak, no, f'{sinir:g}', len(dizi), f'{ust:.3f}',
              f'{sinir/ust:.2f}' if ust else '-', sep='\t')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--ozet', action='store_true', help='Aynı kapı kümesini tek numarayla göster')
    ap.add_argument('--ornek', action='append', metavar='KAPI=TSV', help='Bekleme ölçümlerini özetle')
    a = ap.parse_args()
    tara(a.ozet)
    if a.ornek:
        olcumler(a.ornek)
