"""Pencere çerçevelerini ve fare davranışını bağımsız QMP piksel modeliyle sınar."""

from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
import re
import sys

from bekle import bekle
from dalga12_kahin import boot
from psf_kahin import font_yukle, screendump
from surec_elf import CODEGEN, derle
from surec_imaj import imajlar


GEN, YUK = 640, 360
BASLIK_YUK, DUGME, ARA = 28, 22, 4
import gorunum139 as renkler


def rgb(renk):
    return renk.to_bytes(3, 'big')


ARKA, KENAR, ODAK, BASLIK, IC, KAPAT, CUBUK_ARKA, YAZI_ON = map(rgb, (
    renkler.DUVAR, renkler.KENAR, renkler.PNC_ODAK, renkler.PASIF, renkler.IC,
    renkler.KAPAT, renkler.ALT, renkler.ON))
terminal_font = cache(font_yukle)


def yazi(satir, x, y, metin, son=None, on=YAZI_ON):
    veri, (gen, yuk, boy, bas, _, glifler) = terminal_font()
    for i, harf in enumerate(metin):
        glif = glifler.get(ord(harf), glifler[ord('?')])
        for r in range(yuk):
            if son is not None and x + (i + 1) * gen > son(y + r):
                continue
            bitler = veri[bas + boy * glif + r]
            for s in range(gen):
                if bitler & (128 >> s):
                    satir(x + i * gen + s, y + r, 1, on)


def kare(pencereler, odak, fare, terminaller=None, *, gen=GEN, yuk=YUK, denetimler=False, duvar=False,
         resim=None, basliklar=None, golge=False):
    if resim:
        satirlar = [b''.join(r[len(r) * x // gen] for x in range(gen)) for r in resim]
        alan = bytearray(b''.join(satirlar[len(resim) * y // yuk] for y in range(yuk)))
    elif duvar:
        alan = bytearray(b''.join(bytes((16, 30 + y // 24, 48 + y // 24)) * gen for y in range(yuk)))
    else:
        alan = bytearray(ARKA * (gen * yuk))

    def satir(x, y, adet, renk):
        bas = 3 * (y * gen + x)
        alan[bas:bas + 3 * adet] = renk * adet

    if golge:
        # Birleşen gölgeler zemini bir kez yarı parlaklığa indirir.
        zemin = bytes(alan)
        yari = bytes(n // 2 for n in range(256))
        for _, x, y, *boyut in pencereler:
            en, boy = boyut or (272, 160)
            for r in range(y + 6, min(yuk, y + boy + 6)):
                bas = (r * gen + x + 6) * 3
                son = (r * gen + min(gen, x + en + 6)) * 3
                if bas < son:
                    alan[bas:son] = zemin[bas:son].translate(yari)

    if duvar:
        for y, ad, govde, cizgi in ((24, 'Terminal', IC, ODAK), (96, 'Merhaba', YAZI_ON, bytes.fromhex('69859e'))):
            for i in range(28):
                satir(32, y + i, 28, cizgi)
                if 0 < i < 27:
                    satir(33, y + i, 26, govde)
            yazi(satir, 16, y + 32, ad)
        for x in range(38, 43):
            satir(x, 31 + x - 38, 1, YAZI_ON)
            satir(x, 39 - x + 38, 1, YAZI_ON)
        for y in (104, 108, 112, 116):
            satir(38, y, 16, bytes.fromhex('69859e'))
    for kimlik, x, y, *boyut in pencereler:
        w, h = boyut or (272, 160)
        # Başlığın sağına hizalı kareler. Çarpı ortadaki 10×10 alanın
        # iki köşegeni, küçültme çizgisi aynı alanın son iki satırı.
        ust = (BASLIK_YUK - DUGME) // 2
        kapat = x + w - ARA - DUGME
        kucult = kapat - ARA - DUGME
        for r in range(h):
            satir(x, y + r, w, KENAR)
            if 0 < r < h - 1:
                renk = IC if r >= BASLIK_YUK else ODAK if odak == kimlik else BASLIK
                satir(x + 1, y + r, w - 2, renk)
            dy = r - ust
            if 0 <= dy < DUGME:
                satir(kapat, y + r, DUGME, KAPAT)
                if 6 <= dy < 16:
                    for dx in (dy, DUGME - 1 - dy):
                        satir(kapat + dx, y + r, 1, rgb(renkler.BEYAZ))
                if denetimler:
                    satir(kucult, y + r, DUGME, rgb(renkler.ARAC))
                    if 14 <= dy < 16:
                        satir(kucult + 6, y + r, 10, rgb(renkler.BEYAZ))
        if (x, y, w, h) != (0, 0, gen, yuk) or not denetimler:
            for k in (8, 13):
                for dy in range(2, k - 1):
                    satir(x + w - (k - dy), y + h - dy, 1, KENAR)
        if terminaller is not None:
            baslik = (basliklar or {}).get(kimlik, f'Terminal {kimlik}')
            yazi(satir, x+8, y+4, baslik, lambda _: x + w - (52 if denetimler else 20))
            adet = min(8, (h - 32) // 16)
            satirlar = terminaller[kimlik][-adet:]
            for r, metin in enumerate(satirlar):
                yazi(satir, x+8, y+BASLIK_YUK+16*r, metin,
                     lambda sy: x + w - (12 if sy >= y + h - 12 else 8))
                if r == len(satirlar)-1 and metin.startswith('> '):
                    sy = y+BASLIK_YUK+16*r
                    sutun = (w-16)//8
                    if sutun > len(metin)+18:
                        yazi(satir, x+8+8*(sutun-14), sy, 'Enter: komut', on=rgb(renkler.IPUCU))
                    for j in range(16):
                        if len(metin) < sutun and (len(metin)+1)*8+8 <= w-(12 if sy+j >= y+h-12 else 8):
                            satir(x+8+len(metin)*8, sy+j, 8, YAZI_ON)
                    satir(x+24, sy, w-32, rgb(renkler.CIZGI))
    x, y = fare
    for r in range(max(0, y - 3), min(yuk, y + 4)):
        satir(x, r, 1, b'\xff' * 3)
    sol, sag = max(0, x - 3), min(gen, x + 4)
    satir(sol, y, sag - sol, b'\xff' * 3)
    return bytes(alan)


def ekran(c, pencere, odak, fare, asama, terminaller=None):
    beklenen = kare(pencere, odak, fare, terminaller)

    def olc():
        cikis = re.search(rb'\[masaustu\.elf pid=\d+ (?:SONLANDIRILDI:|cikis=[1-9])[^\n]*', c.output())
        assert not cikis, cikis[0] if cikis else None
        g, y, px = screendump(c.q.f, c.w / 'masaustu.ppm', c.q.response)
        assert g >= GEN and y >= YUK, (g, y)
        for sat in range(YUK):
            bas = sat * g * 3
            b = sat * GEN * 3
            if px[bas:bas + GEN * 3] != beklenen[b:b + GEN * 3]:
                return sat, px[bas:bas + GEN * 3].hex()[:72]
        return 'tamam'

    bekle(f'masaüstü {asama}', olc, lambda x: x == 'tamam', sure=7, surec=c.p)


def fare_olayi(c, tur, **veri):
    c.q.call('input-send-event', {'events': [{'type': tur, 'data': veri}]})


def git(c, x, y, *, izle=None):
    for a, hedef in zip('xy', (x, y)):
        alan = f'ksv_fare_{a}'
        while (mevcut := c.sayi(alan)) != hedef:
            fark = max(-90, min(90, hedef - mevcut))
            fare_olayi(c, 'rel', axis=a, value=fark)
            def oku():
                v = c.sayi(alan)
                if izle and v != mevcut + fark:
                    cikis = re.search(rb'\[masaustu\.elf pid=\d+ [^\n]+', c.output())
                    assert not cikis, (a, mevcut, fark, v, cikis[0])
                return v

            son = bekle(f'Fare {a}: {mevcut + fark}', oku,
                        lambda v: v == mevcut + fark, sure=4, surec=c.p)
            if izle:
                izle(a, mevcut, fark, son)


def dugme(c, bas):
    fare_olayi(c, 'btn', button='left', down=bas)


def cubuk_kare(acik, odak, saat, durum, olcum=None):
    alan = bytearray(KENAR * GEN + CUBUK_ARKA * (GEN * 23))

    def satir(x, y, gen, renk):
        bas = 3 * (y * GEN + x)
        alan[bas:bas + 3 * gen] = renk * gen

    for kimlik in acik:
        x = 8+176*(kimlik-1)
        renk = rgb(renkler.ODAK) if kimlik == odak else BASLIK
        for y in range(4, 24):
            satir(x, y, 168, renk)
        yazi(satir, x, 8, f'Pencere {kimlik}')
    if durum & 1:
        for x, gen, bas, son in ((509, 3, 14, 18), (513, 3, 10, 18), (517, 3, 6, 18)):
            for y in range(bas, son):
                satir(x, y, gen, rgb(renkler.BASARI))
    else:
        for i in range(9):
            satir(511 + i, 8 + i, 1, bytes.fromhex('ed9998'))
            satir(519 - i, 8 + i, 1, bytes.fromhex('ed9998'))
    guc = bytes.fromhex('f2b45d' if durum & 4 else 'e6eef5' if durum & 2 else '8ba1bb')
    for x, gen, bas, son in ((538, 2, 7, 10), (544, 2, 7, 10), (536, 12, 10, 16), (541, 2, 16, 19)):
        for y in range(bas, son):
            satir(x, y, gen, guc)
    # 640 pikselde ikinci sekme ölçümlerin başlangıcını örter.
    # Konuk bu durumda iki yüzdeyi de gizler, düğmenin tamamı görünür.
    if olcum is not None and 8 + 176 * len(acik) <= 272:
        disk, bellek = olcum
        yazi(satir, 272, 8, f'Disk {disk}%', on=rgb(renkler.IPUCU))
        yazi(satir, 368, 8, f'Bellek {bellek}%', on=rgb(renkler.IPUCU))
    yazi(satir, 568, 8, saat)
    return bytes(alan)


def cubuk(c, rtc, acik, odak, eski=None, durum=3, olcum=None, dilim=0):
    def olc():
        g, y, px = screendump(c.q.f, c.w / 'masaustu-cubuk.ppm', c.q.response)
        assert g >= GEN and y >= YUK + 24, (g, y)
        gorunen = b''.join(px[s * g * 3:s * g * 3 + GEN * 3] for s in range(YUK, YUK + 24))
        d = c.q.call('qom-get', {'path': rtc, 'property': 'date'})
        an = datetime(2000, 1, 1, d['tm_hour'], d['tm_min'], d['tm_sec']) + timedelta(minutes=dilim)
        for fark in (0, -1, 1):
            saat = (an + timedelta(seconds=fark)).strftime('%H:%M:%S')
            if saat != eski and gorunen == cubuk_kare(acik, odak, saat, durum, olcum):
                return saat
        return None

    return bekle(f'GOP görev çubuğu ve RTC (durum {durum})', olc, sure=7, surec=c.p)


def acpi_guc_dugmesi(c):
    adres, boy = map(int, re.search(rb'^ACPI_TABLO FACP (\d+) (\d+)$', c.ser.read_bytes(), re.M).groups())
    fadt = c.mem(adres, boy)
    assert fadt[:4] == b'FACP' and sum(fadt) % 256 == 0
    pm1a = int.from_bytes(fadt[56:60], 'little')
    genisletilmis = int.from_bytes(fadt[152:160], 'little')
    if genisletilmis:
        assert fadt[148] == 1
        pm1a = genisletilmis
    assert 0 < pm1a <= 65532 and fadt[88] == 4

    def monitor(komut):
        return c.q.call('human-monitor-command', {'command-line': komut})

    def oku(port):
        return int(monitor(f'i /h {port:#x}').split('=')[1], 16)

    assert oku(pm1a + 2) & 0x100
    assert (oku(pm1a) & 0x100) == 0
    sayac = c.sayi("guc_sci_sayac")
    assert sayac
    once = int.from_bytes(c.mem(sayac, 8), "little")
    olay = len(c.q.olaylar)
    c.q.call("system_powerdown")
    bekle("ACPI SCI sonrası QMP S5", lambda: c.q.call("query-status")["status"],
          lambda s: s == "shutdown", sure=10, surec=c.p)
    assert int.from_bytes(c.mem(sayac, 8), "little") == once + 1
    assert not (oku(pm1a) & 0x100), "SCI işleyicisi PWRBTN_STS bitini temizlemeli"
    assert c.output() == c.expected + "Sistem kapatılıyor.\n".encode()
    guc = [o for o in c.q.olaylar[olay:] if o["event"] == "SHUTDOWN"]
    assert len(guc) == 1 and guc[0]["data"]["guest"]
    c.q.call("quit")
    assert c.p.wait(timeout=5) == 0
    print("ACPI güç düğmesi: FADT, SCI ve temiz S5", flush=True)


def uygulamayi_kapat(c, konum, komut):
    c.vurus('esc')
    c.expected = bekle('Masaüstü çıkışı', c.output, lambda s: re.fullmatch(
        rb'\[masaustu\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', s[konum:]),
        sure=10, surec=c.p)
    c.akis += '> ' + komut + '\n' + c.expected[konum:].decode()


def pencere_kos(c, *, ag_adi=None):
    from program15_kahin import rtc_yolu

    konum = len(c.output())
    c.input('baslat masaustu')
    a, b = (1, 64, 64), (2, 192, 128)
    ekran(c, (a, b), 2, (0, 0), 'ilk')
    dugme(c, False)
    rtc = rtc_yolu(c.q)
    saat = cubuk(c, rtc, (1, 2), 2)
    cubuk(c, rtc, (1, 2), 2, eski=saat)
    if ag_adi is not None:
        c.q.call('set_link', {'name': ag_adi, 'up': False})
        cubuk(c, rtc, (1, 2), 2, durum=2)
        c.q.call('set_link', {'name': ag_adi, 'up': True})
        cubuk(c, rtc, (1, 2), 2)
    git(c, 40, 376)
    dugme(c, True)
    ekran(c, (b, a), 1, (40, 359), 'görev çubuğu odağı')
    cubuk(c, rtc, (1, 2), 1)
    dugme(c, False)
    git(c, 215, 376)
    dugme(c, True)
    ekran(c, (a, b), 2, (215, 359), 'görev çubuğu ikinci pencere')
    dugme(c, False)
    git(c, 80, 76)
    dugme(c, True)
    ekran(c, (b, a), 1, (80, 76), 'odak')
    git(c, 120, 100)
    a = (1, 104, 88)
    ekran(c, (b, a), 1, (120, 100), 'sürükleme')
    dugme(c, False)
    git(c, 458, 282)
    dugme(c, True)
    ekran(c, (a, b), 2, (458, 282), 'boyutlandırırken öne getirme')
    git(c, 639, 359)
    ekran(c, (a, (2, 192, 128, 448, 232)), 2, (639, 359), 'ekran sınırına büyütme')
    git(c, 110, 90)
    ekran(c, (a, (2, 192, 128, 64, 48)), 2, (110, 90), 'asgari boyuta küçültme')
    git(c, 458, 282)
    ekran(c, (a, b), 2, (458, 282), 'başlangıç boyutuna dönüş')
    # Tek HID raporu hem hareketi hem düğmenin bırakılmasını taşıyabilir.
    c.q.call('input-send-event', {'events': [
        {'type': 'rel', 'data': {'axis': 'x', 'value': 20}},
        {'type': 'rel', 'data': {'axis': 'y', 'value': 12}},
        {'type': 'btn', 'data': {'button': 'left', 'down': False}},
    ]})
    ekran(c, (a, (2, 192, 128, 292, 172)), 2, (478, 294), 'bırakma raporunun son boyutu')
    git(c, 487, 301)
    ekran(c, (a, (2, 192, 128, 292, 172)), 2, (487, 301), 'bıraktıktan sonra boyut sabit')
    git(c, 478, 294)
    dugme(c, True)
    git(c, 458, 282)
    ekran(c, (a, b), 2, (458, 282), 'ikinci boyutlandırma')
    dugme(c, False)
    git(c, 112, 119)
    dugme(c, True)
    ekran(c, (b, a), 1, (112, 119), 'içeriğe tıklayarak öne getirme')
    dugme(c, False)
    git(c, 420, 165)
    dugme(c, True)
    ekran(c, (a, b), 2, (420, 165), 'ikinci pencere')
    dugme(c, False)
    git(c, 452, 140)
    dugme(c, True)
    ekran(c, (a,), 1, (452, 140), 'kapatma')
    cubuk(c, rtc, (1,), 1)
    dugme(c, False)
    git(c, 215, 376)
    dugme(c, True)
    ekran(c, (a,), 1, (215, 359), 'kapalı görev düğmesi')
    dugme(c, False)
    git(c, 550, 300)
    dugme(c, True)
    ekran(c, (a,), 1, (550, 300), 'pencere dışı tıklama')
    dugme(c, False)
    git(c, 364, 100)
    dugme(c, True)
    ekran(c, (), -1, (364, 100), 'son pencere')
    dugme(c, False)
    git(c, 365, 100)
    ekran(c, (), -1, (365, 100), 'fare bırakıldı')
    cubuk(c, rtc, (), -1, durum=3)
    uygulamayi_kapat(c, konum, 'baslat masaustu')
    print('MASAUSTU OK ekran, odak, boyut, görev çubuğu, RTC, ağ ve ACPI güç durumu', flush=True)


def terminal_kos(c):
    mevcut = []
    c.run('pwd', lambda s: mevcut.append(s.decode().strip()))
    konum = len(c.output())
    c.input('baslat masaustu terminal')
    a, b = (1, 64, 64), (2, 192, 128)
    ta, tb = ['> '], ['> ']
    ekran(c, (a, b), 2, (0, 0), 'iki ayrı terminal', {1: ta, 2: tb})
    dugme(c, False)
    git(c, 0, 0)
    c.input('cd /diskler')
    c.input('pwd')
    tb = ['> cd /diskler', '> pwd', '/diskler', '> ']
    ekran(c, (a, b), 2, (0, 0), 'ikinci terminalin dizini', {1: ta, 2: tb})
    git(c, 80, 76)
    dugme(c, True)
    ekran(c, (b, a), 1, (80, 76), 'birinci terminal odağı', {1: ta, 2: tb})
    dugme(c, False)
    c.input('pwd')
    c.input('cd /bulunmayan')
    ta = ['> pwd', mevcut[0], '> cd /bulunmayan', 'Dizin acilamadi', '> ']
    ekran(c, (b, a), 1, (80, 76), 'birinci terminal ve dizin hatası', {1: ta, 2: tb})
    c.input('cd /diskler/usb0p2/bin')
    ta[-1:] = ['> cd /diskler/usb0p2/bin', '> ']
    ekran(c, (b, a), 1, (80, 76), 'çalıştırma dizini', {1: ta, 2: tb})
    c.input('calistir echo.elf boru')
    ta = ['> pwd', mevcut[0], '> cd /bulunmayan', 'Dizin acilamadi',
          '> cd /diskler/usb0p2/bin', '> calistir echo.elf boru', 'boru', '> ']
    ekran(c, (b, a), 1, (80, 76), 'çocuk sürecin boru çıktısı', {1: ta, 2: tb})
    git(c, 420, 166)
    dugme(c, True)
    ekran(c, (a, b), 2, (420, 166), 'ikinci terminale dönüş', {1: ta, 2: tb})
    dugme(c, False)
    c.vurus('up')
    tb[-1] = '> pwd'
    ekran(c, (a, b), 2, (420, 166), 'ikinci terminalin geçmişi', {1: ta, 2: tb})
    c.vurus('ret')
    tb.extend(('/diskler', '> '))
    ekran(c, (a, b), 2, (420, 166), 'ikinci terminalin dizini korundu', {1: ta, 2: tb})
    git(c, 458, 282)
    dugme(c, True)
    git(c, 282, 186)
    ekran(c, (a, (2, 192, 128, 96, 64)), 2, (282, 186), 'dar terminalde son satırlar', {1: ta, 2: tb})
    git(c, 458, 282)
    ekran(c, (a, b), 2, (458, 282), 'genişleyen terminalde geçmiş', {1: ta, 2: tb})
    dugme(c, False)
    git(c, 421, 166)
    ekran(c, (a, b), 2, (421, 166), 'terminal fare bırakıldı', {1: ta, 2: tb})
    uygulamayi_kapat(c, konum, 'baslat masaustu terminal')
    print('TERMINAL OK bağımsız dizin ve geçmiş, süreç borusu, geçersiz cd', flush=True)


def kos(w, terminal=False):
    from surec_kahin import SurecConsole

    elf = w / 'masaustu.elf'
    derle(CODEGEN, 'test/kullanici/masaustu.kem', elf)
    programlar = {'masaustu.elf': elf.read_bytes()}
    if terminal:
        echo = w / 'echo.elf'
        derle(CODEGEN, 'test/kullanici/echo.kem', echo)
        programlar['echo.elf'] = echo.read_bytes()
    usb, nvme, sata = imajlar(w, programlar)
    ag = ('-nic', 'none') if terminal else (
        '-netdev', 'user,id=d33local,restrict=on', '-device', 'e1000,netdev=d33local,id=d33net')
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=ag, kapaninca_dur=not terminal) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        if terminal:
            terminal_kos(c)
            c.shutdown()
        else:
            pencere_kos(c, ag_adi='d33net')
            acpi_guc_dugmesi(c)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
