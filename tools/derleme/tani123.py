"""Dalga 123. Depo kökünden, 2 GiB systemd kapsamında seri çalıştırılır."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import time


def bellek():
    if not Path("/proc/meminfo").is_file():
        return
    while int(re.search(r'MemAvailable:\s+(\d+)', Path('/proc/meminfo').read_text())[1]) < 10485760:
        time.sleep(5)


def dokum(derleyici, yol):
    bellek()
    sonuc = subprocess.run([derleyici, '--checkdump', yol], capture_output=True,
                           check=True, timeout=120)
    veri = sonuc.stdout.decode('utf-8')
    if not re.fullmatch(r'OK\n|(?:[A-Z][A-Za-z0-9_]*\t\d+\t\d+\n)+', veri):
        raise ValueError((yol, sonuc.stderr[:200], veri[:200]))
    return [veri, sonuc.stderr.hex()]


def tara(derleyici, hedef, taban):
    dosyalar = subprocess.check_output(['git', 'ls-files', '-z', '*.kem']).decode().split('\0')[:-1]
    once = json.loads(taban.read_text(encoding='utf-8')) if taban else {}
    if taban and not once.keys() <= set(dosyalar):
        raise ValueError('Tabandan dosya eksildi')
    veri = {}
    bas = time.monotonic()
    for i, yol in enumerate(dosyalar, 1):
        if yol not in once and taban:
            once[yol] = dokum('build/codegen', yol)
        veri[yol] = dokum(derleyici, yol)
        if taban and veri[yol] != once[yol]:
            raise ValueError((yol, once[yol][:500], veri[yol][:500]))
        if i % 250 == 0:
            print(i, yol, round(time.monotonic()-bas, 2), flush=True)
    hedef.write_text(json.dumps(veri, ensure_ascii=False), encoding='utf-8', newline='')
    print(len(veri), 'dosya, kabul', sum(v[0] == 'OK\n' for v in veri.values()), 'süre', time.monotonic()-bas)



ORNEK = Path('docs/drivers/codex123')
KORPUS = Path('test/tani_korpus123')


def denetle(derleyici, yol, kabul):
    bellek()
    sonuc = subprocess.run([derleyici, '--check', yol], capture_output=True, timeout=120)
    hata = sonuc.stderr.decode('utf-8', errors='replace')
    if sonuc.returncode != (0 if kabul else 1) or ('hata[' in hata) == kabul:
        raise ValueError((yol, sonuc.returncode, hata[:300]))
    return hata


def iste(kosul, yol):
    if not kosul:
        raise ValueError(f'Beklenen tanı sağlanmadı: {yol}')


def ornekler(derleyici, oneriler):
    dosyalar = sorted(Path('docs/drivers/codex123').glob('*.kem'))
    liste = {}
    for yol in dosyalar:
        no, ad = yol.stem.split('_', 2)[1:]
        kabul = ad in {'don', 'iyi', 'dogru', 'olumlu'}
        h = denetle(derleyici, yol, kabul)
        liste[no, ad] = h
        if ad.startswith('karisik'):
            iste('hata[T040]' in h, yol)
        if no not in oneriler:
            continue
        if no == '1' and ad == 'ic':
            iste(h.count('hata[T040]') == 2 and 'eksik123.kem bulunamadı' in h
                 and 'bozuk.kem ayrıştırılamadı' in h and 'düzeltin: 2' in h, yol)
        if no == '1' and ad == 'dongu':
            iste('hata[T051]' in h and 'giriş dosyasına dönüyor' in h, yol)
        if no == '2':
            if ad in {'karisik02', 'karisik05', 'karisik06'}:
                iste('hata[T002]' in h and 'T002 aranan ' in h, yol)
            if ad == 'karisik01':
                iste('T002 yanlıs ' in h and 'T002 aranan ' in h, yol)
            if ad in {'karisik03', 'karisik04'}:
                iste('T002 aranan ' not in h and ('eksk' if ad.endswith('3') else 'yanlıs') in h, yol)
            if ad == 'sinir':
                iste('T007 oku ' in h and 'T031 Kayip ' in h, yol)
        if no == '3':
            metinler = {
                'p010': ['Halka<T>', 'Halka { … }'], 'p319': ["'>='", 'boşluk'],
                'p220': ["'=>'", 'Koşulu'], 'p051': ['Özellik', 'kaldırın'],
                'p046': ['ayrılmıştır', 'uygula'], 'alan': ['Alıcının tipini'],
                't007': ["'boy'", 'özellik sınırını', 'Çizilebilir'],
            }
            for metin in metinler.get(ad, []):
                iste(metin in h, yol)
            if ad == 'diger':
                iste('tip yazımı' not in h, yol)
        if no == '3b':
            isaret = {'iki': 'â', 'uc': '€', 'dort': '🙂', 'ardisik': 'â🙂€', 'ascii': '$', 'dogru': ''}
            satirlar = [s for s in h.splitlines() if s.startswith('hata[L013]')]
            iste(''.join(s[-1] for s in satirlar) == isaret[ad], yol)
    iste(len([ad for n, ad in liste if ad.startswith('karisik')]) == 12, 'karışık')
    iste(set(oneriler) <= {n for n, _ in liste}, "öneri numaraları")
    print(f'TANI123 OK {len(liste)} örnek')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('hedef', type=Path, nargs='?')
    p.add_argument('--ornekler', action='store_true')
    p.add_argument('--oneri', nargs='+', default=[])
    p.add_argument('--taban', type=Path)
    a = p.parse_args()
    if a.ornekler:
        ornekler(a.derleyici, a.oneri)
    elif a.hedef:
        tara(a.derleyici, a.hedef, a.taban)
    else:
        p.error('Döküm dosyası veya --ornekler gerekli')
