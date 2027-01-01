"""İlk açılış ve ısınmayı ayır, her kapanışı aynı başlangıçla karşılaştır."""

ALAN = ('dolu', 'süreç', 'tanıtıcı', 'soket', 'pencere', 'genel bölge')


def denetle(satirlar, dilim):
    assert [r[0] for r in satirlar] == list(range(-2, dilim+1)), 'örnek sırası'
    # İlk tanıtıcılardan biri gerçek FAT dosyası, diğeri UDP soketi.
    assert satirlar[0][2:6] == (1, 2, 1, 1), ('ilk açılış', satirlar[0])
    ilk = satirlar[2]
    for r in satirlar[1:]:
        assert 0 < r[6] <= r[1] <= 8*1024*1024, ('bellek', r)
        assert r[7] > 0 and r[8] > 0 and 0 <= r[9] <= 32, ('çekirdek', r)
        if r[0] > 0:
            for j, ad in enumerate(ALAN, 1):
                assert r[j] == ilk[j], (ad, ilk, r)
        assert r[2:6] == (1, 0, 0, 1), ('kapanış', r)


def durgun(bas, son):
    assert bas[1] == son[1] == 0, ('soket havuzu', bas, son)
    assert son[0] <= bas[0], ('çekirdek artışı', bas, son)


def boz(satirlar, dilim):
    # Yalnız son örneğe bakılsa kaçacak geçici artışları da yakala.
    def reddet(sat, ad):
        try:
            denetle(sat, dilim)
        except AssertionError as e:
            assert ad in e.args[0], (ad, e)
        else:
            raise AssertionError(('sessiz bozma', ad))

    reddet(satirlar[:-1], 'örnek sırası')
    reddet([satirlar[0], *satirlar[2:], satirlar[1]], 'örnek sırası')
    for i, j, artis, ad in [(0, 4, -1, 'ilk açılış'), (1, 2, 1, 'kapanış'),
                            (3, 6, -satirlar[3][6], 'bellek'), (3, 9, 33, 'çekirdek'),
                            *((3, j, 1, ad) for j, ad in enumerate(ALAN, 1))]:
        bozuk = satirlar.copy()
        r = list(bozuk[i])
        r[j] += artis
        bozuk[i] = tuple(r)
        reddet(bozuk, ad)
    for son, ad in [((100, 1), 'soket havuzu'), ((101, 0), 'çekirdek artışı')]:
        try:
            durgun((100, 0), son)
        except AssertionError as e:
            assert ad in e.args[0], (ad, e)
        else:
            raise AssertionError(('sessiz bozma', ad))
    print('UZUN284 OK', dilim, 'dilim, 14 bozma')
