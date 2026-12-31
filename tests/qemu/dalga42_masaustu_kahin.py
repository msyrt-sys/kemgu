"""İki derleyicinin masaüstünü bağımsız PSF ve dikdörtgen modeliyle doğrular."""

import argparse
from datetime import datetime, timedelta
from pathlib import Path
import re
import socket
from statistics import median
import struct
from time import perf_counter
import zlib

import gorunum139 as r
from bekle import EkranIzi, bekle, tik_bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import BASLIK, CUBUK_ARKA, GEN, KENAR, ODAK, YUK, dugme, git, kare, uygulamayi_kapat, yazi
from psf_kahin import font_yukle, glif_ciz, screendump
from surec_elf import derle
from tus import ps2_bayt
from surec_imaj import imajlar


def ekran(c, pencereler, odak, fare, terminaller, asama, *, gecis=(), gen=GEN, yuk=YUK, duvar=False):
    if duvar:
        from masa_model139 import model
        *gecmis, son = terminaller[odak]
        assert son.startswith('> '), son
        veri = model(gen, yuk+24, pencereler, odak, fare, son[2:], gecmis=gecmis)
        return ekran_bekle(c, veri[:gen*yuk*3], asama, gen, yuk)
    beklenen = bytearray(kare(pencereler, odak, fare, terminaller, denetimler=True, gen=gen, yuk=yuk, duvar=duvar))

    def satir(x, y, adet, renk):
        bas = 3 * (gen * y + x)
        beklenen[bas:bas + adet * 3] = renk * adet

    for i, kimlik in enumerate(gecis):
        x = 8 + i * 32
        for y in range(16):
            satir(x, y, 32, ODAK if kimlik == odak else BASLIK)
        yazi(satir, x, 0, f' {kimlik:<2} ')

    return ekran_bekle(c, beklenen, asama, gen, yuk)


def ekran_bekle(c, beklenen, asama, gen, yuk):
    yol = c.w / 'dalga42-masaustu.ppm'

    def olc():
        cikis = re.search(rb'\[masaustu\.elf pid=\d+ (?:SONLANDIRILDI:|cikis=)[^\n]*', c.output()[len(c.expected):], re.I)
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
    tus_bekle(c, 'a', True)
    tus_bekle(c, 'a', False)
    terminaller[1] = ['> a']
    ekran(c, pencereler, 1, (75, 108), terminaller, 'girdi yalnız birinci terminalde')
    sira = [1, *range(16, 1, -1)]
    tus_bekle(c, 'alt', True)
    for kimlik in (16, 15):
        tus_bekle(c, 'tab', True)
        odakla(kimlik)
        yol = ekran(c, pencereler, kimlik, (75, 108), terminaller, 'Alt+Tab', gecis=sira)
        tus_bekle(c, 'tab', False)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    tus_bekle(c, 'alt', False)
    ekran(c, pencereler, 15, (75, 108), terminaller, 'Alt bırakılınca liste gizlenir')
    tus_bekle(c, 'b', True)
    tus_bekle(c, 'b', False)
    terminaller[15] = ['> b']
    ekran(c, pencereler, 15, (75, 108), terminaller, 'girdi yalnız yeni odakta')
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 16')
    print('DALGA42 ODAK OK 16 terminal, kapasite reddi, tıklama, iki Alt+Tab ve bağımsız girdi')


def ps2_bekle(c, sembol, olay, en_az=1):
    halka = c.sayi(sembol)

    def konum():
        return struct.unpack('<QQ', c.mem(halka, 16))

    _, ilk = konum()
    olay()
    bekle(sembol, konum, lambda k: k[0] == k[1] and (k[1]-ilk) % 1024 >= en_az,
          sure=4, aralik=.002, surec=c.p)


def dugme_bekle(c, bas):
    ps2_bekle(c, 'ps2_irq_fare', lambda: dugme(c, bas))


def cift_tikla(c):
    # Dört PS/2 raporunu araya bellek okuması sokmadan gönder. Her birinin
    # düğme bitini ve halkanın son bayta kadar tüketildiğini denetle.
    halka = c.sayi('ps2_irq_fare')
    assert halka

    def konum():
        return struct.unpack('<QQQ', c.mem(halka, 24))

    _, ilk, _ = bekle('Fare boş', konum, lambda k: k[0] == k[1] and not k[2],
                      sure=4, aralik=.002, surec=c.p)
    for bas in (True, False)*2:
        dugme(c, bas)
    son = (ilk+16) % 1024
    bekle('Çift tıklama', konum, lambda k: k == (son, son, 0), sure=4, aralik=.002, surec=c.p)
    baytlar = c.mem(halka+24, 1024)
    assert [baytlar[(ilk+i*4) % 1024] & 1 for i in range(4)] == [1, 0, 1, 0]


def tus_bekle(c, ad, bas):
    ps2_bekle(c, 'ps2_irq_klavye', lambda: c.tus_gonder(ad, bas), ps2_bayt(ad))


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

    git(c, 8, 12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ilk_tik = c.tik()
    tik_bekle(c.tik, 40, ilk=ilk_tik, ad='Çift tıklama aralığı doldu', surec=c.p, aralik=.01)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a, tasinan), 2, (8, 12), ts, 'aralıklı iki tık büyütmez')
    git(c, 6, 15)
    iki_tik(6, 15)
    yol = ekran(c, (a, (2, 0, 0, 640, 360)), 2, (6, 15), ts, 'çift tıkla büyütme')
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    iki_tik(32, 12)
    ekran(c, (a, tasinan), 2, (32, 12), ts, 'çift tıkla önceki geometri')
    git(c, 30, 12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a,), 1, (30, 12), ts, 'küçültme ve odak devri')
    git(c, 215, 376)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a, tasinan), 2, (215, 359), ts, 'görev çubuğundan geri açma')
    git(c, 50, 12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a,), 1, (50, 12), ts, 'kapatma')
    git(c, 215, 376)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    ekran(c, (a,), 1, (215, 359), ts, 'kapalı pencere geri gelmez')
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 2')
    print('DALGA42 PENCERE OK dört kenar, köşe, asgari boyut, kırpma, küçültme, büyütme ve kapatma')


def cizim_kos(c, ornek=None, *, profil=None, golge=False):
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
    ilk = kare(pencereler, 8, (0, 0), ts, gen=gen, yuk=yuk, denetimler=True, golge=golge)
    ekran_bekle(c, ilk, 'tam ekran sekiz terminal', gen, yuk)
    git(c, 220, 135)
    dugme_bekle(c, True)
    if profil is None:
        # Saat çubuğundan bağımsız olarak bütün çalışma alanını karşılaştır.
        baslangic = kare(pencereler, 8, (220, 135), ts, gen=gen, yuk=yuk, denetimler=True, golge=golge)

        def goruntu(asama):
            ppm = ekran_bekle(c, baslangic, asama, gen, yuk).read_bytes()
            baslik, boyut, ust, veri = ppm.split(b'\n', 3)
            assert (baslik, boyut, ust) == (b'P6', b'1280 800', b'255')
            return veri[:gen*yuk*3]

        onceki = goruntu('sürüklemeden önce')
    sureler, alanlar = [], []
    for i in range(1, 13):
        x = 220 + 12 * i
        pencereler[-1] = (8, 176 + 12 * i, 120)
        beklenen = kare(pencereler, 8, (x, 135), ts, gen=gen, yuk=yuk, denetimler=True, golge=golge)
        once = c.sayi('ksv_sunulan_piksel')
        bas = perf_counter()
        fare_olayi(c, 'rel', axis='x', value=12)
        yol = ekran_bekle(c, beklenen, f'sürükleme karesi {i}', gen, yuk)
        sureler.append((perf_counter() - bas) * 1000)
        alan = c.sayi('ksv_sunulan_piksel') - once
        ek = 6 if golge else 0
        assert alan == (272 + 12 + ek) * (160 + ek), ('eski ve yeni alan birleşimi', i, alan)
        alanlar.append(alan)
        if profil is not None:
            profil(c, i)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    if profil is None:
        # PS/2 kuyruğu boşalmadan sonraki göreli hareketi gönderme.
        for i in reversed(range(12)):
            git(c, 220 + 12 * i, 135)
        assert goruntu('başlangıç noktasına dönüş') == onceki
    dugme_bekle(c, False)
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 8 --tam-ekran')
    print(f'DALGA42 CIZIM OK {len(sureler)} kare, '
          f'medyan={median(sureler):.1f} ms, en_uzun={max(sureler):.1f} ms, '
          f'kare_basina={set(alanlar).pop()} piksel')
    return sureler


def acilis_kos(c, ornek=None):
    gen, yuk = 1280, 776
    pencereler = (r.pencere(gen, yuk+24),)
    ts = {1: ['> ']}
    yol = ekran(c, pencereler, 1, (0, 0), ts, 'doğrudan masaüstü açılışı',
                gen=gen, yuk=yuk, duvar=True)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    tus_bekle(c, 'a', True)
    tus_bekle(c, 'a', False)
    ts[1] = ['> a']
    with socket.socket(socket.AF_UNIX) as seri:
        seri.connect(str(c.w / 'dalga12-uart.sock'))
        seri.setblocking(False)

        def oku(veri):
            try:
                veri.extend(seri.recv(65536))
            except BlockingIOError:
                pass
            return bytes(veri)

        def komut(satir, beklenen):
            veri = bytearray()
            metin = satir.encode()
            for i, bayt in enumerate(metin, 1):
                seri.sendall(bytes([bayt]))
                bekle('Seri tuş yankısı', lambda: oku(veri),
                      lambda cikti: cikti.endswith(metin[:i]), sure=3, surec=c.p)
            seri.sendall(b'\r')
            if satir == 'masaustu ac':
                # KABUK_HAZIR komut kabulüdür. Dört özeti soketten de
                # tüketmeden PS/2'ye geçersek UART yazıcısı bloke olabilir.
                yeniden = bekle('Yeniden açılışın son bölgesi', lambda: oku(veri),
                                lambda v: b'\nEKRAN OZET icerik ' in v and v.endswith(b'\n'),
                                sure=15, surec=c.p)
                assert beklenen in yeniden and yeniden.count(b'MASAUSTU HAZIR 1280x800\n') == 1
                assert yeniden.count(b'\nEKRAN OZET ') == 4
                return yeniden
            return bekle(f'Seri kabuk {satir}', lambda: oku(veri),
                         lambda cikti: beklenen in cikti and cikti.endswith(b'KABUK_HAZIR\n'),
                         sure=15, surec=c.p)

        komut('echo seri-calisiyor', b'\nseri-calisiyor\n')
        ekran(c, pencereler, 1, (0, 0), ts, 'seri kabuk masaüstünü çizmez',
              gen=gen, yuk=yuk, duvar=True)
        komut('masaustu kapat', b'cikis=0]\n')
        komut('echo kabuk-geri', b'\nkabuk-geri\n')
        komut('masaustu kapat', b'masaustu acik degil')
        ekran_kabuk(c)
        komut('masaustu ac', b'KABUK_HAZIR\n')
        c.expected = c.output()
        ekran(c, pencereler, 1, (0, 0), {1: ['> ']}, 'seri komutla yeniden açılış',
              gen=gen, yuk=yuk, duvar=True)
        ilk = len(c.output())
        for harf in 'masaustu kapat\n':
            ad = {' ': 'spc', '\n': 'ret'}.get(harf, harf)
            tus_bekle(c, ad, True)
            tus_bekle(c, ad, False)
        bekle('Terminal komutuyla masaüstü çıkışı', lambda: c.output()[ilk:],
              lambda veri: b'cikis=0]\n' in veri and veri.endswith(b'KABUK_HAZIR\n'),
              sure=15, surec=c.p)
    c.expected = c.output()
    print('DALGA42 ACILIS OK ESP açılışı, bağımsız seri kabuk, tam ekran kabuğa dönüş ve yeniden açılış')


def ekran_kabuk(c):
    metin = 'kabuk-geri'
    gen, yuk = len(metin) * 8, 16
    alan = [0x102040] * (gen * yuk)
    font = font_yukle()
    for i, ch in enumerate(metin):
        glif_ciz(alan, gen, yuk, font, i * 8, 0, ord(ch), 0xffffff, 0x102040)
    beklenen = b''.join(piksel.to_bytes(3, 'big') for piksel in alan)

    def olc():
        w, h, px = screendump(c.q.f, c.w / 'dalga42-kabuk.ppm', c.q.response)
        for y in range(8, h - 16, 16):
            satir = b''.join(px[(w * (y + r) + 8) * 3:(w * (y + r) + 8 + gen) * 3] for r in range(yuk))
            if satir == beklenen:
                return True
        return False

    bekle('Geri dönen GOP kabuğunda seri komutun PSF glifleri', olc, sure=15, surec=c.p)


def cubuk_goruntu(gen, n, odak, kucuk, bellek, ag, saat, *, duvar=False, disk="--"):
    alan = bytearray(KENAR * gen + CUBUK_ARKA * (gen * 23))
    durum_x = gen - 368
    ilk = 80 if duvar else 8
    ayrilan = 400 if gen-ilk-n*176 >= 400 else 184
    adim = min(176, (gen-ayrilan-ilk)//n//8*8)
    dugme_gen = adim-8 if adim > 24 else adim

    def satir(x, y, adet, renk):
        bas = 3 * (gen * y + x)
        alan[bas:bas + adet * 3] = renk * adet

    if duvar:
        for y in range(4, 24):
            satir(8, y, 60, r.SECIM.to_bytes(3, 'big'))
        for y in range(8, 24):
            satir(8, y, 48, r.SECIM.to_bytes(3, 'big'))
        yazi(satir, 8, 8, ' KEMGU', on=r.BEYAZ.to_bytes(3, 'big'))
        yazi(satir, gen - 168, 8, 'TR-Q', on=r.IPUCU.to_bytes(3, 'big'))
        for dx in (280, 176, 80):
            if ilk+adim*n <= gen-dx or dx == 80:
                for y in range(8, 22):
                    satir((gen-dx)//8*8-1, y, 1, r.CIZGI.to_bytes(3, 'big'))
        for masa in range(4):
            for y in range(1, 4):
                satir(gen - 62 + masa * 10, y, 7, bytes.fromhex('68ce96' if masa == 0 else '8ba1bb'))
    for kimlik in range(1, n + 1):
        x = ilk + adim * (kimlik - 1)
        renk = r.ODAK.to_bytes(3, 'big') if kimlik == odak else CUBUK_ARKA if kimlik in kucuk else BASLIK
        for y in range(4, 24):
            satir(x, y, dugme_gen, renk)
        yazi(satir, x, 8, f'Terminal {kimlik}' if dugme_gen >= 96 else f'{kimlik:02d}')
    if ilk+adim*n <= durum_x:
        yazi(satir, durum_x, 8, f'Disk {disk}%', on=r.IPUCU.to_bytes(3, 'big'))
        yazi(satir, durum_x+96, 8, f'Bellek {bellek}%', on=r.IPUCU.to_bytes(3, 'big'))
    yer = gen - 640
    if ag:
        for x, bas in ((509, 14), (513, 10), (517, 6)):
            for y in range(bas, 18):
                satir(yer + x, y, 3, bytes.fromhex('68ce96'))
    else:
        for i in range(9):
            satir(yer + 511 + i, 8 + i, 1, bytes.fromhex('ed9998'))
            satir(yer + 519 - i, 8 + i, 1, bytes.fromhex('ed9998'))
    for x, adet, bas, son in ((538, 2, 7, 10), (544, 2, 7, 10), (536, 12, 10, 16), (541, 2, 16, 19)):
        for y in range(bas, son):
            satir(yer + x, y, adet, bytes.fromhex('e6eef5'))
    yazi(satir, gen - 72, 8, saat)
    return alan


def cubuk_kos(c, ornek=None):
    from program15_kahin import rtc_yolu

    rtc = rtc_yolu(c.q)
    yol = c.w / 'dalga42-cubuk.ppm'

    def cubuk(gen, y, n, odak, *, kucuk=(), ag=True, eski=None):
        def olc():
            ekran_gen, ekran_yuk, px = screendump(c.q.f, yol, c.q.response)
            assert ekran_gen >= gen and ekran_yuk >= y + 24
            gorunen = b''.join(px[r * ekran_gen * 3:(r * ekran_gen + gen) * 3] for r in range(y, y + 24))
            toplam, = struct.unpack('<I', c.mem(c.sayi('uefi_surec_ayirici') + 24, 4))
            bellek = (toplam - c.bos_cerceve()) * 100 // toplam
            d = c.q.call('qom-get', {'path': rtc, 'property': 'date'})
            an = datetime(2000, 1, 1, d['tm_hour'], d['tm_min'], d['tm_sec'])
            for fark in (0, -1, 1):
                saat = (an + timedelta(seconds=fark)).strftime('%H:%M:%S')
                if saat != eski and gorunen == cubuk_goruntu(gen, n, odak, kucuk, bellek, ag, saat):
                    return saat
            return None

        return bekle(f'Görev çubuğu {n} düğme, odak {odak}, ağ {ag}', olc, sure=15, surec=c.p)

    konum = len(c.output())
    c.input('baslat masaustu terminal 16')
    cubuk(640, 360, 16, 16)
    for x, odak, kucuk in ((380, 15, (16,)), (380, 16, ()), (64, 3, ()), (64, 16, (3,)), (420, 16, (3,))):
        git(c, x, 373)
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        cubuk(640, 360, 16, odak, kucuk=kucuk)
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 16')
    konum = len(c.output())
    c.input('baslat masaustu terminal 8 --tam-ekran')
    saat = cubuk(1280, 776, 8, 8)
    c.q.call('set_link', {'name': 'd42net', 'up': False})
    saat = cubuk(1280, 776, 8, 8, ag=False, eski=saat)
    c.q.call('set_link', {'name': 'd42net', 'up': True})
    cubuk(1280, 776, 8, 8, eski=saat)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal 8 --tam-ekran')
    print('DALGA42 CUBUK OK 16 düğme, odak ve küçültme, RTC, ağ, disk ve çerçeve belleği')


MENU_DOSYASI = b'ayarlar\nterminal\ndosyalar\nduzenle\ngoruntuleyici\nkapat\n'
MENU_ADLARI = ('Ayarlar', 'Terminal', 'Dosyalar', 'Düzenle', 'Görüntüleyici', 'Masaüstünden çık')


def menu_kos(c, ornek=None):
    gen, yuk = 1280, 776
    a, b = (r.pencere(gen, yuk+24, i) for i in (1, 2))
    fare = (40, 775)

    def tus(ad, *degistiriciler):
        for k in degistiriciler:
            tus_bekle(c, k, True)
        tus_bekle(c, ad, True)
        tus_bekle(c, ad, False)
        for k in reversed(degistiriciler):
            tus_bekle(c, k, False)

    def menu(pencereler, odak, secili, asama):
        from masa_model139 import model, menu as ciz, Image
        im = Image.frombytes('RGB', (gen, yuk+24), model(gen, yuk+24, pencereler, odak, fare))
        ciz(im, MENU_ADLARI, secili)
        return ekran_bekle(c, im.tobytes()[:gen*yuk*3], asama, gen, yuk)

    ekran(c, (a,), 1, (0, 0), {1: ['> ']}, 'menü öncesi', gen=gen, yuk=yuk, duvar=True)
    git(c, 40, 787)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    menu((a,), 1, 0, 'menü dosyası sırası')
    tus('down')
    yol = menu((a,), 1, 1, 'klavyeyle ikinci uygulama')
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    tus('ret')
    ekran(c, (a, b), 2, fare, {1: ['> '], 2: ['> ']}, 'menüden ikinci terminal', gen=gen, yuk=yuk, duvar=True)
    tus('f1', 'alt')
    menu((a, b), 2, 1, 'Alt+F1')
    tus('esc')
    ekran(c, (a, b), 2, fare, {1: ['> '], 2: ['> ']}, 'Esc yalnız menüyü kapatır', gen=gen, yuk=yuk, duvar=True)
    tus('f1', 'alt')
    tus('up')
    tus('up')
    menu((a, b), 2, 5, 'yukarıyla son öğeye sarma')
    ilk = len(c.output())
    tus('ret')
    bekle('Kapat menü öğesi', lambda: c.output()[ilk:],
          lambda veri: b'cikis=0]\n' in veri and veri.endswith(b'KABUK_HAZIR\n'),
          sure=15, surec=c.p)
    c.expected = c.output()
    print('DALGA42 MENU OK ESP sırası, fare, Alt+F1, oklar, Enter, Esc, ikinci terminal ve Kapat')


def duvar_ornekleri():
    rgb = tuple(tuple(bytes.fromhex(r) for r in satir.split()) for satir in (
        '203e58 25495e 28546b 2a6077',
        '284665 2f526c 356181 396986',
        '37536e 3a607b 416b88 487598',
    ))

    def png_kisim(ad, veri):
        return struct.pack('>I', len(veri)) + ad + veri + struct.pack('>I', zlib.crc32(ad + veri))

    png = (b'\x89PNG\r\n\x1a\n' + png_kisim(b'IHDR', struct.pack('>IIBBBBB', 4, 3, 8, 2, 0, 0, 0))
           + png_kisim(b'IDAT', zlib.compress(b''.join(b'\0' + b''.join(r) for r in rgb)))
           + png_kisim(b'IEND', b''))

    def jpeg_kisim(isaret, veri):
        return bytes((255, isaret)) + struct.pack('>H', len(veri) + 2) + veri

    # Sabit gri örnek: bir bileşen, DC ve AC sıfır, genlik 128.
    huffman = b'\x00\x01' + bytes(16) + b'\x10\x01' + bytes(16)
    jpeg = (b'\xff\xd8' + jpeg_kisim(0xdb, b'\0' + b'\1' * 64)
            + jpeg_kisim(0xc0, bytes((8, 0, 1, 0, 1, 1, 1, 17, 0)))
            + jpeg_kisim(0xc4, huffman) + jpeg_kisim(0xda, bytes((1, 1, 0, 0, 63, 0)))
            + b'\x3f\xff\xd9')
    bozuk = png[:-1] + bytes((png[-1] ^ 1,))
    return (('PNG', png, rgb), ('JPEG', jpeg, ((b'\x80' * 3,),)), ('bozuk PNG', bozuk, None))


def duvar_kos(c, bicim, resim, ornek=None):
    gen, yuk = 1280, 776
    from masa_model139 import Image, duvar, terminal, uygulama, yaz, kutu
    a, b, t = (r.pencere(gen, yuk+24, i) for i in (1, 2, 3))

    def goruntu(ps, odak, fare, asama):
        im = Image.new('RGB', (gen, yuk))
        duvar(im, resim, {(44, 108): "Merhaba", (44, 34): "Terminal"}.get(fare))
        for p in ps:
            if p == b:
                uygulama(im, p, 'Görüntüleyici', odak == 2)
                yaz(im, p[1]+8, p[2]+64, 'Merhaba Dünya — ğüşıöç')
                alt = p[2]+p[4]-24
                kutu(im, p[1]+8, alt, p[3]-16, 16, r.ALT)
                yaz(im, p[1]+8, alt, 'Görüntüleyici')
            else:
                terminal(im, p, odak, '')
        x, y = fare
        kutu(im, x-3, y, 7, 1, r.BEYAZ)
        kutu(im, x, y-3, 1, 7, r.BEYAZ)
        return ekran_bekle(c, im.tobytes(), asama, gen, yuk)

    def tik():
        dugme_bekle(c, True)
        dugme_bekle(c, False)

    goruntu((a,), 1, (0, 0), f'{bicim} duvar ve kısayollar')
    if bicim == 'PNG':
        git(c, 44, 108)
        tik()
        goruntu((a,), 1, (44, 108), 'tek tık belgeyi açmaz')
        once = c.tik()
        tik_bekle(c.tik, 45, ilk=once, ad='Simge çift tıklama aralığı doldu', surec=c.p, aralik=.01)
        cift_tikla(c)
        goruntu((a, b), 2, (44, 108), 'belge kısayolu')
        git(c, 44, 34)
        cift_tikla(c)
        yol = goruntu((a, b, t), 3, (44, 34), 'uygulama kısayolu')
        if ornek:
            ornek.write_bytes(yol.read_bytes())
    ilk = len(c.output())
    tus_bekle(c, 'esc', True)
    tus_bekle(c, 'esc', False)
    bekle('Duvar kâhini masaüstü çıkışı', lambda: c.output()[ilk:],
          lambda veri: b'cikis=0]\n' in veri and veri.endswith(b'KABUK_HAZIR\n'),
          sure=15, surec=c.p)
    c.expected = c.output()
    print(f'DALGA42 DUVAR OK {bicim}')


def tus_vur(c, ad, *degistiriciler):
    for k in degistiriciler:
        tus_bekle(c, k, True)
    tus_bekle(c, ad, True)
    tus_bekle(c, ad, False)
    for k in reversed(degistiriciler):
        tus_bekle(c, k, False)


from gorunum139 import ON, IC as IC_RENK, CIZGI


def uygulama_hucre(c, x, y, metin, *, on=ON, arka=IC_RENK, satirlar=1, olcek=1, sure=15, alt_cizgi=False, istem=False, girdi=False, numara_ayraci=False):
    gen = len(metin) * 8
    font = font_yukle()
    pikseller = [arka] * (gen * 16)
    for i, harf in enumerate(metin):
        glif_ciz(pikseller, gen, 16, font, i * 8, 0, ord(harf), on, arka)
    if istem:
        # Çizgi yalnız ilk fiziksel satırda, istemin iki hücresinden sonra.
        assert not girdi and metin.startswith('> ')
    if alt_cizgi:
        pikseller[-gen:] = [CIZGI]*gen
    if numara_ayraci and len(metin) > 5:
        # Düzenle çıktı satırında da altıncı hücrenin ilk sütununu örter.
        pikseller[40::gen] = [CIZGI]*16
    gen_ilk = gen
    gen = gen * olcek
    yuk = 16 * olcek
    hedef = b''.join(pikseller[(j // olcek) * gen_ilk + i // olcek].to_bytes(3, 'big')
                     for j in range(yuk) for i in range(gen))
    if istem or girdi:
        bas = 16*olcek if istem else 0
        hedef = hedef[:3*bas] + CIZGI.to_bytes(3, 'big')*(gen-bas) + hedef[3*gen:]
    yol = c.w / 'uygulama-hucre.ppm'
    iz = EkranIzi(c.p, hedef, gen * 3)

    def olc():
        ekran_gen, _, veri = screendump(c.q.f, yol, c.q.response)
        for aday in range(y, y + satirlar * yuk, yuk):
            olculen = b''.join(veri[(s * ekran_gen + x) * 3:(s * ekran_gen + x + gen) * 3]
                               for s in range(aday, aday + yuk))
            if olculen == hedef:
                return aday
            iz.gozle(olculen)
        return None

    deger = bekle(f'Masaüstü hücreleri {metin!r} ({x}, {y})', olc,
                  lambda aday: aday is not None, sure=sure, surec=c.p, ilerleme=iz)
    return deger, yol


def dosyalar_kos(c, ornek=None):
    from ag_arac_kahin import komut

    for k in ('yaz /ram/alpha.txt ornek', 'yaz /ram/beta.html sayfa', 'cd /ram'):
        komut(c, k)
    c.expected = c.output()
    komut_satiri = 'baslat masaustu oturum'
    konum = len(c.expected)
    c.input(komut_satiri)
    uygulama_hucre(c, *r.hucre(), '> ')
    tus_vur(c, 'f1', 'alt')
    tus_vur(c, 'down')
    tus_vur(c, 'ret')
    uygulama_hucre(c, *r.baslik(2), 'Dosyalar', arka=r.ODAK)
    uygulama_hucre(c, *r.hucre(2, satir=0), 'Diskler', arka=r.ALT)
    uygulama_hucre(c, *r.dosya(satir=0), '/ram', arka=r.ALT)
    uygulama_hucre(c, *r.hucre(2, satir=2), 'usb0p2', arka=r.ALT, satirlar=5)
    uygulama_hucre(c, *r.hucre(2, satir=2), 'nvme0p1', arka=r.ALT, satirlar=5)
    uygulama_hucre(c, *r.hucre(2, satir=2), 'sata0p1', arka=r.ALT, satirlar=5)

    def tikla(x, y):
        git(c, x, y)
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        git(c, 600, 400)

    uygulama_hucre(c, *r.dosya(), 'alpha.txt')
    uygulama_hucre(c, *r.dosya(satir=2), 'beta.html')
    tus_vur(c, 'f2')
    _, yol = uygulama_hucre(c, *r.dosya(), '[F] alpha.t', arka=r.SECIM, on=r.BEYAZ)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    tus_vur(c, 'f2')
    tikla(292, 184)
    uygulama_hucre(c, *r.dosya(), 'alpha.txt', arka=r.SECIM, on=r.BEYAZ)
    tus_vur(c, 'f5')
    uygulama_hucre(c, *r.istem(), 'Kopyala hedefi: ', arka=r.ALT)
    c.input('kopya.txt')
    uygulama_hucre(c, *r.dosya(satir=3), 'kopya.txt')
    tikla(292, 216)
    tus_vur(c, 'f6')
    uygulama_hucre(c, *r.istem(), 'Taşı hedefi: ', arka=r.ALT)
    c.input('tasinan.txt')
    uygulama_hucre(c, *r.dosya(satir=3), 'tasinan.txt')
    tikla(292, 216)
    tus_vur(c, 'delete')
    uygulama_hucre(c, *r.kutu(1280, 800), 'Silinsin mi? E/H', arka=r.BOLME, on=r.BEYAZ)
    tus_vur(c, 'h')
    uygulama_hucre(c, *r.dosya(satir=3), 'tasinan.txt', arka=r.SECIM, on=r.BEYAZ)
    tus_vur(c, 'delete')
    tus_vur(c, 'e')
    uygulama_hucre(c, *r.dosya(satir=3), '           ')
    tikla(292, 200)
    uygulama_hucre(c, *r.dosya(satir=2), 'beta.html', arka=r.SECIM, on=r.BEYAZ)
    git(c, 292, 200)
    cift_tikla(c)
    git(c, 600, 400)
    # HTML dosyası Görüntüleyici'de değil, daha dar olan Metin tarayıcı'da açılır.
    uygulama_hucre(c, *r.yalin(3, baslik=True), 'Metin tarayıcı', arka=r.PNC_ODAK)
    uygulamayi_kapat(c, konum, komut_satiri)
    liste = komut(c, 'ls /ram')
    assert b'alpha.txt' in liste and b'beta.html' in liste and b'tasinan.txt' not in liste, liste
    c.expected = c.output()
    print('DALGA42 DOSYALAR OK liste, simge, bölüm, kopyala, taşı, silme onayı ve dosya türü')


def masa_belge_ornekleri():
    return {'sayfa.html': '<p>Ağaç İş</p><p>İkinci satır</p>\n'.encode(),
            'resim.png': duvar_ornekleri()[0][1], 'bozuk.png': duvar_ornekleri()[2][1]}


def belgeler_kos(c, ornek=None):
    from ag_arac_kahin import komut

    kur = ['yaz /ram/bir.txt Bir', 'yaz /ram/iki.txt Iki']
    kur.extend(f'kopyala /diskler/usb0p2/veri/{ad} /ram/{ad}' for ad in masa_belge_ornekleri())
    for k in (*kur, 'cd /ram'):
        komut(c, k)
    c.expected = c.output()
    komut_satiri = 'baslat masaustu oturum'
    konum = len(c.expected)
    c.input(komut_satiri)
    uygulama_hucre(c, *r.hucre(), '> ')
    tus_vur(c, 'f1', 'alt')
    tus_vur(c, 'down')
    tus_vur(c, 'ret')
    uygulama_hucre(c, *r.baslik(2), 'Dosyalar', arka=r.ODAK)

    def ac(y, ad):
        # Örtüşen pencerelerin odak çizimi çift tıklama aralığına girmesin.
        git(c, 156, 108)
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        git(c, 1200, 600)
        uygulama_hucre(c, *r.baslik(2), 'Dosyalar', arka=r.ODAK)
        uygulama_hucre(c, 280, y, ad)
        git(c, 292, y + 8)
        cift_tikla(c)
        git(c, 1200, 600)

    def tasi(x, y, sx, sy):
        git(c, x, y)
        dugme_bekle(c, True)
        git(c, sx, sy)
        dugme_bekle(c, False)
        git(c, 1200, 600)

    ac(176, 'bir.txt')
    uygulama_hucre(c, *r.baslik(3), 'Düzenle', arka=r.ODAK)
    tasi(168, 138, 440, 42)
    uygulama_hucre(c, 408, 40, 'Düzenle', arka=r.ODAK)
    ac(192, 'iki.txt')
    uygulama_hucre(c, *r.baslik(4), 'Düzenle', arka=r.ODAK)
    tasi(184, 170, 520, 180)
    uygulama_hucre(c, 488, 178, 'Düzenle', arka=r.ODAK)
    tus_vur(c, 'end')
    tus_vur(c, 'x')
    tus_vur(c, 'end')
    uygulama_hucre(c, 544, 234, 'Ikix')
    tus_vur(c, 's', 'ctrl')
    uygulama_hucre(c, 488, 682, 'Kaydedildi', arka=r.ALT)

    git(c, 425, 42)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 1200, 600)
    tus_vur(c, 'end')
    tus_vur(c, 'y')
    uygulama_hucre(c, 464, 96, 'Biry')
    tus_vur(c, 'ret')
    tus_vur(c, 'z')
    uygulama_hucre(c, 464, 112, 'z')
    tus_vur(c, 's', 'ctrl')
    _, yol = uygulama_hucre(c, 408, 544, 'Kaydedildi', arka=r.ALT)
    tus_vur(c, 'tab', 'alt')
    uygulama_hucre(c, 544, 234, 'Ikix')
    if ornek:
        ornek.write_bytes(yol.read_bytes())

    ac(208, 'sayfa.html')
    uygulama_hucre(c, *r.yalin(5, satir=3), 'Ağaç İş')
    uygulama_hucre(c, *r.yalin(5, satir=4), 'İkinci satır')
    # Üç belge, dosya yöneticisinin giriş sütununun önünü kapatır.
    x, y = r.yalin(5, baslik=True)
    tasi(x+64, y+8, x+364, y+8)
    ac(224, 'resim.png')
    _, _, rgb = duvar_ornekleri()[0]

    def resim():
        gen, _, veri = screendump(c.q.f, c.w / 'pencerede-resim.ppm', c.q.response)
        for y in range(440):
            beklenen = b''.join(rgb[y * 3 // 440][x * 4 // 784] for x in range(784))
            bas = ((288 + y) * gen + 184) * 3
            if veri[bas:bas + 784 * 3] != beklenen:
                return False
        return True

    bekle('Penceredeki PNG renkleri', resim, sure=15, surec=c.p)
    tasi(216, 234, 460, 170)
    ac(240, 'bozuk.png')
    ileti = r.kutu(1280, 800, 7)
    uygulama_hucre(c, *ileti, 'Resim açılamadı: bozuk veya uyumsuz', arka=r.HATA, on=r.HATA_ON)
    tus_vur(c, 'ret')
    uygulama_hucre(c, *ileti, ' '*34)
    uygulamayi_kapat(c, konum, komut_satiri)
    assert b'Biry\nz\n' in komut(c, 'cat /ram/bir.txt')
    assert b'Ikix\n' in komut(c, 'cat /ram/iki.txt')
    c.expected = c.output()
    print('DALGA42 BELGELER OK iki düzenleyici, kayıt, HTML, PNG ve bozuk resim')


def pano_kos(c, ornek=None):
    komut = 'baslat masaustu oturum'
    konum = len(c.output())
    c.input(komut)
    x, y = r.hucre()
    uygulama_hucre(c, x, y, '> ')
    c.input('echo Pano')
    uygulama_hucre(c, x, y+16, 'Pano')
    git(c, x+2, y+24)
    dugme_bekle(c, True)
    git(c, x+3, y+24)
    git(c, x+26, y+24)
    dugme_bekle(c, False)
    git(c, 1200, 600)
    uygulama_hucre(c, x, y+16, 'Pano', on=r.IC, arka=r.ON)
    tus_vur(c, 'c', 'ctrl')

    tus_vur(c, 'f1', 'alt')
    tus_vur(c, 'down')
    tus_vur(c, 'down')
    tus_vur(c, 'ret')
    uygulama_hucre(c, *r.baslik(2), 'Düzenle', arka=r.ODAK)
    bx, by = r.baslik(2)
    ex, ey = r.belge(2)
    dx = 320
    git(c, bx+40, by+4)
    dugme_bekle(c, True)
    git(c, bx+40+dx, by+4)
    dugme_bekle(c, False)
    git(c, 1200, 600)
    tus_vur(c, 'v', 'ctrl')
    uygulama_hucre(c, ex+dx, ey, 'Pano')
    tus_vur(c, 'end')
    tus_vur(c, 's')
    uygulama_hucre(c, ex+dx, ey, 'Panos')
    tus_vur(c, 'home', 'shift')
    tus_vur(c, 'c', 'ctrl')

    git(c, *r.baslik())
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 1200, 600)
    tus_vur(c, 'v', 'ctrl')
    _, yol = uygulama_hucre(c, x, y+32, '> Panos', istem=True)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    tus_vur(c, 'c', 'ctrl')
    uygulama_hucre(c, x, y+32, '^C')
    c.input('yardim')
    uygulama_hucre(c, x, y+48, 'Pano: Ctrl+C ve Ctrl+V', satirlar=5)
    tus_vur(c, 'esc')
    kx, ky = r.kutu(1280, 800)
    uygulama_hucre(c, kx+dx, ky, 'Kaydetmeden kapat? E/H', arka=r.BOLME, on=r.BEYAZ)
    tus_vur(c, 'e')
    uygulamayi_kapat(c, konum, komut)
    print('DALGA42 PANO OK terminalden düzenleyiciye, değiştirilmiş metin geri, seçimsiz Ctrl+C')


def surukle_kos(c, ornek=None):
    from ag_arac_kahin import komut

    for satir in ('yaz /ram/ilk.txt Birinci', 'yaz /ram/ikinci.txt Ikinci', 'cd /ram'):
        komut(c, satir)
    c.expected = c.output()
    masa = 'baslat masaustu oturum'
    konum = len(c.expected)
    c.input(masa)
    uygulama_hucre(c, *r.hucre(), '> ')
    tus_vur(c, 'f1', 'alt')
    for _ in range(2):
        tus_vur(c, 'down')
    tus_vur(c, 'ret')
    uygulama_hucre(c, *r.baslik(2), 'Düzenle', arka=r.ODAK)

    def surukle(x, y, sx, sy):
        git(c, x, y)
        dugme_bekle(c, True)
        git(c, x + 1, y)
        git(c, sx, sy)
        dugme_bekle(c, False)
        git(c, 1200, 600)

    bx, by = r.baslik(2)
    dx = 320
    surukle(bx+40, by+4, bx+40+dx, by+4)
    ex, ey = r.belge(2)
    ax, ay = r.durum()
    fx, fy = r.dosya(3)
    # Dosyalar öndeyken düzenleyicinin sağ bölümü açıkta kalır.
    hedef = ex+dx+480, ey+8
    tus_vur(c, 'f1', 'alt')
    tus_vur(c, 'up')
    tus_vur(c, 'ret')
    uygulama_hucre(c, *r.baslik(3), 'Dosyalar', arka=r.ODAK)
    uygulama_hucre(c, fx, fy, 'ilk.txt')
    uygulama_hucre(c, fx, fy+16, 'ikinci.txt')
    surukle(fx+6, fy+8, *r.hucre())
    uygulama_hucre(c, *r.hucre(), '> ')
    # Terminale bırakma odağı Dosyalar'da tutar. Dosyalar, düzenleyicinin
    # durum satırını örttüğünden belgeyi görünür başlığından öne al.
    git(c, bx+dx+40, by+4)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 1200, 600)
    uygulama_hucre(c, ax+dx, ay, 'İsimsiz', arka=r.ALT)
    once = c.tik()
    tik_bekle(c.tik, 45, ilk=once, ad='Dosya çift tıklama aralığı doldu', surec=c.p, aralik=.01)

    surukle(fx+6, fy+8, *hedef)
    uygulama_hucre(c, ex+dx, ey, 'B', arka=r.ODAK)
    uygulama_hucre(c, ex+dx+8, ey, 'irinci')
    _, yol = uygulama_hucre(c, ax+dx, ay, '/ram/ilk.txt', arka=r.ALT)
    if ornek:
        ornek.write_bytes(yol.read_bytes())

    tus_vur(c, 'end')
    tus_vur(c, 'x')
    uygulama_hucre(c, ex+dx, ey, 'Birincix')
    surukle(fx+6, fy+24, *hedef)
    uygulama_hucre(c, ax+dx, ay, 'Önce belgeyi kaydedin', arka=r.ALT)
    uygulama_hucre(c, ex+dx, ey, 'Birincix')
    tus_vur(c, 'esc')
    kx, ky = r.kutu(1280, 800)
    uygulama_hucre(c, kx+dx, ky, 'Kaydetmeden kapat? E/H', arka=r.BOLME, on=r.BEYAZ)
    tus_vur(c, 'e')
    uygulamayi_kapat(c, konum, masa)
    c.expected = c.output()
    print('DALGA42 SÜRÜKLE OK belge açıldı, terminale ve değişmiş belgeye bırakma dosyayı değiştirmedi')


def seri_komut(c, seri, satir, beklenen, sure=15):
    seri.setblocking(False)
    veri = bytearray()
    metin = satir.encode()

    def oku():
        try:
            veri.extend(seri.recv(65536))
        except BlockingIOError:
            pass
        return bytes(veri)

    for i, bayt in enumerate(metin, 1):
        # Hazır ve ekran özeti satırları tuş yankısıyla aynı recv'de gelebilir.
        # Önceki tuşun yankısını yeni bir onay sayma.
        bas = len(veri)
        seri.sendall(bytes([bayt]))
        bekle('Seri tuş yankısı', oku, lambda cikti: b'> ' + metin[:i] in cikti[bas:], sure=3, surec=c.p)
    seri.sendall(b'\r')
    return bekle(f'Seri kabuk {satir}', oku, lambda cikti: beklenen in cikti and cikti.endswith(b'KABUK_HAZIR\n'),
                 sure=sure, surec=c.p)


def bildirim_goster(c, metin, ornek=None):
    _, yol = uygulama_hucre(c, 1032, 744, metin, arka=r.ALT)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    uygulama_hucre(c, 1032, 744, ' ' * 30, arka=0x103d4f)


def bildirim_kos(w, derleyici, masaustu, ornek, *, gecmis=False):
    from contextlib import ExitStack
    import shutil
    import sys

    from surec_kahin import SurecConsole

    sys.path.insert(0, 'tests/drivers/ag')
    from dalga37_openssh_qemu import indirme_sunuculari
    from dalga39_https_qemu import DUZ

    indir = w / 'indir.elf'
    derle(derleyici, 'test/kullanici/indir.kem', indir)
    with ExitStack() as yigin:
        web, kok, fwd = indirme_sunuculari(w, yigin)
        usb, nvme, sata = imajlar(w, {indir.name: indir.read_bytes()}, guven_pem=kok, masaustu=masaustu)
        ag = ('-netdev', f'user,id=n0,restrict=on{fwd}', '-device', 'e1000,netdev=n0')
        ek = w / 'bildirim-usb.img'
        shutil.copyfile(w / 'surec.fat', ek)
        with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800), ag_aygitlari=ag,
                  seri_baglanti=True, cpu_modeli='max,+rdrand') as (q, p, dosya):
            c = SurecConsole(w, q, p, dosya)
            uygulama_hucre(c, *r.hucre(), '> ')
            if gecmis:
                tus_vur(c, 'f3', 'alt')
                uygulama_hucre(c, 32, 32, 'Bildirim geçmişi', arka=r.PASIF)
                uygulama_hucre(c, 32, 48, 'Henüz bildirim yok', arka=r.PASIF)
                tus_vur(c, 'esc')
                uygulama_hucre(c, *r.hucre(), '> ')
            with socket.socket(socket.AF_UNIX) as seri:
                seri.connect(str(w / 'dalga12-uart.sock'))
                seri_komut(c, seri, 'ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK\n')
                seri_komut(c, seri, 'ag dns tcp 10.0.2.100', b'DNS TCP 10.0.2.100\n')
                c.input('indir http://dalga39.test/duz /ram/yok.txt')
                y, _ = uygulama_hucre(c, *r.hucre(satir=1), 'indir hata ', satirlar=6)
                uygulama_hucre(c, r.hucre()[0], y + 16, '> ', satirlar=2)
                uygulama_hucre(c, 1032, 744, ' ' * 30, arka=0x103d4f)
                c.input('indir https://dalga39.test/duz /ram/indir.txt')
                bildirim_goster(c, 'İndirme tamamlandı', None if gecmis else ornek)
                assert [s[0] for s in web.satirlar] == ['/duz'], web.satirlar
                assert DUZ in seri_komut(c, seri,'cat /ram/indir.txt', DUZ)

                q.call('blockdev-add', {'driver': 'raw', 'node-name': 'd42bild', 'read-only': True,
                                        'file': {'driver': 'file', 'filename': str(ek)}})
                q.call('device_add', {'driver': 'usb-storage', 'id': 'bildirim-usb', 'bus': 'x.0',
                                      'port': '4', 'drive': 'd42bild'})
                bildirim_goster(c, 'USB takıldı')
                q.call('device_del', {'id': 'bildirim-usb'})
                uygulama_hucre(c, 1032, 744, ' ' * 30, arka=0x103d4f)
                if gecmis:
                    tus_vur(c, 'f3', 'alt')
                    uygulama_hucre(c, 32, 48, 'USB takıldı', arka=r.PASIF)
                    _, yol = uygulama_hucre(c, 32, 64, 'İndirme tamamlandı', arka=r.PASIF)
                    uygulama_hucre(c, 32, 80, ' '*40, arka=r.PASIF)
                    if ornek:
                        ornek.write_bytes(yol.read_bytes())
                    tus_vur(c, 'esc')
                    uygulama_hucre(c, 200, 32, ' ', arka=0x101f31)
                seri_komut(c, seri, 'masaustu kapat', b'cikis=0]\n')
            c.expected = c.output()
            c.shutdown()
    print('DALGA43 BİLDİRİM GEÇMİŞİ OK boş liste, gerçek bildirim sırası ve kapatma' if gecmis else
          'DALGA42 BİLDİRİM OK yerel HTTPS, hatalı şema, USB takma, zaman aşımı')


def erisim_kos(c, ornek=None):
    komut = 'baslat masaustu oturum'
    konum = len(c.output())
    c.input(komut)
    tx, ty = r.hucre()
    uygulama_hucre(c, tx, ty, '> ')
    tus_vur(c, 'f1', 'alt')
    for _ in range(4):
        tus_vur(c, 'down')
    tus_vur(c, 'ret')

    def ayar(sira, ad, deger, olcek, **renk):
        uygulama_hucre(c, *r.ayar(2, sira, olcek), ad, olcek=olcek, **renk)
        uygulama_hucre(c, *r.ayar(2, sira, olcek, True), deger, olcek=olcek, **renk)

    secim = dict(on=r.BEYAZ, arka=r.SECIM)
    ayar(0, 'Yazı', '1x  F2', 1, **secim)
    tus_vur(c, 'f2')
    ayar(0, 'Yazı', '2x  F2', 2, **secim)
    tus_vur(c, 'f3')
    ayar(1, 'Tema', 'Karşıt  F3', 2, on=r.BEYAZ, arka=0)
    uygulama_hucre(c, 1000, 500, '        ', arka=0)

    def tikla(x, y):
        git(c, x, y)
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        git(c, 1200, 600)

    tikla(*r.baslik())
    tus_vur(c, 'f3')
    c.input('echo Ok')
    _, yol = uygulama_hucre(c, tx, ty+32, 'Ok', on=r.BEYAZ, arka=0, olcek=2)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    # Ayarlar başlığı artık terminalin altında. İkinci sekmeyi seç.
    tikla(80+176+8, 800-12)
    tus_vur(c, 'f3')
    ayar(1, 'Tema', 'Normal  F3', 2)
    tus_vur(c, 'f2')
    ayar(0, 'Yazı', '1x  F2', 1, **secim)
    uygulama_hucre(c, 1000, 512, '        ', arka=r.duvar_rengi(512))
    uygulamayi_kapat(c, konum, komut)
    print('DALGA42 ERİŞİM OK 1x, 2x, karşıt tema, terminal girdisi ve geri dönüş')


def dose_kos(c, ornek=None):
    komut = 'baslat masaustu terminal 2'
    konum = len(c.output())
    c.input(komut)
    a,b = (1,64,64),(2,192,128)
    ts = {1:['> '],2:['> ']}
    ekran(c,(a,b),2,(0,0),ts,'döşeme öncesi')
    tus_vur(c,'left')
    ekran(c,(a,b),2,(0,0),ts,'Super olmadan pencere yerinde')
    tus_vur(c,'left','meta_l')
    sol=(2,0,0,320,YUK)
    ekran(c,(a,sol),2,(0,0),ts,'sol yarım ekran')
    tus_vur(c,'right','meta_l')
    sag=(2,320,0,320,YUK)
    yol=ekran(c,(a,sag),2,(0,0),ts,'sağ yarım ekran')
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    uygulamayi_kapat(c,konum,komut)
    print('DALGA42 DÖŞEME OK Super ile sol ve sağ yarım ekran')


def takvim_kos(c, ornek=None):
    from calendar import Calendar
    from dalga12_kahin import RTC

    komut = 'baslat masaustu oturum'
    konum = len(c.output())
    c.input(komut)
    ekran(c,(r.pencere(1280, 800),),1,(0,0),{1:['> ']},'takvim öncesi',gen=1280,yuk=776,duvar=True)
    git(c,1220,785)
    dugme_bekle(c,True)
    dugme_bekle(c,False)
    uygulama_hucre(c,1008,620,f'{RTC.year:04}-{RTC.month:02}')
    uygulama_hucre(c,1008,636,' Pzt Sal Çar Per Cum Cmt Paz')
    for row, days in enumerate(Calendar().monthdayscalendar(RTC.year,RTC.month),2):
        yazi = ''.join('    ' if d==0 else f'[{d:02}]' if d==RTC.day else f' {d:02} ' for d in days)
        _, yol = uygulama_hucre(c,1008,620+row*16,yazi)
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    dugme_bekle(c,True)
    dugme_bekle(c,False)
    git(c,1210,580)
    ekran(c,(r.pencere(1280, 800),),1,(1210,580),{1:['> ']},'ikinci tıklama takvimi kapatır',gen=1280,yuk=776,duvar=True)
    uygulamayi_kapat(c,konum,komut)
    print('DALGA42 TAKVİM OK RTC tarihi, hafta sütunları, gün işareti ve kapatma')


def programlar_kos(c, ornek=None):
    satir = 'baslat masaustu oturum'
    bas = len(c.output())
    c.input(satir)
    ekran(c,(r.pencere(1280, 800),),1,(0,0),{1:['> ']},'uygulama menüsü öncesi',gen=1280,yuk=776,duvar=True)

    def menuden(indis):
        tus_vur(c,'f1','alt')
        for _ in range(indis):
            tus_vur(c,'down')
        tus_vur(c,'ret')

    menuden(5)
    hx, hy = r.yalin(2)
    uygulama_hucre(c, hx, hy, '+ - * / ve parantez')
    for tus, mod in (('2',()),('minus',()),('3',()),('4',('shift',)),('4',())):
        tus_vur(c,tus,*mod)
    tus_vur(c,'ret')
    uygulama_hucre(c, hx, hy+16, '> 2*3+4')
    uygulama_hucre(c, hx, hy+32, '= 10')
    tus_vur(c, '7')
    tus_vur(c, '7', 'shift')
    tus_vur(c, '0')
    tus_vur(c, 'ret')
    uygulama_hucre(c, hx, hy+64, 'sifira bolme')

    menuden(1)
    x, y = r.hucre(3)
    toplam, = struct.unpack('<I', c.mem(c.sayi('uefi_surec_ayirici')+24,4))
    bellek = 100*(toplam-c.bos_cerceve())//toplam
    uygulama_hucre(c, x, y+16, f'Bellek {bellek}%')
    uygulama_hucre(c, x, y+32, 'PID   Durum  Dilim Surec', alt_cizgi=True)
    uygulama_hucre(c, x+19*8, y+48, 'masaustu.elf')
    font = font_yukle()
    gen, yuk = 64,16
    cpu = set()
    for deger in range(101):
        buf = [r.IC]*(gen*yuk)
        for i, harf in enumerate(f'CPU {deger}%'):
            glif_ciz(buf,gen,yuk,font,i*8,0,ord(harf),r.ON,r.IC)
        cpu.add(b''.join(b.to_bytes(3,'big') for b in buf))
    yol = c.w/'masa-izleyici.ppm'

    def oku():
        g, _, piksel = screendump(c.q.f,yol,c.q.response)
        return b''.join(piksel[3*(g*j+x):3*(g*j+x+gen)] for j in range(y, y+16))

    bekle('İzleyici CPU yüzdesi',oku,lambda g:g in cpu,sure=15,surec=c.p)
    tus_vur(c,'z')
    _, yol = uygulama_hucre(c, x+19*8, y+48, 'masaustu.elf')
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    uygulamayi_kapat(c,bas,satir)
    print('DALGA42 UYGULAMALAR OK işlem önceliği, sıfıra bölme, CPU, çerçeve belleği ve süreç listesi')


def main():
    from surec_kahin import SurecConsole

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--ornek', type=Path)
    p.add_argument('--kaynak', default='test/kullanici/masaustu.kem')
    p.add_argument('--profil', choices=('acik', 'kapali'))
    senaryolar = {'odak': odak_kos, 'islemler': pencere_islemleri, 'cizim': cizim_kos,
                  'acilis': acilis_kos, 'cubuk': cubuk_kos, 'menu': menu_kos, 'dosyalar': dosyalar_kos, 'belgeler': belgeler_kos}
    senaryolar['pano'] = pano_kos
    senaryolar['surukle'] = surukle_kos
    senaryolar['erisim'] = erisim_kos
    senaryolar['uygulamalar'] = programlar_kos
    senaryolar['takvim'] = takvim_kos
    senaryolar['dose'] = dose_kos
    p.add_argument('--senaryo', choices=(*senaryolar, 'duvar', 'bildirim', 'bildirim-gecmisi'), default='odak')
    a = p.parse_args()
    if a.profil and a.senaryo != 'cizim':
        p.error('Kare profili yalnız cizim senaryosunda okunur')
    w = a.calisma.resolve()
    elf = w / 'masaustu.elf'
    kaynak = a.kaynak
    if a.profil == 'acik':
        from dalga43_profil import olcum_kaynagi
        kaynak = olcum_kaynagi(Path(kaynak), w)
    derle(a.derleyici, kaynak, elf)
    profil = None
    if a.profil:
        from dalga43_profil import kare_profili
        profil = kare_profili(elf, a.profil == 'acik')
    masaustu = elf.read_bytes()
    if a.senaryo in ('bildirim', 'bildirim-gecmisi'):
        bildirim_kos(w, a.derleyici, masaustu, a.ornek, gecmis=a.senaryo == 'bildirim-gecmisi')
        return
    if a.senaryo == 'duvar':
        for bicim, ham, resim in duvar_ornekleri():
            usb, nvme, sata = imajlar(w, {}, masaustu=masaustu, duvar=ham)
            with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
                      ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
                c = SurecConsole(w, q, proc, seri)
                duvar_kos(c, bicim, resim, a.ornek)
                c.shutdown()
        return
    acilis = a.senaryo in ('acilis', 'menu')
    usb, nvme, sata = imajlar(w, {'masaustu.elf': masaustu}, masaustu=masaustu if acilis else None,
                               masa_menu=MENU_DOSYASI if a.senaryo == 'menu' else None,
                               dosyalar=masa_belge_ornekleri() if a.senaryo == 'belgeler' else None)
    coz = (1280, 800) if a.senaryo in ('uygulamalar', 'takvim', 'erisim', 'surukle', 'pano', 'cizim', 'acilis', 'cubuk', 'menu', 'dosyalar', 'belgeler') else None
    ag = ('-nic', 'none')
    if a.senaryo == 'cubuk':
        ag = ('-netdev', 'user,id=d42local,restrict=on', '-device', 'e1000,netdev=d42local,id=d42net')
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=coz, ag_aygitlari=ag,
              seri_baglanti=a.senaryo == 'acilis') as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        if profil is not None:
            cizim_kos(c, a.ornek, profil=profil)
        else:
            senaryolar[a.senaryo](c, a.ornek)
        c.shutdown()


if __name__ == '__main__':
    main()
