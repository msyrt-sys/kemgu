"""Aynı PS/2 hareketlerini eksen başına sınırlı gruplar halinde sür."""
import json
from time import monotonic
from bekle import bekle
from dalga42_masaustu_kahin import dugme_bekle, tus_vur, uygulama_hucre
from masa100 import ODAK


def git(c, x, y):
    for a, hedef in zip('xy', (x, y)):
        alan = 'ksv_fare_'+a
        # Nokta okumasında her seferinde pmemsave dosyası açıp kapatma.
        def oku():
            satir = c.q.call('human-monitor-command', {'command-line': f'xp /1gx {c.symbols[alan]:#x}'})
            return int(satir.split()[-1], 16)
        mevcut = oku()
        while mevcut != hedef:
            # Bir QMP komutunda birden çok hareket birleşebilir. Her 90
            # birimlik parça ayrı komut ve yanıt, bir grup en çok 16 PS/2 baytı.
            komutlar = []
            while len(komutlar) < 4 and mevcut != hedef:
                fark = max(-90, min(90, hedef-mevcut))
                olay = {'type': 'rel', 'data': {'axis': a, 'value': fark}}
                komutlar.append(json.dumps({'execute': 'input-send-event', 'arguments': {'events': [olay]}}))
                mevcut += fark
            veri = ('\n'.join(komutlar)+'\n').encode()
            yazilan = c.q.f.write(veri)
            if yazilan != len(veri):
                raise OSError("QMP hareketleri tamamlanmadı")
            for _ in komutlar:
                c.q.response()
            bekle(f'Fare {a}: {mevcut}', oku,
                  lambda v: v == mevcut, sure=4, aralik=.0003, surec=c.p)


def tikla(c, x, y):
    git(c, x, y)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 1180, 640)


def tur(c):
    t = monotonic()
    tikla(c, 40, 787)
    uygulama_hucre(c, 8, 576, ' Terminal', arka=ODAK)
    t1 = monotonic()
    tikla(c, 45, 582)
    uygulama_hucre(c, 88, 76, 'Terminal 2', arka=ODAK)
    t2 = monotonic()
    # Her basma ve bırakmanın tüketimini bekle.
    tus_vur(c, 'f4', 'alt')
    uygulama_hucre(c, 72, 68, 'Terminal 1', arka=ODAK)
    son = monotonic()
    return [1000*x for x in (son-t, t1-t, t2-t1, son-t2)]
