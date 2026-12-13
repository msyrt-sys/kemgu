"""İki derleyicinin masaüstünü bağımsız PSF ve dikdörtgen modeliyle doğrular."""

import argparse
from pathlib import Path
import re

from bekle import bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import BASLIK, GEN, ODAK, YUK, dugme, git, kare, uygulamayi_kapat, yazi
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar


def ekran(c, pencereler, odak, fare, terminaller, asama, *, gecis=()):
    beklenen = bytearray(kare(pencereler, odak, fare, terminaller))

    def satir(x, y, gen, renk):
        bas = 3 * (GEN * y + x)
        beklenen[bas:bas + gen * 3] = renk * gen

    for i, kimlik in enumerate(gecis):
        x = 8 + i * 32
        for y in range(16):
            satir(x, y, 32, ODAK if kimlik == odak else BASLIK)
        yazi(satir, x, 0, f' {kimlik:<2} ')

    yol = c.w / 'dalga42-masaustu.ppm'

    def olc():
        cikis = re.search(rb'\[masaustu\.elf pid=\d+ (?:SONLANDIRILDI:|cikis=)[^\n]*', c.output()[len(c.expected):])
        assert not cikis, cikis[0] if cikis else None
        gen, yuk, piksel = screendump(c.q.f, yol, c.q.response)
        assert gen >= GEN and yuk >= YUK, (gen, yuk)
        for y in range(YUK):
            bas = y * GEN * 3
            sat = piksel[y * gen * 3:(y * gen + GEN) * 3]
            if sat != beklenen[bas:bas + GEN * 3]:
                x = next(i // 3 for i, (a, b) in enumerate(zip(sat, beklenen[bas:])) if a != b)
                return x, y, sat[x * 3:x * 3 + 3].hex(), beklenen[bas + x * 3:bas + x * 3 + 3].hex()
        return 'tamam'

    bekle(f'Dalga 42 {asama} (x, y, ölçülen, beklenen)', olc,
          lambda deger: deger == 'tamam', sure=15, surec=c.p)
    return yol


def odak_kos(c, ornek=None):
    def gecersiz(cikti):
        assert re.fullmatch(rb'\[masaustu\.elf pid=\d+ cikis=2\]\n', cikti), cikti

    c.run('baslat masaustu terminal 17', gecersiz)
    konum = len(c.output())
    c.input('baslat masaustu terminal 16')
    pencereler = [(i, 64 + (i - 1) * 16, 64 + (i - 1) * 8) for i in range(1, 17)]
    pencereler[1] = (2, 192, 128)
    terminaller = {i: ['> '] for i in range(1, 17)}

    def odakla(kimlik):
        p = next(p for p in pencereler if p[0] == kimlik)
        pencereler.remove(p)
        pencereler.append(p)

    ekran(c, pencereler, 16, (0, 0), terminaller, 'on altı terminal')
    git(c, 75, 108)
    dugme(c, True)
    odakla(1)
    ekran(c, pencereler, 1, (75, 108), terminaller, 'görünen kenara tıklama')
    dugme(c, False)
    c.key('a', True)
    c.key('a', False)
    terminaller[1] = ['> a']
    ekran(c, pencereler, 1, (75, 108), terminaller, 'girdi yalnız birinci terminalde')
    sira = [1, *range(16, 1, -1)]
    c.key('alt', True)
    for kimlik in (16, 15):
        c.key('tab', True)
        odakla(kimlik)
        yol = ekran(c, pencereler, kimlik, (75, 108), terminaller, 'Alt+Tab', gecis=sira)
        c.key('tab', False)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    c.key('alt', False)
    ekran(c, pencereler, 15, (75, 108), terminaller, 'Alt bırakılınca liste gizlenir')
    c.key('b', True)
    c.key('b', False)
    terminaller[15] = ['> b']
    ekran(c, pencereler, 15, (75, 108), terminaller, 'girdi yalnız yeni odakta')
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 16')
    print('DALGA42 ODAK OK 16 terminal, kapasite reddi, tıklama, iki Alt+Tab ve bağımsız girdi')


def main():
    from surec_kahin import SurecConsole

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--ornek', type=Path)
    p.add_argument('--kaynak', default='test/kullanici/masaustu.kem')
    a = p.parse_args()
    w = a.calisma.resolve()
    elf = w / 'masaustu.elf'
    derle(a.derleyici, a.kaynak, elf)
    usb, nvme, sata = imajlar(w, {'masaustu.elf': elf.read_bytes()})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        odak_kos(c, a.ornek)
        c.shutdown()


if __name__ == '__main__':
    main()
