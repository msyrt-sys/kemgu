"""RAMFB masaüstü piksellerini gerçek virtio-tablet olaylarıyla denetle."""
from pathlib import Path
import subprocess
from traceback import print_exc

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from masa_ozet import arm_hazir, ozetler
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga33_pencere_kahin import kare
from psf_kahin import screendump


GEN = 640
YUK = 400
TABLET = ('-device', 'virtio-tablet-device')


def gozle(w, c, q, pencereler, odak, fare, ad):
    beklenen = kare(pencereler, odak, fare, gen=GEN, yuk=YUK)

    def oku():
        gen, yuk, piksel = screendump(q.f, w / 'masaustu.ppm', q.response)
        assert (gen, yuk) == (GEN, YUK), (gen, yuk)
        if piksel == beklenen:
            return True
        for y in range(yuk):
            bas = y * gen * 3
            son = bas + gen * 3
            if piksel[bas:son] != beklenen[bas:son]:
                return y, piksel[bas:bas+24].hex()

    bekle(ad, oku, lambda durum: durum is True, sure=5, surec=c.surec)


def git(q, x, y):
    q.call('input-send-event', {'events': [
        {'type': 'abs', 'data': {'axis': a, 'value': round(p * 32767 / (boy - 1))}}
        for a, p, boy in (('x', x, GEN), ('y', y, YUK))
    ]})


def dugme(q, bas, ad='left'):
    q.call('input-send-event', {'events': [{'type': 'btn', 'data': {'button': ad, 'down': bas}}]})


def ac(c):
    c.yaz(b'baslat masaustu\n')
    hazir, alanlar = arm_hazir(c, cubuk=False)
    assert hazir == b'MASAUSTU HAZIR 640x400'
    b = (2, 192, 128)
    hedef = kare(((1, 64, 64), b), 2, (0, 0), gen=GEN, yuk=YUK)
    assert alanlar == [s for s in ozetler(hedef, GEN, YUK, b) if not s.startswith(b'EKRAN OZET cubuk ')]


def kos(w, imaj):
    with kabuk_ac(w / 'aygitsiz', imaj, False, ek=TABLET) as (c, _, _):
        c.komut('baslat masaustu', b'HATA ramfb yok\n')
    with kabuk_ac(w / 'tabletsiz', imaj, True, ek=('-device', 'virtio-keyboard-device')) as (c, _, _):
        c.komut('baslat masaustu', b'HATA virtio tablet yok\n')
    with kabuk_ac(w / 'masa', imaj, True, ek=TABLET) as (c, q, _):
        kareler = w / 'masa'
        a, b = (1, 64, 64), (2, 192, 128)
        ac(c)
        gozle(kareler, c, q, (a, b), 2, (0, 0), 'ilk masaüstü')
        git(q, 80, 75)
        gozle(kareler, c, q, (a, b), 2, (80, 75), 'mutlak eksen')
        dugme(q, True, 'right')
        dugme(q, False, 'right')
        gozle(kareler, c, q, (a, b), 2, (80, 75), 'sağ düğme')
        dugme(q, True)
        gozle(kareler, c, q, (b, a), 1, (80, 75), 'sol düğme odağı')
        git(q, 128, 115)
        a = (1, 112, 104)
        gozle(kareler, c, q, (b, a), 1, (128, 115), 'başlıktan sürükleme')
        dugme(q, False)
        git(q, 458, 282)
        dugme(q, True)
        gozle(kareler, c, q, (a, b), 2, (458, 282), 'boyutlandırırken öne getirme')
        git(q, 639, 399)
        gozle(kareler, c, q, (a, (2, 192, 128, 448, 272)), 2, (639, 399), 'RAMFB sınırına büyütme')
        git(q, 110, 90)
        gozle(kareler, c, q, (a, (2, 192, 128, 64, 48)), 2, (110, 90), 'asgari boyuta küçültme')
        git(q, 458, 282)
        gozle(kareler, c, q, (a, b), 2, (458, 282), 'başlangıç boyutuna dönüş')
        dugme(q, False)
        git(q, 125, 145)
        dugme(q, True)
        gozle(kareler, c, q, (b, a), 1, (125, 145), 'içeriğe tıklayarak öne getirme')
        dugme(q, False)
        git(q, 550, 390)
        gozle(kareler, c, q, (b, a), 1, (550, 390), 'bırakma')
        dugme(q, True)
        dugme(q, False)
        gozle(kareler, c, q, (b, a), 1, (550, 390), 'boş masa tıklaması')
        git(q, 453, 140)
        dugme(q, True)
        gozle(kareler, c, q, (a,), 1, (453, 140), 'ikinci pencere kapandı')
        dugme(q, False)
        for x in range(500, 508):
            git(q, x, 392)
            gozle(kareler, c, q, (a,), 1, (x, 392), 'olay halkası başa sardı')
        c.yaz(b'\x1b')
        assert c.bekle(ISTEM) == ISTEM
        c.komut('echo masaustu-sonu', b'masaustu-sonu\n')
        ac(c)
        gozle(kareler, c, q, ((1, 64, 64), b), 2, (0, 0), 'kuyruk yeniden açıldı')
        c.yaz(b'q')
        assert c.bekle(ISTEM) == ISTEM
    print('ARM MASAUSTU OK RAMFB, tablet, odak, sürükleme, kapatma ve yeniden açılış', flush=True)


if __name__ == '__main__':
    hatalar = []
    for ad in ('kemgu', 'codegen'):
        try:
            with calisma_dizini(prefix=f'd33-arm-masa-{ad}-') as td:
                w = Path(td)
                kos(w, derle(w / 'cekirdek', Path('build') / ad, Path('build/kem_os_comb.kem')))
        except (AssertionError, RuntimeError, subprocess.CalledProcessError, TimeoutError) as e:
            print_exc()
            hatalar.append((ad, str(e)))
    assert not hatalar, hatalar
