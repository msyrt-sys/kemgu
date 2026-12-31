"""Başlık ve onay hasarını her adımda tam çizimle karşılaştır."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from olcum import ISLER, KAYNAK, bekle, degis, kur, m, oku
import masa


def karsilastir(w, s):
    # Ayarlar'ı olağan pencere hasarıyla çiz. Sayacı bu sınamada açma.
    adlar = [ad for ad, _, _ in ISLER]
    isler = [('ac', ['ac135=MENU_AYARLAR;'], 't.tur==MENU_AYARLAR'), *ISLER]
    with patch.object(masa, 'KARE', adlar):
        disk = kur(w, masa.kaynak(s, isler, True))
    fark = []
    img = Path('build/kem_os.img').resolve()
    with m.kabuk_ac(w/'q', img, True, disk=disk,
                    ek=('-device', 'virtio-keyboard-device', '-no-reboot')) as (k, q, _):
        assert q.call('query-mice') == [] and not q.call('query-kvm')['enabled']
        m.yonetici_giris(k)
        c = m.Tablet(w, k, q, img)

        def oku_kare(isaret):
            bekle(isaret, k.seri.read_bytes, lambda x: isaret.encode()+b'\n' in x, surec=k.surec)
            g, h, rgb = masa.screendump(q.f, w/'kare.ppm', q.response)
            assert (g, h) == (1280, 800) and len(rgb) == g*h*3
            c.vurus('ret')
            return rgb

        for ad in adlar:
            ham = oku_kare('KARE261 '+ad)
            tam = oku_kare('TAM261 '+ad)
            if ham != tam:
                i = next(i for i, (a, b) in enumerate(zip(ham, tam)) if a != b)//3
                fark.append(ad)
                print('FARK278', ad, i%1280, i//1280)
            else:
                print('TAM278', ad)
        b = bekle('bitiş', k.seri.read_bytes, lambda x: b'BITTI261\n' in x, surec=k.surec)
        assert b.count(b'OK261 ') == len(isler) and b'RET261' not in b
    return fark


def boz(s):
    # İki çizim alanının da alt satırını atla. Mantıksal odak değişse
    # bile önceki çerçevenin ya da alt çizginin izi kalmalı.
    s = degis(s, 'p.y+DENETIM_UST,dx,DENETIM));', 'p.y+DENETIM_UST,dx,DENETIM-1));')
    return degis(s, 'a.yuk=3; a.gen=2*KUTU_DUGME', 'a.yuk=2; a.gen=2*KUTU_DUGME')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kaynak = oku(KAYNAK)
    for s, beklenen in [(kaynak, []), (boz(kaynak), ['baslik', 'ileri', 'geri', 'don',
                                                     'vazgec', 'sag', 'sol', 'ters'])]:
        with TemporaryDirectory(dir='build', prefix='rgb278-') as td:
            fark = karsilastir(Path(td).resolve(), s)
            assert fark == beklenen, fark
