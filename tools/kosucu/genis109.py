"""Geniş takımı bir defada en çok --adet kapı ilerlet. Aynı commit'te yeniden çağır."""
import argparse
from graphlib import TopologicalSorter
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK/'tools/kapi'))
from make_tarifleri import make_programi, tarifleri_ayir, veritabani_oku, onkosul_agaci

MK = 'tests/drivers/Makefile.drivers'
BASLIK = 'kapı\trc\tsn\tatlama\tgünlük\n'


def plan():
    os.environ['KEMGU_TARIF_EK'] = 'D84_BIRLIKTE=1'
    s = veritabani_oku(KOK, 'Makefile', MK)
    t = tarifleri_ayir(s)
    gruplar = re.findall(r'^D84_(?:TEMEL|BIRIM|MASA|UYGULAMA) := (.*)', s, re.M)
    if len(gruplar) != 4 or 'dalga42-saglamlik' not in re.search(r'^D84_UZUN := (.*)', s, re.M)[1].split():
        raise ValueError('Takım tanımları eksik')
    adlar = set(' '.join(gruplar).split()) | (set(t['test_surucu_genis'].onkosullar) - {'build'})
    yaprak = {ad for ad in adlar if t[ad].komut}
    ust = adlar - yaprak
    if 'dalga42-saglamlik' in adlar or not {'dalga62-qemu', 'calistir_bm_x86_rtc_stres'} <= ust:
        raise ValueError('Şemsiye veya dayanıklılık sınıfı değişti')
    for ad in ust:
        if not t[ad].onkosullar or set(t[ad].onkosullar)-adlar:
            raise ValueError(f'{ad} altında eşlenmeyen kapı')
    baglar = {ad: sorted((onkosul_agaci(t, ad) & yaprak) - {ad}) for ad in sorted(yaprak)}
    if len(baglar) < 300:
        raise ValueError('Geniş takım eksik')
    print(len(baglar), 'tekil tarif. Yalnız alt hedefleri koşulanlar', *sorted(ust))
    return {ad: baglar[ad] for ad in TopologicalSorter(baglar).static_order()}


# Konuk [24] gibi tek bir RAM hücresini atlayabilir. Kapı düzeyindeki
# atlama biçimleri tools/yuk/tekrar.py ile aynı anlamdadır.
ATLAMA = re.compile(r'^\s*\(?\s*(?:atland[ıi]\b|skipped\b|(?:qemu|ovmf|kvm)\b.*'
                    r'\b(?:yok|bulunamad[ıi])\b.*\batland[ıi]\b)', re.I)


def calistir(d, ad, once):
    log = d/(ad+'.log')
    komut = [make_programi(), '-j1', '-f', 'Makefile', '-f', MK, 'D84_BIRLIKTE=1']
    # Daha önce geçen ortak önkoşulu ikinci kez alt hedef olarak çalıştırma.
    for on in once:
        komut.extend(['-o', on])
    ortam = dict(os.environ, KEMGU_ELF_ONBELLEK='1', UEFI_ACILIS_ISCISI='1')
    for k in ('MAKEFLAGS', 'GNUMAKEFLAGS', 'MFLAGS', 'MAKELEVEL', 'MAKEOVERRIDES'):
        ortam.pop(k, None)
    bas = monotonic()
    with log.open('wb') as f:
        kod = subprocess.run([*komut, ad], cwd=KOK, stdout=f, stderr=subprocess.STDOUT, env=ortam).returncode
    with log.open(encoding='utf-8', errors='replace') as f:
        atlama = sum(bool(ATLAMA.match(s)) for s in f)
    return kod, monotonic()-bas, atlama, log.name


def ilerle(d, baglar, adet, kos=calistir):
    tablo = d/'sonuc.tsv'
    kayit = {}
    if tablo.exists():
        with tablo.open(encoding='utf-8') as f:
            if f.readline() != BASLIK:
                raise ValueError('Tablo başlığı farklı')
            for satir in f:
                ad, rc, sn, atlama, log = satir.rstrip('\n').split('\t')
                if ad in kayit or ad not in baglar or log != ad+'.log':
                    raise ValueError(satir)
                kayit[ad] = int(rc), float(sn), int(atlama), log

    def gecti(ad):
        return ad in kayit and kayit[ad][0] == kayit[ad][2] == 0 and (d/kayit[ad][3]).is_file()

    # Kısa parçada aynı kırmızı kapı sonraki bağımsız işleri engellemesin.
    # Her iki grubun içinde topolojik sıra korunur.
    for ad in sorted(baglar, key=kayit.__contains__):
        once = baglar[ad]
        if gecti(ad) or not all(map(gecti, once)):
            continue
        kayit[ad] = kos(d, ad, once)
        # Yarım kalan son kapı bir sonraki çağrıda yeniden koşar.
        ara = d/'sonuc.yeni'
        with ara.open('w', encoding='utf-8') as f:
            f.write(BASLIK)
            for k, (rc, sn, atlama, log) in kayit.items():
                print(k, rc, f'{sn:.3f}', atlama, log, sep='\t', file=f)
        ara.replace(tablo)
        print(ad, kayit[ad], flush=True)
        adet -= 1
        if adet == 0:
            break
    kalan = sum(not gecti(k) for k in baglar)
    print('Kalan', kalan, 'tablo', tablo)
    if any(not gecti(k) for k in kayit):
        return 1
    return 2 if kalan else 0


def esleme():
    from tekrar import oku, satirlar
    # Dalga 83 tablosunun anahtarı komut, kip, tohum ve imajı da kapsar.
    kalan = oku('Makefile')
    satir = ['önce\tsonra\tbetik\tderleyici boyutu\tgirdi\t83 öncesi\t109 tabanı\tşimdi\n']
    for ad, yol, yer, arg, sayi in satirlar():
        bolen = 1 if yer.endswith(' + ayrı girdi') else 2
        once, fark = divmod(int(sayi), bolen)
        sonra = kalan.pop((ad, yol, yer, arg), 0)
        if fark or once != sonra:
            raise ValueError((ad, yol, yer, arg, once, sonra))
        satir.append(f'{ad}\t{ad}\t{yol}\t{yer}\t{arg}\t{sayi}\t{once}\t{sonra}\n')
    if kalan:
        raise ValueError(kalan)
    return ''.join(satir)


def denetle():
    with TemporaryDirectory(dir=KOK/'build') as td:
        d = Path(td)
        sira = []
        def deneme(d, ad, once):
            sira.append(ad)
            log = d/(ad+'.log')
            log.touch()
            return int(len(sira)==2), 1, int(len(sira)==3), log.name

        baglar = {'a': [], 'b': ['a'], 'c': ['b']}
        for rc in (2, 1, 1, 2, 0, 0):
            if ilerle(d, baglar, 1, deneme) != rc:
                raise AssertionError(sira)
        if sira != ['a', 'b', 'b', 'b', 'c']:
            raise AssertionError(sira)
        sira.clear()
        tablo = d/'sonuc.tsv'
        tablo.unlink()
        baglar = {'a': [], 'b': [], 'c': []}
        for rc in (2, 1, 1, 1, 0):
            if ilerle(d, baglar, 1, deneme) != rc:
                raise AssertionError(sira)
        if sira != ['a', 'b', 'c', 'b', 'c']:
            raise AssertionError(sira)
    if ATLAMA.match('[24] UST BELLEK ATLANDI (RAM <= 1 GiB)') or not all(
            ATLAMA.match(s) for s in ('ATLANDI (QEMU yok)', 'qemu yok, atlandı', 'Skipped')):
        raise AssertionError('Kapı atlaması ile bellek hücresi karıştı')
    print('Kesinti, kırmızı, bağımsız iş, atlama ve tekrar OK')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sec = p.add_mutually_exclusive_group(required=True)
    sec.add_argument('--denetle', action='store_true')
    sec.add_argument('--adet', type=int)
    sec.add_argument('--esleme', action='store_true')
    a = p.parse_args()
    if a.esleme:
        print(esleme(), end='')
        return 0
    baglar = plan()
    if a.denetle:
        denetle()
        return 0
    if a.adet < 1:
        p.error('Adet pozitif olmalı')
    import fcntl
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=KOK):
        p.error('Aynı girdilerle sürdürmek için temiz çalışma ağacı gerekli')
    kimlik = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=KOK, text=True).strip()
    d = KOK/'build/genis109'/kimlik
    d.mkdir(exist_ok=True, parents=True)
    with (d.parent/'kilit').open('a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        return ilerle(d, baglar, a.adet)


if __name__ == '__main__':
    raise SystemExit(main())
