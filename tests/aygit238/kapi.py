"""Kısa kapı. Yerel Git ve dışarıdan sağlanan Linux imajı gerektirmez."""
import struct
from time import monotonic

from esle import TUR, esle, denetle
from olc import D, AYGIT, BOY, oku, olc


def red(neden, fn, *args):
    try:
        fn(*args)
    except AssertionError as e:
        assert e.args[0][0] == neden, e
        return 1
    raise AssertionError(('sessiz bozma', neden))


def iz_boz(ad, tohum, adet, iz, disk, flush):
    # Geçerli ilk komutun LBA'sı ile imajı ve sayacı birbirinden ayrı boz.
    konum = 0
    b = bytearray(iz)
    while True:
        adres, boy = struct.unpack_from('<II', b, konum)
        konum += 8
        if ad == 'nvme' and 73728 <= adres < 77824:
            b[konum+40] ^= 1
            break
        if ad == 'ahci' and adres == 69632:
            b[konum+4] ^= 1
            break
        if ad == 'usb' and adres == 131072 and boy == 31:
            b[konum+20] ^= 1
            break
        konum += boy
    red('sıra', denetle, ad, tohum, adet, b, disk, flush)
    red('imaj', denetle, ad, tohum, adet, iz, disk[:-1]+bytes([disk[-1]^1]), flush)
    red('son', denetle, ad, tohum, adet, iz, disk, flush+1)


def sinir(ad, r, n, yon):
    assert (r['ad'], r['boy'], r['yon']) == (ad, n, yon), ('sıra', ad)
    assert r['simge'].get('ayrac238', 0) and r['ham'] >= r['islem'] > 0, ('simge', ad)
    parca = (n+65535)//65536
    if ad == 'virtio':
        parca = (n+16383)//16384
    yaz = dict(nvme=2, ahci=2, usb=6, virtio=1)[ad]*parca
    assert r['yaz'] == yaz, ('zil', ad, r)
    # Her komutun sabit okumaları ve yalnız gerçekleşen beklemelerin payı.
    alt = dict(nvme=1, ahci=6, usb=0, virtio=0)[ad]*parca
    ek = dict(nvme=1, ahci=3, usb=0, virtio=0)[ad]*r['tur']
    assert alt <= r['oku'] <= alt+ek, ('durum', ad, r)
    assert r['islem'] <= 10000000, ('komut', ad, r)


def ozet_denetle(ad, ozet, beklenen):
    assert ozet == beklenen[ad], ('özet', ad, ozet)


def kapi():
    bas = monotonic()
    beklenen = dict(l.split('\t') for l in oku(D/'taban.tsv').splitlines())
    assert beklenen.keys() == TUR.keys()
    adet = 0
    for ad in TUR:
        say, ozet = esle(ad, taban=False, dene=iz_boz)
        adet += sum(say.values())
        ozet_denetle(ad, ozet, beklenen)
        red('özet', ozet_denetle, ad, ozet[:-1], beklenen)
    assert adet == 100000
    for ad in AYGIT:
        tur, = olc(ad)
        assert len(tur) == 6
        for i, r in enumerate(tur):
            n, yon = BOY[i//2], 'OY'[i%2]
            sinir(ad, r, n, yon)
            for neden, boz in [('sıra', dict(boy=n+1)), ('simge', dict(simge={})),
                               ('zil', dict(yaz=r['yaz']-1)), ('durum', dict(oku=-1)),
                               ('komut', dict(ham=10000001, islem=10000001))]:
                red(neden, sinir, ad, r | boz, n, yon)
            print(ad, n, yon, r['islem'], r['oku'], r['yaz'], r['tur'], r['us'])
    print(f'AYGIT238 OK {adet} istek, 24 pencere, 132 bozma, {monotonic()-bas:.2f} sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Python doğrulamaları kapalı')
    kapi()
