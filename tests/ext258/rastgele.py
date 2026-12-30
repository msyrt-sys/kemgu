"""Bir imaj zincirini debugfs ile her dilimde baştan sona karşılaştır."""
from collections import Counter
from random import Random
from dene import (Path, TemporaryDirectory, sp, hazirla, imaj, durum, islem, kos,
                  monotonic)


def icerik(durumlar):
    beklenen = {}
    for ad, (t, n) in durumlar.items():
        b = bytearray(n)
        b[::17] = bytes((t+i) % 256 for i in range(0, n, 17))
        beklenen[ad] = b
    return beklenen


def karsilastir(dosyalar, beklenen):
    assert dosyalar.keys() == beklenen.keys(), 'adlar'
    for ad, veri in beklenen.items():
        assert dosyalar[ad] == veri, ('içerik', ad)


def dogrula(son, durumlar):
    with TemporaryDirectory(dir=son.parent) as td:
        sp.run(['debugfs', '-R', f'rdump /1 {td}', son], check=True,
               stdout=sp.DEVNULL, stderr=sp.PIPE)
        dosyalar = {p.name: p.read_bytes() for p in (Path(td)/'1').iterdir()}
    beklenen = icerik(durumlar)
    karsilastir(dosyalar, beklenen)
    # Aynı araç hem eksik adı hem tek baytlık farkı ayırt etmeli.
    ad = next(iter(dosyalar))
    for hata in ('adlar', 'içerik'):
        if hata == 'adlar':
            del dosyalar[ad]
        else:
            dosyalar[ad] = beklenen[ad]+b'x'
        try:
            karsilastir(dosyalar, beklenen)
        except AssertionError as e:
            assert hata in str(e)
        else:
            raise AssertionError('sessiz içerik bozması')


def uret(r, adet, adlar, durumlar, say):
    isler = []
    for _ in range(adet):
        ad = r.choice(adlar)
        tur = r.choice([1, 2, 3, 7]) if ad in durumlar else 0
        hedef = ''
        veri = (0, 0)
        if tur in (0, 7):
            veri = (r.getrandbits(32), r.randrange(1537))
            durumlar[ad] = veri
        elif tur == 1:
            del durumlar[ad]
        elif tur == 2:
            hedef = r.choice(adlar)
            while hedef in durumlar:
                hedef = r.choice(adlar)
            durumlar[hedef] = durumlar.pop(ad)
        else:
            veri = durumlar[ad]
        say[tur] += 1
        isler.append(islem(tur, ad, hedef, veri))
    return isler


def rastgele(w, dilim, adet):
    r = Random(258)
    # 45 baytlık ad 56 bayt tutar. 5000 kayıt 268 blok eşiğini aşar.
    adlar = [f'belge-{i:039}' for i in range(5400)]
    durumlar = dict.fromkeys(adlar[:5000], (0, 0))
    p = imaj(w/'rastgele', {1: durumlar})
    assert durum(p, 1)[0] > 268*1024
    say = Counter()
    for i in range(dilim):
        isler = uret(r, adet, adlar, durumlar, say)
        son, iz = kos(w, p, isler, sure=900)
        for (kayit, _), adim in zip(isler, iz, strict=True):
            assert bool(adim) == (kayit[0] != 3), 'yazma izi'
        dogrula(son, durumlar)
        son.replace(p)
        del iz
        print((i+1)*adet, 'işlem', len(durumlar), 'ad', durum(p, 1), say, flush=True)
    assert sum(say.values()) == dilim*adet and len(say) == 5
    print('RASTGELE OK', dilim*adet, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='uzun258-') as td:
        w = Path(td)
        hazirla(w)
        rastgele(w, 10, 5000)
    print('Süre', round(monotonic()-bas, 2))
