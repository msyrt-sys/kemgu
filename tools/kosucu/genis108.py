"""G191 için yalnız tekil hedefleri ölç. Günlükleri her kapının sonunda kapat."""
import argparse
from pathlib import Path
import os
import re
import signal
import subprocess
import time


def hedefler():
    # Soru kipinde boş bir hedef kullan. Özyinelemeli tarifler çalışmasın.
    p = subprocess.run(['make', '--eval=d108_bos:;@:', '-qp', 'd108_bos'],
                       env=dict(os.environ, LC_ALL='C'), capture_output=True)
    if p.returncode not in (0, 1):
        raise RuntimeError(p.stderr)
    s = p.stdout.decode()
    gruplar = re.findall(r'^D84_(?:TEMEL|BIRIM|MASA|UYGULAMA) := (.*)', s, re.M)
    if len(gruplar) != 4:
        raise ValueError("D84 listeleri eksik")
    kok = set(re.findall(r'^(calistir_\w+):', s, re.M))
    alt = set(' '.join(gruplar).split())
    ek = re.search(r'^test_surucu_genis: (.*?) \|', s, re.M)[1].split()
    kapilar = {k for k in alt if k.startswith('dalga') or k in kok} | set(ek)
    assert len([a for a in kapilar if a.startswith('dalga')]) >= 280
    assert len([a for a in kapilar if a.startswith('calistir_')]) >= 31
    return sorted(kapilar)


def olc(hedef, dosya, sinir):
    if not re.fullmatch(r'dalga\d+-[\w-]+|calistir_\w+|olcum104_iki_mimari', hedef):
        raise ValueError(hedef)
    bas = time.monotonic()
    with dosya.open('wb') as f:
        p = subprocess.Popen(['make', '-j1', '-f', 'Makefile', '-f', 'tests/drivers/Makefile.drivers', hedef],
                             start_new_session=True, stdout=f, stderr=subprocess.STDOUT,
                             env=dict(os.environ, KEMGU_ELF_ONBELLEK='1', UEFI_ACILIS_ISCISI='1'))
        try:
            rc = p.wait(timeout=sinir)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            rc = 124
    satirlar = dosya.read_text(encoding='utf-8', errors='replace').splitlines()
    son = next((s.strip() for s in reversed(satirlar) if s.strip() and 'Leaving directory' not in s), '')
    return [hedef, str(rc), f'{time.monotonic()-bas:.2f}', son.replace('\t', ' ')]


def kos(diger=None):
    # İkinci kopya sona yakın kapılardan başlar. Ortak başlangıç ilk tablonun
    # dizininde ayrıca korunur. Her çalışanın derleme ağacı ve günlüğü ayrıdır.
    bas = time.time()
    if diger:
        bas = (diger/'baslangic').stat().st_mtime
    bitis = time.monotonic()+5*3600-max(0, time.time()-bas)
    dizin = Path('build/genis108')
    dizin.mkdir(exist_ok=True)
    sira = (diger or dizin)/'alinan'
    sira.mkdir(exist_ok=True)
    sorun = 0
    with (dizin/'olcum.tsv').open('x', encoding='utf-8') as f:
        (dizin/'baslangic').touch()
        print('kapı\trc\tsn\tson satır', file=f, flush=True)
        liste = hedefler()
        for ad in reversed(liste) if diger else liste:
            # Her iki çalışan da aynı dosyayı atomik olarak ayırmayı dener.
            if diger and (diger/(ad+'.log')).exists():
                continue
            try:
                (sira/ad).touch(exist_ok=False)
            except FileExistsError:
                continue
            kalan = bitis-time.monotonic()
            if kalan <= 0:
                raise TimeoutError('Beş saat doldu')
            satir = olc(ad, dizin/(ad+'.log'), min(900, kalan))
            print(*satir, sep='\t', file=f, flush=True)
            sorun += satir[1] != '0'
    return int(sorun != 0)


def birlestir(dosyalar):
    # İlk sonucu sakla. Tekrarları raporda ayrıca belirt, ilk kırmızıyı örtme.
    tablo = {}
    for dosya in dosyalar:
        satirlar = dosya.read_text(encoding='utf-8').splitlines()
        if satirlar[0] != 'kapı\trc\tsn\tson satır':
            raise ValueError(dosya)
        kok = str(dosya.resolve().parents[2])+'/'
        for satir in satirlar[1:]:
            ad, rc, sn, son = satir.split('\t')
            if ad in tablo:
                raise ValueError('Çift ölçüm '+ad)
            tablo[ad] = (rc, sn, son.replace(kok, '').strip() or '(çıktı yok)')
    fark = set(hedefler()) ^ set(tablo)
    if fark:
        raise ValueError('Kapı kümesi farklı '+str(sorted(fark)))
    print('kapı\trc\tsn\tson satır')
    for ad in sorted(tablo):
        print(ad, *tablo[ad], sep='\t')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    kip = p.add_mutually_exclusive_group()
    kip.add_argument('--diger', type=Path, help='Ayrı ağaçtaki ilk çalışanın build/genis108 dizini')
    kip.add_argument('--birlestir', type=Path, nargs='+', help='Ölçüm tablolarını denetle ve birleştir')
    a = p.parse_args()
    if a.birlestir:
        birlestir(a.birlestir)
    else:
        raise SystemExit(kos(a.diger))
