"""Konuğun FDT'sini host'ta düğüm yolu ve ham özellik değerleriyle çözer."""
import struct


def dugumler(veri):
    magic, toplam, yapi, dizgi, _, surum, _, _, dizgi_boyu, yapi_boyu = struct.unpack_from('>10I', veri)
    if magic != 0xd00dfeed or surum < 17 or toplam > len(veri):
        raise ValueError('FDT başlığı geçersiz')
    son = yapi + yapi_boyu
    if son > toplam or dizgi + dizgi_boyu > toplam:
        raise ValueError('FDT bölüm sınırı geçersiz')
    adlar = veri[dizgi:dizgi+dizgi_boyu]
    dugum = {}
    yol = []
    p = yapi
    while p + 4 <= son:
        tur, = struct.unpack_from('>I', veri, p)
        p += 4
        if tur == 1:
            sifir = veri.index(0, p, son)
            yol.append(veri[p:sifir].decode('ascii'))
            ad = '/'.join(yol) or '/'
            if ad in dugum:
                raise ValueError(f'Yinelenen FDT düğümü {ad}')
            dugum[ad] = {}
            p = (sifir + 4) & ~3
        elif tur == 2 and yol:
            yol.pop()
        elif tur == 3 and yol and p + 8 <= son:
            boy, ofset = struct.unpack_from('>II', veri, p)
            p += 8
            if p+boy > son or ofset >= len(adlar):
                raise ValueError('FDT özellik sınırı geçersiz')
            ad = adlar[ofset:adlar.index(0, ofset)].decode('ascii')
            dugum['/'.join(yol) or '/'][ad] = veri[p:p+boy]
            p = (p+boy+3) & ~3
        elif tur == 4:
            continue
        elif tur == 9 and not yol and '/' in dugum:
            return dugum
        else:
            raise ValueError(f'Beklenmeyen FDT belirteci {tur}')
    raise ValueError('FDT bitiş belirteci eksik')


def kok_reg(agac, ozellikler):
    adres = 4 * int.from_bytes(agac['/']['#address-cells'], 'big')
    boy = 4 * int.from_bytes(agac['/']['#size-cells'], 'big')
    if adres not in (4, 8) or boy not in (4, 8):
        raise ValueError('Desteklenmeyen FDT hücre boyu')
    alan = ozellikler['reg']
    if len(alan) % (adres+boy):
        raise ValueError('FDT reg alanı eksik')
    return [(int.from_bytes(alan[i:i+adres], 'big'),
             int.from_bytes(alan[i+adres:i+adres+boy], 'big'))
            for i in range(0,len(alan),adres+boy)]
