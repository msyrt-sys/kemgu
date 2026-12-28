"""Derleyicinin iletileri `docs/drivers/codex136/kural.md` kurallarına uyuyor mu: kaynaktaki tablo ve örnek programlar.

`--olcum` (olc136.py çıktısı) verilirse izlenen bütün programların iletileri de denetlenir."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess

from envanter136 import KOD, oku
from olc136 import bellek, insan, programlar

HARF = re.compile('[çğıöşüÇĞİÖŞÜ]')
IC = re.compile(r'(?<!\w)(?:karma|ρ|v[12]|frame|payload|lvalue|bound|turbofish|callee|wcet|scope)\b', re.I)
SOZLUK = re.compile(
    r'\b(?:referans|pointer|closure|lambda|lane|operatör|operator|import|metot|metod|'
    r'annotasyon|anotasyon|eleman|linear|move|stack|context|prezisyon|seçenek verisi)\w*\b', re.I)
ASCII = re.compile(r'\b(?:sozdizimi|tuketilmedi|islev|degisken|uyusmuyor|isaretci|'
                   r'kapanis|serit|islec|og[eal]|karsilastirin|iceride|cerceve|gecersiz|yigin)\b')
TABLO = re.compile(rf'^    eğer metin_esit\(k, "({KOD})"\) {{ ver "([^"]*)"; }}$', re.M)
# Yalnız harf kuralı, tam kod ve tam metin için kaldırılabilir.
MUAF = {}
for satir in oku('test/tani136/muaf.tsv').splitlines():
    kod, metin, gerekce = satir.split('\t')
    if not gerekce or HARF.search(metin) or kod in MUAF:
        raise ValueError(satir)
    MUAF[kod] = metin


def kurallar(k, m, *, kullanici=False):
    if len(m) > 160:
        yield 'uzunluk'
    if not HARF.search(m) and MUAF.get(k) != m:
        yield 'harf'
    # Kaynaktaki tanımlayıcı bir sözlük tercihi değildir.
    if kullanici and k == 'T002':
        m = re.sub(r'^\w+ (?=bu kapsamda tanımlı değil|bir değer değil)', 'Ad ', m)
    if ASCII.search(m):
        yield 'yazım'
    if IC.search(m):
        yield 'iç terim'
    if SOZLUK.search(m):
        yield 'sözlük'
    if '\\' in m and not (kullanici and k == 'L013' and m.endswith(': \\')):
        yield 'kaçış'
    # Yakın ad ikinci satırda sorulur. L013 son işareti aynen gösterir.
    if kullanici and k == 'T002' and re.fullmatch(r'Ad bu kapsamda tanımlı değil: \w+\n  `\w+` mi demek istediniz\?', m):
        return
    if kullanici and k == 'T040' and re.fullmatch(r'Modül yüklenemedi: .+ ayrıştırılamadı\. Önce şu satırı düzeltin: \d+', m):
        return
    if kullanici and k == 'L013' and re.fullmatch(r'Beklenmeyen karakter\. Bu işareti kaldırın veya değiştirin: (?:.|NUL veya geçersiz UTF-8)', m):
        return
    if len(re.findall(r'[.!?](?:\s|$)', m)) != 2 or not re.fullmatch(r'.+\. \S.+[.?]', m):
        yield 'iki cümle'


def kaynak_denetle(s):
    govde = s.split('işlev tani_metni(')[1].split('\n}')[0]
    tablo = TABLO.findall(govde)
    if len(tablo) != govde.count('eğer metin_esit(k, "') or len(dict(tablo)) != len(tablo) or len(tablo) < 230:
        raise ValueError(f'İleti tablosu okunamadı ({len(tablo)} satır)')
    ters = defaultdict(list)
    hatalar = []
    for k, m in tablo:
        ters[m].append(k)
        hatalar.extend((k, neden, m) for neden in kurallar(k, m))
    for m, kodlar in ters.items():
        if len(kodlar) != 1:
            hatalar.append((kodlar, 'ortak ileti', m))
    # Sabit ekler, yalnız tetiklenebilenlerden ibaret değil.
    ek = set()
    for satir in s.splitlines():
        if not re.search(r'\b(?:tani_ek|bekle_ileti|kaydet_ileti|vek_ileti)\(p,|dizi_ekle\(p.ek_ad, "|\bek = "|yazdir_hata\("T022:', satir):
            continue
        for m in re.findall(r'"([^"]+)"', satir.partition('//')[0]):
            if (' ' in m and m != 'NUL veya geçersiz UTF-8'
                    and 'metin_birlestir(' not in satir and 'metin_agac_birlestir(' not in satir):
                ek.add(m)
    for m in sorted(ek):
        hatalar.extend(('ek', neden, m) for neden in kurallar('', m))
    if hatalar:
        raise ValueError(f'{len(hatalar)} ihlal, ilk örnekler {hatalar[:4]}')
    if len(ek) < 115:
        raise ValueError('Sabit ekler eksik')
    print(f'{len(tablo)} kısa metin, {len(ek)} sabit ek, {len(MUAF)} gerekçeli harf istisnası')
    return dict(tablo)


def gercek(der, olcum):
    veri = json.loads(oku(olcum)) if olcum else {}
    if olcum and set(veri) != set(programlar()):
        raise ValueError('Ölçüm eksik')
    iletiler = defaultdict(set)
    for _, ms, yan in veri.values():
        for kod, m in ms:
            iletiler[kod].add(m)
        for s in yan:
            k, _, m = s.partition(': ')
            iletiler[k].add(m)
    ornekler = [s.split('\t') for s in oku('test/tani136/ornek.tsv').splitlines()]
    ornekler.extend([
        ('P072', '128 kat', 'işlev f(){' + '{'*130 + '}'*131),
        ('T002', 'Ad bu kapsamda', 'işlev f(){ ' + 'a'*190 + '; }'),
        ('T047', 'İşlev değer', 'işlev ' + 'b'*160 + '()->tam32{}'),
        ('L013', 'değiştirin: \\', 'işlev f(){ değişken x = \\; }'),
    ])
    for kod, ipucu, kaynak in ornekler:
        bellek()
        dokum = subprocess.run([der, '--checkdump', '-'], input=kaynak.encode(), capture_output=True,
                               check=True, timeout=30).stdout
        if kod.encode() + b'\t' not in dokum:
            raise ValueError(('Kod', kaynak, dokum))
        p = subprocess.run([der, '--check', '-'], input=kaynak.encode(), capture_output=True, timeout=30)
        gorulen = insan(p.stderr)
        if p.returncode != 1 or not any(k == kod and ipucu in m for k, m in gorulen):
            raise ValueError((kaynak, kod, ipucu, p.returncode, gorulen))
        for k, m in gorulen:
            iletiler[k].add(m)
    sorun = [(k, i, m) for k, ms in iletiler.items() for m in sorted(ms) for i in kurallar(k, m, kullanici=True)]
    if sorun:
        raise ValueError(f'{len(sorun)} gerçek çıktı ihlali: {sorun[:10]}')
    # Sessiz dönüşüm gibi bir yol sonraki tanıya açıklama bırakamaz.
    ters = defaultdict(set)
    for kod, metinler in iletiler.items():
        for m in metinler:
            ters[m].add(kod)
    ortak = [(m, ks) for m, ks in ters.items() if len(ks) > 1]
    if ortak:
        raise ValueError(f'Farklı kodlar aynı iletiyi verdi: {ortak[:3]}')
    if olcum and len(iletiler) < 229:
        raise ValueError('Gözlenen kod sayısı azaldı')
    for k in 'P018 P130 P131 P132 P150 P200 P201 P210 P211 P212 P260 P261 P262 P263 P264 P269 P350 P351 P352 P354 P355 T028 T049 T050 CP005'.split() if olcum else []:
        if len(iletiler[k]) < 2:
            raise ValueError(f'{k} neden ayrımı yok')
    print(len(iletiler), 'kod', sum(map(len, iletiler.values())), 'farklı gerçek ileti,', len(ornekler), 'ek program')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kaynak', type=Path)
    p.add_argument('--derleyici')
    p.add_argument('--olcum')
    args = p.parse_args()
    kaynak_denetle(oku(args.kaynak))
    if args.olcum and not args.derleyici:
        p.error('--olcum için --derleyici gerekir')
    if args.derleyici:
        gercek(args.derleyici, args.olcum)
