"""Aynı açılışta 50 kez masaüstü ile yönetici kabuğu arasında geç."""
from time import monotonic

from dayanim_olcut import denetle
from masa_dayanim import dinle, olc, simgeler, yanki
from masa_piksel import karsilastir, model


def duz(ad, ornekler):
    # H5 her durumda aynı evreyi karşılaştırır. Kullanıcı tahsislerinin
    # ayrıca ilk açılıştan itibaren özdeş olmasını iste.
    assert len(ornekler) == 50
    assert not any(o.hata for o in ornekler)
    kullanici = {o.kullanici_heap for o in ornekler}
    assert len(kullanici) == 1 and (0 in kullanici) == (ad == 'kabuk'), kullanici
    print(ad, 'kullanıcı', kullanici.pop(), denetle(ornekler), flush=True)


def gecis(s, oku, m, elf):
    uygulama = simgeler(elf)
    ilk = model(1024, 768)
    port = dinle(s, m)
    bas = monotonic()
    kabuk, masa = [], []
    for i in range(1, 51):
        assert b'HATA' not in s.komut('masaustu kapat')
        cikti = s.bekle(sure=30)
        assert b'cikis=0]\n' in cikti, cikti[-240:]
        assert b'\nkabuk\n' in s.komut('echo kabuk')
        yanki(m, port, i)
        kabuk.append(olc(m))
        assert b'HATA' not in s.komut('masaustu ac')
        s.bekle(b'MASAUSTU HAZIR 1024x768\n', sure=45)
        cevap = s.komut('echo acik')
        assert b'\nacik\n' in cevap
        veri = oku()
        assert veri.startswith(ilk[:744*3072])
        karsilastir(cevap, veri, ilk, 1024, 768)
        masa.append(olc(m, uygulama))
        if i % 10 == 0:
            print(i, 'geçiş', round(monotonic()-bas, 2), 'sn', flush=True)
    duz('kabuk', kabuk)
    duz('masa', masa)
