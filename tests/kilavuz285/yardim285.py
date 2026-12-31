"""Konukta görünen kısa yardımları oturum sayfasından çıkar."""
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

sys.path.insert(0, 'tools/codex')
from dalga27_yardim import tablo

REHBER = Path('belgeler/oturum/oku.htm')
MASA = Path('test/kullanici/masaustu.kem')


def oku(yol):
    return yol.read_text(encoding='utf-8')


def bir(s, desen, yeni):
    parcalar = re.split(desen, s, flags=re.S)
    if len(parcalar) != 3:
        raise ValueError('Yardım alanı tek olmalı ' + desen)
    return parcalar[0] + yeni + parcalar[2]


def rehber(s):
    # Seri kabuğun derlenen tablosunu üreten asıl başvuru.
    return bir(s, r'(?<=<samp id="pwd">)([^<]*)(?=</samp>)', dict(tablo())['pwd'])


def metinler(s):
    sayfa = ET.fromstring(s)
    return [''.join(p.itertext()) for p in sayfa.findall('body/p[@class="ortak"]')]


def masa(s, html):
    ortak = metinler(html)
    if len(ortak) != 5 or any(len(x) > 64 or '"' in x or '\n' in x for x in ortak):
        raise ValueError('Kısa yardım satırları eksik veya pencereye sığmıyor')
    s = bir(s, r'(?<=// Oturum kılavuzu başlangıcı\n)(.*?)(?=        // Oturum kılavuzu sonu)',
            ''.join(f'        term_satir(t,"{x}");\n' for x in ortak[:2]))
    s = bir(s, r'(?<=\nOturum kılavuzu\n)(.*?)(?=\nYalnız klavyeyle)', '\n'.join(ortak))
    # Dosyalar F1 satırı, aynı sayfadaki kopyalama adımını izler.
    tuslar = ET.fromstring(html).findall('body/p[@id="pano"]/kbd')
    kopya, yapistir = [t.text for t in tuslar]
    return bir(s, r'(?<=// Dosyalar yardımında pano\n            ")([^"]+)(?=", "Ctrl\+Shift\+O)',
               f'{kopya} Kopyala   {yapistir} Yapıştır')


def denetle(html, kaynak):
    # Hem yardım hem de tanınmayan komut yolu kısa listeyi gösterir.
    govde = kaynak.partition('işlev term_komut(')[2].partition('\n}')[0]
    adlar = set(re.findall(r'term_ad_mi\(s,bas_ad,i,"(\w+)"\)', govde)) - {'yardim'}
    listeler = re.findall(r'term_satir\(t,"Komutlar: ([^"]+)"\)', govde)
    if not adlar or not listeler or any(sorted(x.split()) != sorted(adlar) for x in listeler):
        raise ValueError('Terminal listesi komutlarla uyuşmuyor')
    if rehber(html) != html:
        raise ValueError('Seri yardım bayat')
    if masa(kaynak, html) != kaynak:
        raise ValueError('Masaüstü yardımı bayat')


if __name__ == '__main__':
    if sys.argv[1:] == ['--yaz']:
        html = rehber(oku(REHBER))
        kaynak = masa(oku(MASA), html)
        for yol, veri in ((REHBER, html), (MASA, kaynak)):
            yol.write_text(veri, encoding='utf-8', newline='')
    denetle(oku(REHBER), oku(MASA))
    print('YARDIM285 OK')
