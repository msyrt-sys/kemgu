"""Aynı PS/2 hareketlerini dörderli gruplar halinde sür."""
from functools import lru_cache
import json
from time import monotonic
from bekle import bekle
from dalga33_pencere_kahin import dugme
from gop_konsol_kahin import gop_bilgisi
from psf_kahin import glif_ciz, font_yukle
from gorunum139 import ODAK, ON, BEYAZ, SECIM


def ikili(c, adres):
    cevap = c.q.call('human-monitor-command', {'command-line': f'xp /2gx {adres:#x}'})
    a, b = cevap.split(':', 1)[1].split()
    return int(a, 16), int(b, 16)


def git(c, x, y):
    def oku():
        # Bağlayıcı yerleşimi değişirse iki bağımsız okuma da geçerlidir.
        adres = c.symbols['ksv_fare_x']
        if c.symbols['ksv_fare_y'] == adres+8:
            return ikili(c, adres)
        return c.sayi('ksv_fare_x'), c.sayi('ksv_fare_y')

    konum = list(oku())
    hedef = x, y
    while tuple(konum) != hedef:
        # Eksen değişimi yeni bir grup gerektirmez. Her 90 birimlik parça
        # yine ayrı komut ve yanıt. Toplam en çok 16 PS/2 baytı yolda.
        komutlar = []
        for i, eksen in enumerate('xy'):
            while len(komutlar) < 4 and konum[i] != hedef[i]:
                fark = max(-90, min(90, hedef[i]-konum[i]))
                olay = {'type': 'rel', 'data': {'axis': eksen, 'value': fark}}
                komutlar.append(json.dumps({'execute': 'input-send-event', 'arguments': {'events': [olay]}}))
                konum[i] += fark
        veri = ('\n'.join(komutlar)+'\n').encode()
        if c.q.f.write(veri) != len(veri):
            raise OSError("QMP hareketleri tamamlanmadı")
        for _ in komutlar:
            c.q.response()
        bekle(f'Fare {konum}', oku, lambda v: v == tuple(konum), sure=4, aralik=.0003, surec=c.p)


def kenarlar(c, sembol, olaylar):
    # Tek bir giriş kaynağı var. Bir önceki basma/bırakma sonunda okunan
    # boş halka sonraki olayın başlangıcıdır. Her kenarın tüketimini doğrula.
    halka = c.sayi(sembol)
    assert halka

    def konum():
        return ikili(c, halka)

    _, ilk = konum()
    for gonder, args in olaylar:
        gonder(*args)
        _, ilk = bekle(sembol, konum, lambda k: k[0] == k[1] and k[1] != ilk,
                       sure=4, aralik=.001, surec=c.p)


def tus_vur(c, ad, *degistiriciler):
    tuslar = (*degistiriciler, ad)
    kenarlar(c, 'ps2_irq_klavye', [(c.tus_gonder, (k, True)) for k in tuslar] +
             [(c.tus_gonder, (k, False)) for k in reversed(tuslar)])


def tikla(c, x, y):
    git(c, x, y)
    kenarlar(c, 'ps2_irq_fare', [(dugme, (c, True)), (dugme, (c, False))])
    # 90 piksel/rapor ile 2×(13+2+12+2) hareket ve dört düğme olayı.
    git(c, 1125, 640)


@lru_cache(maxsize=3)
def baslik(metin, arka, on):
    font = font_yukle()
    gen = len(metin)*8
    dizi = [arka]*(gen*16)
    for i, harf in enumerate(metin):
        glif_ciz(dizi, gen, 16, font, i*8, 0, ord(harf), on, arka)
    return b''.join(p.to_bytes(3, 'little') for p in dizi)


def gop_hucre(c, x, y, metin, arka=ODAK, on=ON):
    # Kip bu deneyde sabit. GOP'un yalnız ilgili 16 satırını QMP'den
    # oku. BGRX'in kullanılmayan dördüncü baytı görüntüye dahil değil.
    if not hasattr(c, 'gop107'):
        fb, boy, gen, yuk, adim, bicim = gop_bilgisi(c)
        assert (gen, yuk, adim, bicim) == (1280, 800, 5120, 1) and boy >= adim*yuk
        c.gop107 = fb, adim
    fb, adim = c.gop107
    hedef = baslik(metin, arka, on)
    satir = len(metin)*8*4

    def oku():
        veri = c.mem(fb+y*adim+x*4, 15*adim+satir)
        assert len(veri) == 15*adim+satir
        alan = bytearray().join(veri[i*adim:i*adim+satir] for i in range(16))
        del alan[3::4]
        return alan == hedef

    bekle(f'GOP {metin!r} ({x}, {y})', oku, sure=15, aralik=.002, surec=c.p)


def tur(c):
    t = monotonic()
    tikla(c, 40, 787)
    gop_hucre(c, 20, 455, 'Terminal', SECIM, BEYAZ)
    t1 = monotonic()
    tikla(c, 45, 463)
    gop_hucre(c, 120, 104, 'Terminal 2')
    t2 = monotonic()
    # Her basma ve bırakmanın tüketimini bekle.
    tus_vur(c, 'f4', 'alt')
    gop_hucre(c, 104, 72, 'Terminal 1')
    son = monotonic()
    return [1000*x for x in (son-t, t1-t, t2-t1, son-t2)]
