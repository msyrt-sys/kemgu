"""Depo kökünde tabanın kod, üretim yeri ve kullanıcı metni envanteri."""
from collections import defaultdict
from pathlib import Path
import html
import json
import re
import sys

from tani_dizini import KOD, nedenler, tani_metinleri

DIZIN = Path('docs/drivers/codex136')
KAYNAK = Path('selfhost/codegen.kem')


def oku(yol):
    with Path(yol).open(encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


def ornekler(olcum):
    aday = defaultdict(list)
    for yol, (_, iletiler, _) in olcum.items():
        for kod, ileti in iletiler:
            aday[kod].append((Path(yol).stat().st_size, yol, ileti))
    return {k: min(v)[1] for k, v in aday.items()}


def envanter(ornek):
    metin = tani_metinleri()
    neden = nedenler()
    kaynak = oku(KAYNAK).splitlines()
    yer = defaultdict(list)
    satir = {}
    for no, s in enumerate(kaynak, 1):
        kodlar = re.findall(rf'"({KOD})"', s.partition('//')[0])
        for kod in set(kodlar) & metin.keys():
            if f'metin_esit(k, "{kod}") {{ ver "' in s:
                satir[kod] = no
            else:
                yer[kod].append(no)
    belge = {k: html.unescape(m) for k, m in re.findall(
        rf'^\| ({KOD}) \| <code>(.*?)</code> \|', oku('belgeler/dil/tani.md'), re.M)}
    if belge != metin or metin.keys() != satir.keys():
        raise ValueError('Dizin ve kaynak ayrıştı: ' + str(set(belge.items()) ^ set(metin.items())))
    yield 'kod\tileti\ttablo satırı\tkod geçen satırlar (yorum ve tablo hariç)\tbelgede neden sayısı\törnek'
    for k, m in sorted(metin.items()):
        yield '\t'.join([k, m, str(satir[k]), ','.join(map(str, yer[k])), str(len(neden[k])), ornek[k]])


def yan_metin():
    # Kodlu iletiler dışında kalan basım yollarını da görünür tut.
    yield 'satır\tişlev\tifade'
    islev = ''
    devam = False
    for n, s in enumerate(oku(KAYNAK).splitlines(), 1):
        if s.startswith('işlev '):
            islev = s.split('(')[0].split()[1]
        if s.strip().startswith('//'):
            continue
        if (devam or 'yb(92); yaz_str("00")' in s and 'yaz_str("' in s.split('yb(92)')[0]
                or 'yaz_str("  ; HATA:' in s
                or 'yaz_str("OK: ' in s or 'yaz_str("HATA: ' in s
                or re.search(r'\b(yazdir_hata|ls_hata|lj_hata|tani_ek|tani_ek_alan|hatali_ekle|bag_tani|cli_hata)\(', s)
                or 'p.yuk_neden =' in s or 'p.ek_ad,' in s
                or islev in {'kaynak_yok', 'tani_iletisi', 'goz_cagri_eki', 'esit_tani', 'parse_hata_konum',
                              'esitlik_onerisi', 'esitlik_eki', 'tani_tip_cifti', 'tani_yakin_ad'}
                and '"' in s):
            yield f'{n}\t{islev}\t{s.strip()}'
            devam = s.partition('//')[0].rstrip().endswith((',', '('))


def denetle(yaz=False):
    yol = DIZIN / 'envanter.tsv'
    if yaz:
        veri = json.loads(oku('build/oneri/taban.json'))
        ornek = ornekler(veri)
        ornek.update(dict(P072='işlev f(){ + 130 açan ve 131 kapatan süslü ayraç',
                          L011='ulaşılamıyor (ham_basi_mi)', P000='yedek (çağrı yok)',
                          T015='üretici yok', T023='üretici yok'))
    else:
        ornek = {s.split('\t')[0]: s.split('\t')[-1] for s in oku(yol).splitlines()[1:]}
    for dosya, satirlar in [(yol, envanter(ornek)), (DIZIN / 'ekler.tsv', yan_metin())]:
        metin = '\n'.join(satirlar) + '\n'
        if yaz:
            dosya.write_text(metin, encoding='utf-8', newline='')
        elif oku(dosya) != metin:
            raise ValueError(f'{dosya} güncel değil')
        print(dosya, len(metin.splitlines()) - 1)
    for ad in ornek.values():
        if ad.endswith('.kem') and not Path(ad).is_file():
            raise ValueError(f'Örnek bulunamadı: {ad}')


if __name__ == '__main__':
    denetle(sys.argv[1:] == ['--yaz'])
