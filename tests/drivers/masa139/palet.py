"""Arayüzdeki metin ve yüzey çiftlerini doğrusal sRGB ile ölç."""
from pathlib import Path
import re

PENCERE = Path('drivers/ekran/pencere.kem')
MASA = Path('test/kullanici/masaustu.kem')


def parlaklik(renk):
    def kanal(k):
        x = ((renk >> k) & 255) / 255
        return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4

    return .05 + sum(w * kanal(k) for w, k in zip((.2126, .7152, .0722), (16, 8, 0)))


def denetle(pencere, masa):
    veri = dict(re.findall(r'genel sabit (\w+): tam32 = (0x[\da-f]{6});', pencere))
    for kaynak in (masa, pencere[pencere.index('yapı Pencere'):]):
        for s in kaynak.splitlines():
            # Bildirim bitleri renk taşımaz. Aynı satırdaki diğer sabitleri de tara.
            kod = s.split('//')[0].replace('(yeni_durum&0xffff00)!=(durum&0xffff00)', '')
            if re.search(r'\b0[xX][\da-fA-F]{6}\b', kod):
                raise ValueError('dağınık renk ' + s)
    oranlar = {3: [], 4.5: []}
    for tema in range(4):
        def renk(ad):
            if tema == 3 and ad in ('IPUCU', 'DIZIN'):
                ad = 'ACIK_' + ad
            return parlaklik(int(veri.get(f'T{tema}_{ad}', veri[ad]), 16))

        def cift(on, zemin, sinir=4.5):
            a, b = renk(on), renk(zemin)
            oran = max(a, b) / min(a, b)
            if oran < sinir:
                raise ValueError(f'{tema} {on}/{zemin} {oran:.3f}')
            oranlar[sinir].append(oran)

        for zemin in ('PNC_IC', 'PNC_BASLIK', 'CUBUK_ARKA', 'PNC_ODAK' if tema else 'VURGU'):
            cift('TERM_ON', zemin)
        for zemin in ('CUBUK_ARKA', 'PNC_IC'):
            cift('IPUCU', zemin)
        cift('DIZIN', 'PNC_IC')
        for zemin in ('SECIM', 'PNC_KAPAT', 'ARAC', 'BASILI', 'EDILGEN', 'PANEL', 'KUCUK'):
            cift('BEYAZ', zemin)
        cift('ARAC_IPUCU', 'ARAC')
        cift('ARAC_IPUCU', 'BASILI')
        cift('HATA_ON', 'HATA')
        cift('UYARI', 'BOLME')
        cift('BEYAZ', 'BOLME')
        cift('CIZGI', 'ARAC', 3)
        cift('CIZGI', 'BOLME', 3)
        cift('CIZGI', 'BASILI', 3)
        cift('HATA_KENAR', 'HATA', 3)
        cift('SECIM', 'BOLME', 3)
    return [(k, len(v), round(min(v), 3)) for k, v in oranlar.items()]


if __name__ == '__main__':
    p, m = (yol.read_text(encoding='utf-8') for yol in (PENCERE, MASA))
    print('Dağınık renk 0, sınır/adet/en düşük', denetle(p, m))
    for a, b, neden in [('0x2563eb', '0xeefeff', 'BEYAZ/SECIM'),
                        ('0xef6868', '0x342023', 'HATA_KENAR/HATA'),
                        ('0x829ab5', '0x223042', 'CIZGI/ARAC'),
                        ('0x9eb6d0', '0x27303b', 'IPUCU/'),
                        ('0xffe4e6', '0x301920', 'HATA_ON/HATA'),
                        ('0xb1cce8', '0x293849', 'ARAC_IPUCU/'),
                        ('', '0xa0b0c0', 'dağınık renk'),
                        ('', '0xffff00', 'dağınık renk')]:
        if a:
            assert p.count(a) == 1
        try:
            denetle(p.replace(a, b) if a else p, m if a else m + f'\nver {b};')
        except ValueError as e:
            assert neden in str(e), e
            print('Ret', e)
        else:
            raise AssertionError(neden)
