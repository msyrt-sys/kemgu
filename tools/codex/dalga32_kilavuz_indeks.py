"""Kullanıcı kılavuzunun konularını x86 kabuğu için üret."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
from textwrap import fill
import unicodedata

KOK=Path(__file__).resolve().parents[2]
KILAVUZ=KOK/'belgeler/KEMGU_OS_Kullanici_Kilavuzu.md'
HEDEF=KOK/'test/ornekler/kem_os_kilavuz_indeks.kem'
METIN=KOK/'boot/kilavuz.dat'
MASA_YARDIM=KOK/'boot/masa_yardim.dat'


# Uzun ekler önce denenir. En az üç harf kalır ve en fazla iki ek kırpılır.
EKLER=('dan','den','tan','ten','nda','nde','nın','nin','nun','nün','lar','ler',
       'da','de','ta','te','ya','ye','ın','in','un','ün','nı','ni','nu','nü','sı','si','su','sü')
SOZCUK=re.compile(r'[a-zçğıöşü]+')
TR_KUCUK=str.maketrans('Iİ','ıi')


def kok(soz):
    for _ in range(2):
        for ek in EKLER:
            if soz.endswith(ek) and len(soz)-len(ek)>=3:
                soz=soz[:-len(ek)]
                break
        else:
            break
    return soz


def kokler(baslik, govde):
    sozler=SOZCUK.findall((baslik+' '+govde).translate(TR_KUCUK).lower())
    return ' '+' '.join(sorted({kok(soz) for soz in sozler}))+' '


def kimlik(baslik):
    ascii_metin=unicodedata.normalize('NFKD',baslik.casefold().replace('ı','i')).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9]+','-',ascii_metin).strip('-')


def konular():
    kaynak=re.sub(r'<!--.*?-->\n?','',KILAVUZ.read_text(encoding='utf-8'),flags=re.S)
    sonuc=[]
    baslik=None
    govde=[]
    kod_blogu=False
    for satir in kaynak.splitlines():
        if satir.startswith('```'):
            kod_blogu=not kod_blogu
            continue
        m=None if kod_blogu else re.fullmatch(r'#{1,4} (.+)',satir)
        if m:
            if baslik is not None:
                sonuc.append((kimlik(baslik),baslik,'\n'.join(govde).strip()))
            baslik=m[1]
            govde=[]
        else:
            govde.append(satir)
    if baslik is not None:
        sonuc.append((kimlik(baslik),baslik,'\n'.join(govde).strip()))
    if kod_blogu or not sonuc or len({k[0] for k in sonuc})!=len(sonuc) or any(not a for a,_,_ in sonuc):
        raise ValueError('Kılavuzdaki kod bloğu veya konu kimliği geçersiz')
    return sonuc


def uret(kayitlar):
    veri=bytearray()
    for ad, baslik, govde in kayitlar:
        for alan in (ad, baslik, govde, kokler(baslik, govde)):
            if '\0' in alan:
                raise ValueError('Kılavuz alanı NUL içeriyor')
            veri.extend(alan.encode()+b'\0')
    ek_ofset=len(veri)
    for ek in EKLER:
        veri.extend(ek.encode()+b'\0')
    indeks='\n'.join([
        '// Üretim: python3 tools/codex/dalga32_kilavuz_indeks.py --yaz',
        f'// Konuk metni SHA-256 {sha256(veri).hexdigest()}',
        f'genel sabit KILAVUZ_KONU_ADEDI: tam32 = {len(kayitlar)};',
        f'genel sabit KILAVUZ_EK_OFSET: tam64 = {ek_ofset};',
        f'genel sabit KILAVUZ_EK_ADEDI: tam32 = {len(EKLER)};',
        '',
    ])
    return indeks,veri


def masa_yardim(kayitlar):
    konular = {ad: (baslik, govde) for ad, baslik, govde in kayitlar}
    sayfalar = []
    for ad in ('turkce-klavye-duzenleri', 'masaustu', 'gunluk-uygulamalar'):
        baslik, govde = konular[ad]
        sayfa = [baslik]
        for paragraf in govde.split('\n\n'):
            if paragraf.startswith('| Girdi |'):
                for satir in paragraf.splitlines()[2:]:
                    girdi, islev, _ = satir[2:-2].split(' | ')
                    sayfa.append(fill(f'{girdi}  {islev}', width=56, subsequent_indent='  '))
            else:
                # Alıştırmadaki dosya adını tireden sonra iki satıra ayırma.
                sayfa.append(fill(' '.join(paragraf.splitlines()), width=56,
                                  break_on_hyphens=ad != 'gunluk-uygulamalar'))
        sayfalar.append('\n\n'.join(sayfa))
    metin = '\n\n'.join(sayfalar).replace('`', '').replace('**', '')
    veri = metin.encode() + b'\n\0'
    if len(veri) > 65536 or b'\0' in veri[:-1]:
        raise ValueError('Masaüstü yardım metni geçersiz')
    return veri


def denetle():
    kayitlar=konular()
    indeks,veri=uret(kayitlar)
    if (not HEDEF.is_file() or HEDEF.read_text(encoding='utf-8')!=indeks or
            not METIN.is_file() or METIN.read_bytes()!=veri):
        raise SystemExit('Kılavuz dizini Markdown kaynağından farklı')
    if not MASA_YARDIM.is_file() or MASA_YARDIM.read_bytes() != masa_yardim(kayitlar):
        raise SystemExit('Masaüstü yardım metni Markdown kaynağından farklı')
    print(f'KILAVUZ INDEKS OK {len(kayitlar)} konu',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz',action='store_true')
    if p.parse_args().yaz:
        kayitlar=konular()
        indeks,veri=uret(kayitlar)
        HEDEF.write_text(indeks,encoding='utf-8')
        METIN.write_bytes(veri)
        MASA_YARDIM.write_bytes(masa_yardim(kayitlar))
    denetle()
