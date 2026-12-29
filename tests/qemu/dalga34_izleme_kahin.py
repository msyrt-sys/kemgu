"""QEMU ekranındaki üç grafiği boşta ve gerçek konuk yükü altında ölç."""
from contextlib import closing
from pathlib import Path
import http.client
import re
import sys

from dalga12_kahin import boot, wait_for
from psf_kahin import screendump
from surec_imaj import imajlar
from yuk170 import olcum_elfi
from surec_kahin import SurecConsole

CPU, BELLEK, AG = bytes.fromhex('62d3f2'), bytes.fromhex('79db99'), bytes.fromhex('f8c673')
GRAFIK, IZGARA = bytes.fromhex('101d2d'), bytes.fromhex('31475c')
YUK = bytes(range(256)) * 800


def say(w, q):
    gen, yuk, p = screendump(q.f, w/'izleyici.ppm', q.response)
    assert gen >= 640 and yuk >= 360, (gen, yuk)
    renkler = []
    for i, renk in enumerate((CPU, BELLEK, AG)):
        y = 48 + 26 + 77*i
        # Çerçeve ve grafiği gösterecek renkler birbirinden ayrıdır.
        sol = y * gen * 3 + 64 * 3
        if p[sol:sol+3] != bytes.fromhex('72839a'):
            return None
        alan = b''.join(
            p[(j*gen+72)*3:(j*gen+504)*3] for j in range(y+16, y+73))
        if not all(alan[x:x+3] in (GRAFIK, IZGARA, renk) for x in range(0,len(alan),3)):
            return None
        renkler.append(alan.count(renk))
    return tuple(renkler)


def bekle_uygulama(c, komut):
    ilk = len(c.output())
    c.input(komut)
    return ilk


def kos(w):
    program = {f'{ad}.elf': (w/f'{ad}.elf').read_bytes() for ad in ('masaustu', 'sunucu')}
    # Grafik örneği onaylanana kadar CPU yükü sürsün. Aynı normal çıkış
    # bildirimini korumak için kâhin RAM diskinde bitiş işareti bırakır.
    program['izlemeyuk.elf'] = olcum_elfi(w, 'izlemeyuk', [
        ('değişken son: tam64=sis_tik()+400;', 'değişken p: tam64=kag_ayir(64); eğer p==0 { ver 1; }'),
        ('iken sis_tik()<son { }', '''iken sis_bilgi("/ram/olculdu",p)== -2 {
        değişken tik: tam64=sis_tik();
        iken sis_tik()==tik { }
    }
    eğer sis_bilgi("/ram/olculdu",p)!=0 { ver 2; }'''),
    ])
    u, n, s = imajlar(w, program,
                     dosyalar={'yuk.bin': YUK})
    net = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
           '-device', 'e1000,netdev=n0')
    with boot(w, u[0], n, s, ag_aygitlari=net) as (q,p,seri):
        c = SurecConsole(w,q,p,seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little') == 3, seconds=18)
        sonuc = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080', sonuc)[1])
        c.run('baslat masaustu bilinmeyen', gecersiz)
        bas = bekle_uygulama(c, 'sunucu http /diskler/usb0p2/veri &')
        wait_for(p, lambda: b'HTTP dinliyor 8080\n' in c.output()[bas:], seconds=15)
        c.expected = c.output()
        bas = bekle_uygulama(c, 'baslat masaustu izleyici')

        def bos():
            x = say(w,q)
            return x if x and x[1] > 10 else None

        ilk = wait_for(p,bos,seconds=14)
        assert ilk[2] == 0, ilk
        kapat(c,bas)
        c.expected = c.output()
        bas = bekle_uygulama(c,'baslat izlemeyuk &')
        wait_for(p, lambda: c.output()[bas:].endswith(b'KABUK_HAZIR\n'), seconds=10)
        c.expected = c.output()
        bas = bekle_uygulama(c,'baslat masaustu izleyici')
        wait_for(p, lambda: say(w,q), seconds=10)
        with closing(http.client.HTTPConnection('127.0.0.1',port,timeout=10)) as h:
            for _ in range(2):
                h.request('GET','/yuk.bin')
                r = h.getresponse()
                assert r.status == 200 and r.read() == YUK

        def yuk():
            x = say(w,q)
            return x if x and x[0]>ilk[0]+25 and x[1]>10 and x[2]>5 else None

        olcum = wait_for(p,yuk,seconds=12)
        print(f'İzleyici grafikleri boşta={ilk} yükte={olcum}', flush=True)
        kapat(c,bas)
        c.input('yaz /ram/olculdu tamam')
        # Kapanıştan önce arka plandaki yükün çıkış bildirimini al.
        yuk_cikisi = rb'(?m)^\[\d+\] izlemeyuk\.elf bitti cikis=0\n'
        wait_for(p, lambda: re.search(yuk_cikisi, c.output()[bas:]) and
                 c.output()[bas:].count(b'KABUK_HAZIR\n') == 2, seconds=12)
        c.expected = c.output()
        c.shutdown()


def gecersiz(ham):
    assert re.search(rb'\[masaustu\.elf pid=\d+ cikis=2\]',ham), ham


def kapat(c,bas):
    c.vurus('esc')
    wait_for(c.p, lambda: re.search(rb'\[masaustu\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n',
                                     c.output()[bas:]),seconds=12)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
