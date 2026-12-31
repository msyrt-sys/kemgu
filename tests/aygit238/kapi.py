"""Kısa kapı. Yerel Git ve dışarıdan sağlanan Linux imajı gerektirmez."""
from collections import Counter
import struct
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from esle import TUR, esle, denetle
from olc import D, AYGIT, BOY, oku, olc, tek, yaz


BOZMA = Counter()


def red(neden, fn, *args):
    try:
        fn(*args)
    except AssertionError as e:
        assert e.args[0][0] == neden, e
        BOZMA[neden] += 1
        return
    raise AssertionError(('sessiz bozma', neden))


def iz_boz(ad, tohum, adet, iz, disk, flush):
    # İlk komutu, ilk veri yazısını ve ilk okuma sonucunu ayrı ayrı boz.
    konum = 0
    yer = {}
    while len(yer) < 3:
        adres, boy = struct.unpack_from('<II', iz, konum)
        konum += 8
        if ad == 'nvme' and 73728 <= adres < 77824:
            yer.setdefault('sıra', konum+40)
        elif ad == 'ahci' and adres == 69632:
            yer.setdefault('sıra', konum+4)
        elif ad == 'usb' and adres == 131072 and boy == 31:
            yer.setdefault('sıra', konum+20)
        elif adres == 0 and boy:
            yer.setdefault('okuma', konum)
        elif adres == {'nvme': 81920, 'ahci': 73728, 'usb': 131072}[ad]:
            yer.setdefault('yazma', konum)
        konum += boy
    for neden, i in yer.items():
        b = bytearray(iz)
        b[i] ^= 1
        red(neden, denetle, ad, tohum, adet, b, disk, flush)
    red('imaj', denetle, ad, tohum, adet, iz, disk[:-1]+bytes([disk[-1]^1]), flush)
    red('son', denetle, ad, tohum, adet, iz, disk, flush+1)


def sinir(ad, r, n, yon):
    assert (r['ad'], r['boy'], r['yon']) == (ad, n, yon), ('sıra', ad)
    assert r['simge'].get('ayrac238', 0) == 5 and r['ham'] >= r['islem'] > 0, ('simge', ad)
    alt, ust = (0, 0) if ad == 'virtio' else (8, 1000)
    assert r['tur'] >= 0 and alt*r['tur'] <= r['us'] <= ust*r['tur'], ('bekleme', ad)
    parca = (n+65535)//65536
    if ad == 'virtio':
        parca = (n+16383)//16384
    yaz = dict(nvme=2, ahci=2, usb=6, virtio=1)[ad]*parca
    assert r['yaz'] == yaz, ('zil', ad, r)
    # Her komutun sabit okumaları ve yalnız gerçekleşen beklemelerin payı.
    alt = dict(nvme=1, ahci=6, usb=0, virtio=0)[ad]*parca
    ek = dict(nvme=1, ahci=3, usb=0, virtio=0)[ad]*r['tur']
    assert alt <= r['oku'] <= alt+ek, ('durum', ad, r)
    # Bekleme çağrısının dışındaki durum makinesi işi de turla büyür.
    tavan = {4096: 24000, 65536: 106000, 1048576: 1800000}[n]
    if ad != 'virtio':
        tavan += 1500*r['tur']
        if yon == 'Y' and parca == 1:
            assert not r['simge'].get('drivers.ortak.bayt.bayt_ekle'), ('kopya', ad)
    assert r['islem'] <= tavan, ('komut', ad, r)


def ozet_denetle(ad, ozet, beklenen):
    assert ozet == beklenen[ad], ('özet', ad, ozet)


def sinir_ornegi():
    # Başarı, kısa paket ve aktarım hatası için sıfır ve sıfır dışı artıklar.
    durumlar = [f'{(kod << 24) | kalan} olarak tam64'
                for kod in (1, 13, 6) for kalan in (0, 1, 65535)]
    with TemporaryDirectory(dir='build', prefix='sinir238-') as td:
        p = Path(td)/'sinir.kem'
        yaz(p, tek(oku(D/'sinir.kem.in'), 'DURUMLAR', ','.join(durumlar)))
        sp.run(['bash', 'otomasyon/chatgpt/dogrula.sh', p], check=True)


def kapi():
    bas = monotonic()
    BOZMA.clear()
    sinir_ornegi()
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
                               ('bekleme', dict(us=1000*r['tur']+1)),
                               ('zil', dict(yaz=r['yaz']-1)), ('durum', dict(oku=-1)),
                               ('komut', dict(ham=10000001, islem=10000001))]:
                red(neden, sinir, ad, r | boz, n, yon)
            if ad != 'virtio' and yon == 'Y' and n <= 65536:
                simge = r['simge'] | {'drivers.ortak.bayt.bayt_ekle': 1}
                red('kopya', sinir, ad, r | dict(simge=simge), n, yon)
            print(ad, n, yon, r['islem'], r['oku'], r['yaz'], r['tur'], r['us'])
    print('Reddedilen bozmalar', dict(BOZMA))
    print(f'AYGIT238 OK {adet} istek, 24 pencere, {sum(BOZMA.values())} bozma, {monotonic()-bas:.2f} sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Python doğrulamaları kapalı')
    kapi()
