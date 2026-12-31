"""Kaynak konumlarını çıkar ve tahliyeli hizmetin ham adres sözleşmesini denetle."""
from pathlib import Path
import re

from hazirla import ADLAR, ORTAK, UYG, surec_elf


def kod(s):
    # KEMGU metinlerinde ters bölü kaçış değildir. Yorumdaki örnekler kanıt olamaz.
    return re.sub(r'"[^"\n]*"|//[^\n]*', ' ', s)


def denetle(liste, s):
    if 'sunucu' not in liste:
        raise ValueError('sunucu tahliye listesinden çıktı')
    if 'dosyalar' not in liste:
        raise ValueError('dosyalar tahliye listesinden çıktı')
    if liste != {'sunucu', 'dosyalar', 'saat', 'yilan', 'kelime_avi', 'daha'}:
        raise ValueError('yeni adayın adres ömrünü ve eşiklerini kaydet')
    s = re.sub(r'\s+', '', kod(s))
    # İzinli iki metin adresi de aynı çağrıda tüketilir. Başlığı bir sonraki
    # gönderimde s.ust üzerinden yeniden al. s.veri yalnız sabit tampon içindir.
    for bicim in ('sis_yaz(2,sis_metin_adres(log),metin_uzunluk(log)olaraktam64)',
                  'değişkenveri:tam64=s.veri;eğerveri==0{veri=sis_metin_adres(s.ust);}'
                  'değişkenv:tam64=sis_gonder(s.fd,veri+s.giden,n);'):
        if s.count(bicim) != 1:
            raise ValueError('metin adresi çağrı içinde tüketilmedi')
        s = s.replace(bicim, '')
    if re.search(r'sis_(?:metin|dizi)_adres\(|güvensiz|olarak\*', s):
        raise ValueError('yeni ham adres için tahliye ömrü belirsiz')
    if sorted(re.findall(r'\bs\.veri=(?!=)([^;]+);', s)) != ['0', 's.bellek_govde', 's.tampon+8192']:
        raise ValueError('gönderim adresi beklemeyi geçiyor')


def envanter():
    yollar = [UYG/(ad+'.kem') for ad in ADLAR]
    yollar += [UYG/'ssh_terminal.kem.in', *sorted(ORTAK.glob('kem_ssh_*.kem'))]
    print('kaynak\tişlev\tkonumlar')
    for yol in yollar:
        konumlar = {}
        ad = 'üst'
        for n, satir in enumerate(kod(yol.read_text(encoding='utf-8')).splitlines(), 1):
            if m := re.search(r'\bişlev\s+(\w+)\(', satir):
                ad = m[1]
            if re.search(r'\b(?:sis_(?:metin_adres|dizi_adres|dize)|malloc|kag_ayir|kdl_bolge_olustur)\s*\('
                         r'|\bgüvensiz\b|olarak\s*\*', satir):
                konumlar.setdefault(ad, []).append(str(n))
        for ad, satirlar in konumlar.items():
            print(yol, ad, ','.join(satirlar), sep='\t')


if __name__ == '__main__':
    denetle(surec_elf.TAHLIYELI, (UYG/'sunucu.kem').read_text(encoding='utf-8'))
    envanter()
