"""Dalga 123. Depo kökünden, 2 GiB systemd kapsamında seri çalıştırılır."""
import argparse
import csv
import os
import statistics
import tempfile
import json
from pathlib import Path
import re
import subprocess
import time


DENEY = True


def bellek():
    if not DENEY or not Path('/proc/meminfo').is_file():
        return
    while int(re.search(r'MemAvailable:\s+(\d+)', Path('/proc/meminfo').read_text())[1]) < 10485760:
        time.sleep(5)


def dokum(derleyici, yol):
    bellek()
    sonuc = subprocess.run([derleyici, '--checkdump', yol], capture_output=True,
                           check=True, timeout=120)
    veri = sonuc.stdout.decode('utf-8')
    if not re.fullmatch(r'OK\r?\n|(?:[A-Z][A-Za-z0-9_]*\t\d+\t\d+\r?\n)+', veri):
        raise ValueError((yol, sonuc.stderr[:200], veri[:200]))
    return [veri, sonuc.stderr.hex()]


def tara(derleyici, hedef, taban):
    dosyalar = subprocess.check_output(['git', 'ls-files', '-z', '*.kem']).decode().split('\0')[:-1]
    once = json.loads(taban.read_text(encoding='utf-8')) if taban else {}
    if taban and (not once or not once.keys() <= set(dosyalar)):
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
    print(len(veri), 'dosya, kabul', sum(v[0].strip() == 'OK' for v in veri.values()), 'süre', time.monotonic()-bas)


KORPUS = Path('test/tani_korpus123')


def denetle(derleyici, yol, kabul):
    bellek()
    sonuc = subprocess.run([derleyici, '--check', yol], capture_output=True, timeout=120)
    hata = sonuc.stderr.decode('utf-8', errors='replace')
    if sonuc.returncode != (0 if kabul else 1) or ('hata[' in hata) != (not kabul):
        raise ValueError((yol, sonuc.returncode, hata[:300]))
    for ileti in re.findall(r'^hata\[\w+\]: (.*)$', hata, re.M):
        if '?' in ileti:   # çözülemeyen tip iletide görünmez
            raise ValueError((yol, ileti))
    return hata


def iste(kosul, yol):
    if not kosul:
        raise ValueError(f'Beklenen tanı sağlanmadı: {yol}')


def ornekler(derleyici, oneriler):
    dosyalar = sorted(Path('docs/drivers/codex123').glob('*.kem'))
    iste(len(dosyalar) == 57, 'öneri örneklerinin sayısı')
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
        if no == '1' and ad in {'ic', 'cakisma'}:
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
            if ad in {'karisik01', 'karisik02', 'sinir'}:
                iste('yazım yanlışı da olabilir' in h, yol)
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
        if no == '4':
            iste(kabul or 'hata[T002]' in h, yol)
            aday = {'degistir': 'sayım', 'sil': 'sayım', 'ekle': 'sayım',
                    'turkce': 'işlem', 'islev': 'hesapla'}
            oneri = re.findall(r'`(\w+)` mi demek istediniz\?', h)
            iste(oneri == ([aday[ad]] if ad in aday else []), yol)
        if no == '5':
            cift = {'yerel': ('tam32', 'metin'), 'alan': ('tam32', 'metin'),
                    'arguman': ('metin', 'tam32'), 'atama': ('tam32', 'mantıksal')}
            if ad in cift:
                a, b = cift[ad]
                iste(f'beklenen {a}, bulunan {b}' in h, yol)
            iste('?' not in h, yol)
    iste(len([ad for n, ad in liste if ad.startswith('karisik')]) == 12, 'karışık')
    iste(set(oneriler) <= {n for n, _ in liste}, "öneri numaraları")
    print(f'TANI123 OK {len(liste)} örnek, {len(ilk(derleyici))} ilk deneme satırı')


def inceleme(derleyici):
    """Parçalar dahil, tek dosya denetiminde insan ve makine kararları uyuşmalı."""
    dosyalar = sorted(Path().glob('test/inceleme/*/*.kem'))
    iste(dosyalar, 'inceleme')
    for yol in dosyalar:
        veri = dokum(derleyici, yol)[0]
        h = denetle(derleyici, yol, veri.strip() == 'OK')
        # İnsan çıktısı tekrarları birleştirebilir. İlk kod ve konum yine görünmeli.
        if veri.strip() != 'OK':
            kod, sat, sut = veri.splitlines()[0].split('\t')
            iste(re.search(rf'hata\[{kod}\]: [^\n]*\n +--> [^\n]+:{sat}:{sut}\r?$', h, re.M), yol)
    print(f'TANI123 {len(dosyalar)} inceleme dosyasında karar ve ilk tanı eşit')


def ilk(derleyici):
    """İlk denemenin aynı satır ve kodundaki yinelenen tanıları bir kez say."""
    ornekler = set(Path('test/tani_korpus123').glob('*.kem'))
    ornekler.update(Path().glob('test/tani_korpus123/test/ornekler/gunluk122/*/*.kem'))
    iletiler = {}
    for yol in sorted(ornekler):
        h = denetle(derleyici, yol, False)
        for kod, metin, f, sat in re.findall(
                r'^hata\[(\w+)\]: ([^\r\n]*)\r?\n +--> (.+?):(\d+):\d+', h, re.M):
            if Path(f) == yol:
                iletiler.setdefault((yol, sat, kod), metin)
        for s in h.splitlines():
            if s.startswith('Modülü düzelttikten sonra'):
                for kod, ad, sat, sut in re.findall(
                        r'(T\d+) (\S+) ' + re.escape(str(yol)) + r':(\d+):(\d+)', s):
                    iletiler.setdefault((yol, sat, kod),
                                        f'Modülü düzelttikten sonra bu adları denetleyin: {kod} {ad} {sat}:{sut}')
    sonuc = {}
    with (KORPUS / 'ilk.tsv').open(encoding='utf-8', newline='') as f:
        satirlar = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        next(satirlar)
        for ad, no, kod, dosya, sat, kaynak in satirlar:
            yol = KORPUS / dosya
            iste(yol.read_text(encoding='utf-8').splitlines()[int(sat) - 1].strip() == kaynak, yol)
            sonuc[ad, no, kod] = iletiler.pop((yol, sat, kod))
    iste(len(sonuc) == 39 and not iletiler, ('ilk.tsv', iletiler))
    return sonuc


def tablo(derleyici):
    once = ilk('build/codegen')
    sonra = ilk(derleyici)
    print('| İlk konum | Kod | Önce | Sonra |')
    print('|---|---|---|---|')
    for k, eski in once.items():
        program, sat, kod = k
        print(f'| {program}:{sat} | {kod} | `{eski}` | `{sonra[k]}` |')


def boz(derleyici, taban):
    """Kabul edilmiş bağımsız korpus dosyalarında her yerel adın son kullanımını boz."""
    say = onerilen = yanlis = 0
    kucult = str.maketrans('ışğüöçİŞĞÜÖÇ', 'isguocISGUOC')
    with tempfile.TemporaryDirectory(dir='build') as dizin:
        f = Path(dizin) / 'boz.kem'
        for yol, (dok, _) in sorted(taban.items()):
            if Path(yol).parts[:2] != ('test', 'cg_korpus') or dok != 'OK\n':
                continue
            s = Path(yol).read_text(encoding='utf-8')
            if re.search(r'\bkullan\b', s):
                continue
            adlar = sorted(set(re.findall(r'\bdeğişken\s+([^\W\d]\w{3,})\b', s)))
            for ad in adlar:
                yer = list(re.finditer(rf'(?<![.:])\b{re.escape(ad)}\b', s))
                if len(yer) < 2:
                    continue
                m = yer[-1]
                bas = ad.translate(kucult)
                for bozuk in [bas + 'z', bas[:-1] + ('z' if bas[-1] != 'z' else 'y'), bas[:-1]]:
                    if len(bozuk) < 4 or re.search(rf'\b{bozuk}\b', s):
                        continue
                    f.write_text(s[:m.start()] + bozuk + s[m.end():], encoding='utf-8', newline='')
                    sat = s.count('\n', 0, m.start()) + 1
                    sut = len(s[:m.start()].split('\n')[-1].encode()) + 1
                    if f'T002\t{sat}\t{sut}\n' not in dokum(derleyici, f)[0]:
                        continue
                    h = denetle(derleyici, f, False)
                    say += 1
                    aday = re.search(rf'hata\[T002\]: [^\n]*: {bozuk}\n  `(\w+)` mi demek istediniz\?', h)
                    if aday:
                        onerilen += 1
                        if aday[1] != ad:
                            yanlis += 1
                            print(yol, sat, ad, bozuk, aday[1])
    iste(say and onerilen, 'bozma')
    print(f'{say} T002, {onerilen} öneri, {yanlis} yanlış, %{100 * yanlis / onerilen:.2f}')


def kapsam(derleyici, taban):
    say = bilinen = korpus = cift = 0
    for yol, (dok, _) in taban.items():
        if not re.search(r'^T001\t', dok, re.M):
            continue
        h = denetle(derleyici, yol, False)
        for ileti in re.findall(r'^hata\[T001\]: (.*)$', h, re.M):
            iste('?' not in ileti, yol)
            var = 'beklenen ' in ileti and ', bulunan ' in ileti
            say += 1
            bilinen += var
            if Path(yol).parts[:2] == ('test', 'check_korpus'):
                korpus += 1
                cift += var
            print(yol, ileti, sep='\t')
    iste(cift > 0, 'T001')
    print(f'T001 tümü {bilinen}/{say}, check_korpus {cift}/{korpus}')


def kabuk(derleyici, kontrol, tekrar, betik):
    """UEFI betiğinin yalnız kaynak birleştirmesini ve kabul denetimini yinele."""
    tarif = betik.read_text(encoding='utf-8')
    rt = re.search(r'^RT="([^"]+)"', tarif, re.M)[1].split()
    rt += re.search(r'RT="\$RT ([^"]*kem_tahliye.kem)"', tarif)[1].split()
    rt += re.search(r'kem_os_x86_kabuk.kem\) RT="\$RT ([^"]+)"', tarif)[1].split()
    rt.append(str(Path('test') / 'ornekler' / 'kem_os_x86_kabuk.kem'))
    olcum = [[], []]
    with tempfile.TemporaryDirectory(dir='build') as dizin:
        hedef = Path(dizin) / 'comb.kem'
        hedef.write_bytes(b''.join(Path(f).read_bytes() for f in rt))
        subprocess.run(['python3', betik.with_name('x86_heap_bagla.py'), hedef], check=True)
        for i in range(tekrar):
            for j in (i % 2, 1 - i % 2):
                cg = (kontrol, derleyici)[j]
                bellek()
                komut = [cg, '--check', '--mimari', 'x86_64-none', '--tahliye', hedef]
                bas = time.monotonic()
                with subprocess.Popen(komut, stdout=subprocess.DEVNULL) as islem:
                    _, durum, r = os.wait4(islem.pid, 0)
                    islem.returncode = os.waitstatus_to_exitcode(durum)
                    iste(islem.returncode == 0, cg)
                t = r.ru_utime + r.ru_stime
                gecen = time.monotonic() - bas
                olcum[j].append((gecen, t, r.ru_maxrss))
                print(cg, gecen, t, r.ru_maxrss, flush=True)
    asan = []
    for i, etiket in enumerate(['Geçen (s)', 'CPU (s)', 'RSS (KiB)']):
        a, b = [statistics.median(v[i] for v in z) for z in olcum]
        print(etiket, a, b, 100 * (b / a - 1))
        if b > 1.01 * a:
            asan.append(etiket)
    iste(not asan, '%1 sınırı aşıldı ' + ', '.join(asan))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('hedef', type=Path, nargs='?')
    p.add_argument('--ornekler', action='store_true')
    p.add_argument('--oneri', nargs='+', default=[])
    p.add_argument('--taban', type=Path)
    p.add_argument('--boz', action='store_true')
    p.add_argument('--kapsam', action='store_true')
    p.add_argument('--tablo', action='store_true')
    p.add_argument('--kabuk', type=Path, help='UEFI betiğinden kaynak sırasını oku')
    p.add_argument('--kontrol', default='build/codegen')
    p.add_argument('--tekrar', type=int, default=5)
    a = p.parse_args()
    # Köprünün olağan CI koşusu küçük bellekli makinelerde de çalışır.
    DENEY = not a.ornekler
    if a.kabuk:
        kabuk(a.derleyici, a.kontrol, a.tekrar, a.kabuk)
    elif a.tablo:
        tablo(a.derleyici)
    elif a.boz or a.kapsam:
        if not a.taban:
            p.error('--taban gerekli')
        (boz if a.boz else kapsam)(a.derleyici, json.loads(a.taban.read_text(encoding='utf-8')))
    elif a.ornekler:
        ornekler(a.derleyici, a.oneri)
        inceleme(a.derleyici)
    elif a.hedef:
        tara(a.derleyici, a.hedef, a.taban)
    else:
        p.error('Döküm dosyası veya --ornekler gerekli')
