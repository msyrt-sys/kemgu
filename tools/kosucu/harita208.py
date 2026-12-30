"""Ölçüm dökümünden kapı, kaynak, bağımlılık ve tekrar haritası çıkar."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from bellek import tablo_oku
from kabul import agirliklar, istek
from kayit_denetimi import alt_make_ulasimi
from make_tarifleri import onkosul_agaci, tarifleri_oku
from rapor import bagimlilik_zinciri
from siniflar import KOK
from sureler import tohum_sureleri
from takim182 import ARM, oku


def sureleri_topla(kayitlar):
    toplam = Counter()
    for k in kayitlar:
        toplam[k.ad] += k.sure
    # 182 öncesi üç üretimden ikisi zaten alt make sürelerinin içinde.
    if sum(k.ad == ARM for k in kayitlar) == 3 * 192 and 'calistir_masa141' in toplam:
        toplam[ARM] /= 3
    return toplam


def harita(tarifler, dokum, profil, *, alt=None):
    plan, bellek = agirliklar(), tablo_oku()
    tohum = tohum_sureleri()['yerel']
    agirlik = {ad: sn for ad, (_, _, sn) in plan.items() if sn}
    sureler = {**tohum, **agirlik, **dokum}
    kok = onkosul_agaci(tarifler, 'test_tumu')
    agac = alt_make_ulasimi(tarifler, alt) if alt else kok
    def tarif(ad):
        return tarifler[ad] if ad in kok else alt[ad]
    kapilar = {ad for ad in agac if ad.startswith('calistir_') or
               (tarif(ad).komut and not ad.startswith('build') and ad != 'test_tumu')}
    for ad in sorted(kapilar):
        pay, mib = istek(ad, plan, bellek)
        on = sorted(set(tarif(ad).onkosullar) & kapilar)
        if not tarif(ad).komut:
            kaynak, sn = 'şemsiye', 0
        else:
            sn = sureler.get(ad)
            kaynak = ('kayıt' if ad in dokum else '182' if ad in agirlik else
                      'tohum' if ad in tohum else 'eksik')
        cpu = profil.get(ad, {}).get('cpu_sn')
        duvar = profil.get(ad, {}).get('olcum_sn')
        yield ad, sn, pay, mib, kaynak, cpu, duvar, 'kök' if ad in kok else 'alt', ' '.join(on)


def tekrarlar(yol):
    say = defaultdict(Counter)
    for satir in yol.read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.search(r'(CEKIRDEK|KULLANICI_ELF)_ONBELLEK (isabet|derlendi) ([0-9a-f]+)', satir)
        if m:
            say[m[1], m[2]][m[3]] += 1
        if m := re.search(r'Süreç OVMF (\S+) #\d+: tek açılış', satir):
            say['OVMF', 'senaryo'][m[1]] += 1
    for (tur, islem), adet in sorted(say.items()):
        print(tur, islem, sum(adet.values()), 'tekil', len(adet), 'tekrar',
              sum(adet.values()) - len(adet), 'en sık', adet.most_common(3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dokum', type=Path, nargs='*')
    p.add_argument('--profil', type=Path)
    p.add_argument('--gunluk', type=Path)
    p.add_argument('--sonra', type=Path, help='Yeni sürümün tekil ölçümleri (zaman.tsv)')
    p.add_argument('--tsv', type=Path)
    a = p.parse_args()
    t = tarifleri_oku(KOK)
    veri = {}
    for yol in a.dokum:
        satirlar = oku(yol)
        veri.update(sureleri_topla(satirlar))
        print(yol.name, len(satirlar), 'tarif, hata', sum(k.kod != 0 for k in satirlar),
              'duvar', round(max(k.son for k in satirlar)-min(k.bas for k in satirlar), 3))
    sonra = {}
    if a.sonra:
        yeni = oku(a.sonra)
        if any(k.kod for k in yeni):
            p.error('Başarısız tarif yeni süre olamaz')
        sonra = sureleri_topla(yeni)
    profil = json.loads(a.profil.read_text(encoding='utf-8')) if a.profil else {}
    alt = tarifleri_oku(KOK, 'Makefile', 'tests/drivers/Makefile.drivers')
    tablo = sorted(harita(t, veri, profil, alt=alt), key=lambda s: -(s[1] or 0))
    sure = {ad: sn for ad, sn, *_ in tablo if sn is not None}
    print(len(tablo), 'hedef, eksik', [s[0] for s in tablo if s[1] is None])
    print('Kritik yol', bagimlilik_zinciri(t, {k: v for k, v in sure.items() if k in t}))
    for satir in tablo[:30]:
        print(*satir, sep='\t')
    if a.tsv:
        with a.tsv.open('w', encoding='utf-8', newline='') as f:
            print('hedef\tsn\tpay\tMiB\tkaynak\tCPU_sn\tölçüm_sn\tkatman\tönkoşullar\tsonra_sn', file=f)
            for ad, sn, *satir in tablo:
                print(ad, '-' if sn is None else f'{sn:.6f}',
                      *('-' if x is None else x for x in satir),
                      f'{sonra[ad]:.6f}' if ad in sonra else '-', sep='\t', file=f)
    if a.gunluk:
        tekrarlar(a.gunluk)


if __name__ == '__main__':
    main()
