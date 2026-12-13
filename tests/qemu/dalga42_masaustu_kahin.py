"""İki derleyicinin masaüstünü bağımsız PSF ve dikdörtgen modeliyle doğrular."""

import argparse
from pathlib import Path
import re
from statistics import median
import struct
from time import perf_counter

from bekle import bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import BASLIK, GEN, ODAK, YUK, dugme, git, kare, uygulamayi_kapat, yazi
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar


def ekran(c, pencereler, odak, fare, terminaller, asama, *, gecis=(), gen=GEN, yuk=YUK):
    beklenen = bytearray(kare(pencereler, odak, fare, terminaller, denetimler=True, gen=gen, yuk=yuk))

    def satir(x, y, gen, renk):
        bas = 3 * (gen * y + x)
        beklenen[bas:bas + gen * 3] = renk * gen

    for i, kimlik in enumerate(gecis):
        x = 8 + i * 32
        for y in range(16):
            satir(x, y, 32, ODAK if kimlik == odak else BASLIK)
        yazi(satir, x, 0, f' {kimlik:<2} ')

    return ekran_bekle(c, beklenen, asama, gen, yuk)


def ekran_bekle(c, beklenen, asama, gen, yuk):
    yol = c.w / 'dalga42-masaustu.ppm'

    def olc():
        cikis = re.search(rb'\[masaustu\.elf pid=\d+ (?:SONLANDIRILDI:|cikis=)[^\n]*', c.output()[len(c.expected):])
        assert not cikis, cikis[0] if cikis else None
        ekran_gen, ekran_yuk, piksel = screendump(c.q.f, yol, c.q.response)
        assert ekran_gen >= gen and ekran_yuk >= yuk, (ekran_gen, ekran_yuk)
        for y in range(yuk):
            bas = y * gen * 3
            sat = piksel[y * ekran_gen * 3:(y * ekran_gen + gen) * 3]
            if sat != beklenen[bas:bas + gen * 3]:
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


def dugme_bekle(c, bas):
    halka = c.sayi('ps2_irq_fare')

    def konum():
        return struct.unpack('<QQ', c.mem(halka, 16))

    _, ilk = konum()
    dugme(c, bas)
    bekle('PS/2 fare düğmesi', konum, lambda k: k[0] == k[1] and k[1] != ilk,
          sure=4, aralik=.002, surec=c.p)


def pencere_islemleri(c, ornek=None):
    konum = len(c.output())
    c.input('baslat masaustu terminal 2')
    a, b = (1, 64, 64), (2, 192, 128)
    ts = {1: ['> '], 2: ['> ']}
    ekran(c, (a, b), 2, (0, 0), ts, 'pencere denetimleri')

    def tasi(ilk, son, p, asama):
        git(c, *ilk)
        dugme_bekle(c, True)
        git(c, *son)
        dugme_bekle(c, False)
        fare = (min(639, max(son[0], 0)), min(359, max(son[1], 0)))
        ekran(c, (a, p), 2, fare, ts, asama)

    tasi((192, 180), (160, 180), (2, 160, 128, 304, 160), 'sol kenar')
    tasi((463, 200), (510, 200), (2, 160, 128, 351, 160), 'sağ kenar')
    tasi((230, 128), (230, 90), (2, 160, 90, 351, 198), 'üst kenar')
    tasi((250, 287), (250, 400), (2, 160, 90, 351, 270), 'alt kenar ekran sınırında')
    dar = (2, 160, 90, 64, 48)
    tasi((510, 359), (110, 64), dar, 'köşe asgari boyutta')
    tasinan = (2, 0, 0, 64, 48)
    tasi((168, 104), (0, 0), tasinan, 'dışarı sürüklenen pencerenin kırpılması')

    def iki_tik(x, y):
        git(c, x, y)
        for _ in range(2):
            dugme_bekle(c, True)
            dugme_bekle(c, False)

    git(c, 12, 12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ilk_tik = c.tik()
    bekle('Çift tıklama aralığı doldu', c.tik, lambda tik: tik >= ilk_tik + 40,
          sure=5, surec=c.p)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a, tasinan), 2, (12, 12), ts, 'aralıklı iki tık büyütmez')
    git(c, 18, 15)
    iki_tik(18, 15)
    yol = ekran(c, (a, (2, 0, 0, 640, 360)), 2, (18, 15), ts, 'çift tıkla büyütme')
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    iki_tik(32, 12)
    ekran(c, (a, tasinan), 2, (32, 12), ts, 'çift tıkla önceki geometri')
    git(c, 30, 12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a,), 1, (30, 12), ts, 'küçültme ve odak devri')
    git(c, 175, 376)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a, tasinan), 2, (175, 359), ts, 'görev çubuğundan geri açma')
    git(c, 50, 12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a,), 1, (50, 12), ts, 'kapatma')
    git(c, 175, 376)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a,), 1, (175, 359), ts, 'kapalı pencere geri gelmez')
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 2')
    print('DALGA42 PENCERE OK dört kenar, köşe, asgari boyut, kırpma, küçültme, büyütme ve kapatma')


def cizim_kos(c, ornek=None):
    from dalga33_pencere_kahin import fare_olayi

    def gecersiz(cikti):
        assert re.fullmatch(rb'\[masaustu\.elf pid=\d+ cikis=2\]\n', cikti), cikti

    c.run('baslat masaustu terminal 9 --tam-ekran', gecersiz)
    konum = len(c.output())
    c.input('baslat masaustu terminal 8 --tam-ekran')
    gen, yuk = 1280, 776
    pencereler = [(i, 64 + (i - 1) * 16, 64 + (i - 1) * 8) for i in range(1, 9)]
    pencereler[1] = (2, 192, 128)
    ts = {i: ['> '] for i in range(1, 9)}
    ekran(c, pencereler, 8, (0, 0), ts, 'tam ekran sekiz terminal', gen=gen, yuk=yuk)
    git(c, 220, 135)
    dugme_bekle(c, True)
    sureler, alanlar = [], []
    for i in range(1, 13):
        x = 220 + 12 * i
        pencereler[-1] = (8, 176 + 12 * i, 120)
        beklenen = kare(pencereler, 8, (x, 135), ts, gen=gen, yuk=yuk, denetimler=True)
        once = c.sayi('ksv_sunulan_piksel')
        bas = perf_counter()
        fare_olayi(c, 'rel', axis='x', value=12)
        yol = ekran_bekle(c, beklenen, f'sürükleme karesi {i}', gen, yuk)
        sureler.append((perf_counter() - bas) * 1000)
        alan = c.sayi('ksv_sunulan_piksel') - once
        assert alan == (272 + 12) * 160, ('eski ve yeni alan birleşimi', i, alan)
        alanlar.append(alan)
    dugme_bekle(c, False)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 8 --tam-ekran')
    print(f'DALGA42 CIZIM OK {len(sureler)} kare, '
          f'medyan={median(sureler):.1f} ms, en_uzun={max(sureler):.1f} ms, '
          f'kare_basina={set(alanlar).pop()} piksel')


def main():
    from surec_kahin import SurecConsole

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--ornek', type=Path)
    p.add_argument('--kaynak', default='test/kullanici/masaustu.kem')
    senaryolar = {'odak': odak_kos, 'islemler': pencere_islemleri, 'cizim': cizim_kos}
    p.add_argument('--senaryo', choices=senaryolar, default='odak')
    a = p.parse_args()
    w = a.calisma.resolve()
    elf = w / 'masaustu.elf'
    derle(a.derleyici, a.kaynak, elf)
    usb, nvme, sata = imajlar(w, {'masaustu.elf': elf.read_bytes()})
    coz = (1280, 800) if a.senaryo == 'cizim' else None
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=coz, ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        senaryolar[a.senaryo](c, a.ornek)
        c.shutdown()


if __name__ == '__main__':
    main()
