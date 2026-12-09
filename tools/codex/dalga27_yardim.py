"""Kullanıcı kılavuzundaki komut tablosundan KEMGU yardım modülünü üretir."""
import argparse
import html
from pathlib import Path
import re

KOK = Path(__file__).resolve().parents[2]
KILAVUZ = KOK / 'belgeler/KEMGU_OS_Kullanici_Kilavuzu.md'
HEDEF = KOK / 'test/ornekler/kem_os_kabuk_yardim.kem'


def tablo():
    kaynak = KILAVUZ.read_text(encoding='utf-8')
    govde = kaynak.split('## Kabuk komut başvurusu\n',1)[1].split('\n## ',1)[0]
    kayitlar = [(ad, html.unescape(metin)) for ad, metin in
               re.findall(r'^\| \x60([\w-]+)\x60 \| ([^|]+) \|$', govde, re.M)]
    adlar = {ad for ad, _ in kayitlar}
    if not adlar or len(adlar) != len(kayitlar):
        raise ValueError('Kılavuz yardım adları boş veya yinelenmiş')
    kabuk = (KOK/'test/ornekler/kem_os_x86_kabuk.kem').read_text(encoding='utf-8')
    dagitim = kabuk.split('işlev kb_tek_komut(',1)[1].split('işlev kb_komut_tek(',1)[0]
    komutlar = set(re.findall(r'bm_esit\(cmd,"([^"]+)"\)', dagitim))
    eksik = komutlar-adlar
    if eksik:
        raise ValueError(f'Yardım metni eksik: {", ".join(sorted(eksik))}')
    return kayitlar


def uret(kayitlar):
    satirlar = ['// Kullanıcı kılavuzundan üretilir. tools/codex/dalga27_yardim.py --yaz',
                'genel yapı KbYardimKaydi { genel ad: metin; genel aciklama: metin; }',
                'genel işlev kb_yardim_tablosu() -> Dizi<KbYardimKaydi> {',
                '    değişken xs: Dizi<KbYardimKaydi> = [];']
    for ad, metin in kayitlar:
        if '"' in metin or '\\' in metin:
            raise ValueError(f'{ad}: yardım metni çift tırnak veya ters eğik çizgi içeriyor')
        satirlar.append(f'    dizi_ekle(xs,KbYardimKaydi {{ad:"{ad}",aciklama:"{metin}"}});')
    return '\n'.join([*satirlar, '    ver xs;', '}', ''])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz', action='store_true')
    a = p.parse_args()
    metin = uret(tablo())
    if a.yaz:
        HEDEF.write_text(metin, encoding='utf-8')
    elif not HEDEF.is_file() or HEDEF.read_text(encoding='utf-8') != metin:
        raise SystemExit('Kabuk yardım modülü kılavuzdan farklı')
    else:
        print('Kabuk yardım modülü kılavuzla eşit')
