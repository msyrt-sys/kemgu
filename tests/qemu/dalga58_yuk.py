"""Kök tarama listesi dışındaki Dalga 58 ve 59 sürücü kapılarını aynı yükle ölç."""
import argparse
from contextlib import ExitStack
import csv
import os
from pathlib import Path
import re
import tempfile

from dalga48_yuk import ATLAMA, KOK, cpu_mesgul, kapi_kos, yuk_konuklari

# Her ifade bir kez görülmeli.
KAPILAR = {
    'dalga59-g6': [('G6 şablon .* OK$', 1), ('OK$', 3)],
    'dalga59-ek': [(rf'CHATGPT_DOGRULA OK tests/drivers/uygulama/t1_{ad}_test[.]kem$', 1)
                   for ad in ('kutu', 'baglanti', 'olcum')],
    'dalga59-html': [(rf'CHATGPT_DOGRULA OK tests/drivers/uygulama/t1_{ad}_test[.]kem$', 1)
                     for ad in ('html', 'dom', 'dokum', 'bulanik')],
    'dalga59-css': [(rf'CHATGPT_DOGRULA OK tests/drivers/uygulama/t1_{ad}_test[.]kem$', 1)
                    for ad in ('css', 'sec', 'stil', 'hesap', 'css_bulanik')],
    'dalga59-envanter': [('codegen T1 [0-9]+ kaynak sıfır tavan OK$', 1)],
    'dalga58-pxe': [(rf'codegen {kip} [0-9.]+ sn OK$', 1)
                    for kip in ('saglam', 'imza', 'imzasiz', 'govde', 'usb', 'ilk', 'isabet', 'onar', 'eski', 'koru')],
    'dalga58-g6': [('G6 şablon .* OK$', 1), ('OK$', 1)],
    'calistir_dalga29_bmp': [('QMP ekranı: 24 bit dolgu', 1)],
    'calistir_dalga29_ciz': [('QMP ekranı: çizgi, kırpma', 1)],
    'calistir_dalga31_x86': [('İlk kare, puan, QMP yön değişimi', 1)],
    'calistir_dalga34_x86': [('Tablo grafiği: negatif, pozitif', 1)],
    'calistir_dalga35_gezgin': [('GEZGIN PENCERE OK', 1)],
    'dalga42-cizim': [('DALGA42 CIZIM OK 12 kare', 1)],
    'dalga43-galeri': [('DALGA43 GALERİ OK', 1)],
    'dalga45-profil': [('DALGA45 PROFIL OK 12 kare', 1)],
    'dalga51-acpi': [(kip + ' / ', 1) for kip in ('yok', 'bozuk', 'var')],
    'dalga56-oz': [('D56 OZ build/codegen ', 1)],
    'dalga57-arm-oz': [('ARM57 ÖZ build/codegen ', 1)],
}


def tam(ad, cikti):
    return not ATLAMA.search(cikti) and all(
        len(re.findall('^' + desen, cikti, re.M)) == n for desen, n in KAPILAR[ad])


def tara(kapilar):
    os.chdir(KOK)
    cpular = sorted(os.sched_getaffinity(0))[:2]
    if len(cpular) != 2:
        raise SystemExit('İki kullanılabilir CPU gerekli')
    sabitle = ['taskset', '-c', ','.join(map(str, cpular))]
    ortam = {**os.environ, 'KEMGU_YUK_TARAMASI': '1', 'KEMGU_ELF_ONBELLEK': '1',
             'PYTHONDONTWRITEBYTECODE': '1'}
    for anahtar in ('MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'KOSUCU'):
        ortam.pop(anahtar, None)
    dizin = Path(tempfile.mkdtemp(dir='build', prefix='d58-yuk-'))
    print(dizin, cpular, flush=True)
    hata = 0
    with ExitStack() as yonetim:
        yuk = yuk_konuklari(yonetim, sabitle, dizin, 2)
        if cpu_mesgul(cpular) < .90:
            raise SystemExit('Başlangıç yükü doğrulanamadı')
        f = yonetim.enter_context((dizin / 'turlar.tsv').open('w', encoding='utf-8', newline=''))
        yaz = csv.writer(f, delimiter='\t')
        yaz.writerow(('kapı', 'make', 'süre_sn', 'doluluk', 'yük', 'tam'))
        for ad in kapilar:
            log = dizin / (ad + '.log')
            komut = [*sabitle, 'make', '-j1', '-f', 'tests/drivers/Makefile.drivers', ad]
            if ad == 'calistir_dalga31_x86':
                komut.append('DALGA31_X86=yilan')
            if ad == 'calistir_dalga34_x86':
                komut.append('DALGA34_X86=tablo_grafik')
            rc, sure, oran = kapi_kos(komut, ortam, log, cpular)
            canli = all(p.poll() is None for p in yuk) and oran >= .90
            uygun = tam(ad, log.read_text(encoding='utf-8', errors='replace'))
            satir = (ad, rc, round(sure, 2), round(oran, 3), canli, uygun)
            yaz.writerow(satir)
            f.flush()
            print(*satir, flush=True)
            hata |= int(bool(rc) or not canli or not uygun)
            if not canli:
                break
    return hata


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kapi', choices=KAPILAR, action='append', help='Yalnız seçilen kapılarda birer tur')
    raise SystemExit(tara(dict.fromkeys(p.parse_args().kapi or KAPILAR)))
