"""HTTP eşinin üretimden bağımsız istek, yanıt ve dosya beklentileri."""
from contextlib import contextmanager
from gzip import compress
from http import HTTPStatus
from http.client import HTTPConnection
import re

URL = 'http://10.0.2.100'
ON = b'KEMGU'
TAM = ON + ' günlüğü\n'.encode()
VERI = {ad+'.txt': ON for ad in ('bir', 'iki', 'uc', 'dort', 'bes', 'alti')}


def yanit(veri=b'', kod=200, ek='', boy=None):
    n = len(veri) if boy is None else boy
    return (f'HTTP/1.1 {kod} {HTTPStatus(kod).phrase}\r\nConnection: close\r\n'
            f'Content-Length: {n}\r\n{ek}\r\n').encode() + veri


@contextmanager
def istek(es, yol, ofset=0):
    with es.accept()[0] as s, s.makefile('rb') as f:
        s.settimeout(8)
        bas = f'GET {yol} HTTP/1.1\r\nHost: 10.0.2.100\r\nConnection: keep-alive\r\n'
        ek = f'identity\r\nRange: bytes={ofset}-' if ofset else 'gzip'
        hedef = (bas+'Accept-Encoding: '+ek+'\r\n\r\n').encode()
        gelen = f.read(len(hedef))
        assert gelen == hedef, (yol, hedef, gelen)
        yield s


def sonuc(c, arac, b, kod):
    durum = c.komut('echo $?')
    assert durum == f'{kod}\n', (arac, b, durum, kod)
    if c.ad == 'x86_64' and kod != 143:
        # Yalnız kabuğun son satırını, çıkış kodunu ayrıca doğruladıktan sonra ayır.
        b, adet = re.subn(rf'\[{arac}\.elf pid=[1-9][0-9]* cikis={kod}\]\n\Z', '', b)
        assert adet == 1, (arac, b)
    return b


def tamam(veri):
    return f'indir tamam {len(veri)}'


def dene(c, es):
    assert c.komut('cd /ev') == ''
    assert c.komut('ag ayarla 10.0.2.15/24 10.0.2.2') == 'AG AYAR OK\n'
    sunucu(c)
    isler = {}
    dosya = VERI.copy()

    def sinama(ad, komut, hedef, kod=0, akis=()):
        assert ad not in isler
        once = c.say()
        c.basla('baslat '+komut)
        for yol, veri, ofset in akis:
            with istek(es, yol, ofset) as s:
                s.sendall(veri)
        b = c.bitir()
        adet = c.say()-once
        b = sonuc(c, komut.split()[0], b, kod)
        assert not c.olc or adet > 0, (ad, adet)
        print(c.ad, len(isler)+1, ad, adet, repr(b))
        assert b == (hedef+'\n' if hedef else ''), (ad, b, hedef)
        isler[ad] = (b, kod)

    def al(ad, yol, hedef, veri, *, kod=0, sec='', devam='', son=None, zincir=()):
        isim = devam or ad+'.txt'
        ofset = len(VERI[isim]) if devam else 0
        if devam:
            sec = '--devam '
        sinama(ad, f'indir {sec}{URL}{yol} /ev/veri/{isim}', hedef, kod,
               [(yol, veri, ofset), *zincir])
        if son is not None:
            dosya[isim] = son

    port = 'Geçersiz port. http veya 1 ile 65535 arasında bir sayı yazın.'
    erisim = 'indir hata -2\nKaynağa erişilemedi. Adresi ve dosya yolunu denetleyip yeniden deneyin.'
    bozuk = 'indir hata -74\nYanıt doğrulanamadı. Adresi denetleyip yeni bir dosyaya indirin.'
    sinama('adres', 'cozumle 127.0.0.1', '127.0.0.1')
    sinama('dns', 'cozumle bozuk..test', 'HATA DNS -2\nAd çözülemedi. Yazımı ve ag durum ile DNS ayarını denetleyin.', 1)
    sinama('eksik', 'cozumle', 'cozumle <ad>', 2)
    sinama('kullanici', 'ssh sunucu', 'SSH hedefi kullanici@ana_makine biçiminde olmalı', 2)
    sinama('sshport', 'ssh ada@127.0.0.1:65536', 'SSH ana makine adı veya portu geçersiz', 2)
    sinama('port', 'sunucu 0 /ev', port, 2)
    sinama('ust', 'sunucu 65536 /ev', port, 2)
    sinama('secenek', 'sunucu http /ev --betik /ev', 'Geçersiz CGI seçeneği. --cgi <dizin> yazın.', 2)
    sinama('dizin', 'sunucu http /ev/yok', 'sunucu dizin bulunamadi', 1)
    sinama('url', 'indir bozuk veri/x', 'HTTP URL biçimi\nindir hata -22\nAdres geçersiz. http:// veya https:// ile tam adres yazın.', 2)
    sinama('kapali', 'indir http://127.0.0.1:9911/x veri/y',
           'indir hata Bağlantı kurulamadı. Ağı, sunucuyu ve portu denetleyin.', 1)
    al('yok', '/yok', 'HTTP 404\n'+erisim, yanit(kod=404), kod=1)
    al('dolu', '/dolu', 'HTTP 503\n'+erisim, yanit(kod=503), kod=1)
    al('sinir', '/bildirim', 'indir hata -27\nBoyut sınırı aşıldı. Daha küçük bir dosya seçin.', yanit(boy=129), sec='--bildirim ', kod=1)
    al('duz', '/not', tamam(TAM), yanit(TAM), son=TAM)
    al('bos', '/bos', tamam(b''), yanit(), son=b'')
    ham = bytes(range(256))*17
    al('ikili', '/ikili', tamam(ham), yanit(ham), son=ham)
    al('gzip', '/sikisan', tamam(TAM), yanit(compress(TAM, mtime=0), ek='Content-Encoding: gzip\r\n'), son=TAM)
    parca = b'HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n\r\n'
    parca += b''.join(f'{len(k):x}\r\n'.encode()+k+b'\r\n' for k in (ON, TAM[len(ON):]))
    al('parca', '/parca', tamam(TAM), parca+b'0\r\n\r\n', sec='--bildirim ', son=TAM)
    n, m = len(ON), len(TAM)
    aralik = f'Content-Range: bytes {n}-{m-1}/{m}\r\n'
    al('devam', '/kalan', tamam(TAM), yanit(TAM[n:], 206, aralik), devam='bir.txt', son=TAM)
    al('tam', '/bitti', tamam(ON), yanit(b'', 416, f'Content-Range: bytes */{n}\r\n'), devam='iki.txt')
    al('yanlis', '/yanlis', bozuk, yanit(TAM, 206, f'Content-Range: bytes 0-{m-1}/{m}\r\n'),
       devam='uc.txt', kod=1)
    al('yoksay', '/hepsi', bozuk, yanit(TAM), devam='dort.txt', kod=1)
    al('kisa', '/kisa', bozuk, yanit(ON, 206, aralik), devam='bes.txt', kod=1)
    for kod, konum in [(301, '/son'), (302, 'son'), (307, URL+'/son')]:
        al('yon'+str(kod), '/ilk', tamam(TAM), yanit(ON, kod, 'Location: '+konum+'\r\n'),
           zincir=[('/son', yanit(TAM), 0)], son=TAM)
    dongu = yanit(kod=302, ek='Location: /tekrar\r\n')
    al('dongu', '/tekrar', 'indir hata -40\nÇok fazla yönlendirme var. Son adresi doğrudan deneyin.', dongu, kod=1, zincir=[('/tekrar', dongu, 0)]*5)
    al('bozuk', '/bozuk', bozuk, b'HTTP/1.1 200 OK\r\nContent-Length: x\r\n\r\n', kod=1)
    # Konak yükünden bağımsız olarak konuk beklerken on saat kesmesi geçsin.
    once = c.say()
    c.basla(f'baslat indir {URL}/yavas /ev/veri/yavas')
    with istek(es, '/yavas') as s:
        s.sendall(yanit(ON, boy=m))
        c.beklet(10)
        s.sendall(TAM[n:])
        b = sonuc(c, 'indir', c.bitir(), 0)
        assert b == tamam(TAM)+'\n', b
    adet = c.say()-once
    assert not c.olc or adet > 0, ('yavas', adet)
    print(c.ad, 30, 'yavas', adet, repr(b))
    isler['yavas'] = (b, 0)
    dosya['yavas'] = TAM
    assert len(isler) == 30, len(isler)
    # Tarayıcı protokolüne komut satırı ilerlemesi veya tanı karışmamalı.
    c.basla(f'baslat indir --sayfa {URL}/sayfa')
    with istek(es, '/sayfa') as s:
        s.sendall(yanit(TAM, ek='Content-Type: text/html; charset=utf-8\r\n'))
        b = sonuc(c, 'indir', c.bitir(), 0)
        assert b == URL+'/sayfa\n'+TAM.decode(), ('sayfa', b)
    ilerleme(c, es, dosya)
    kablo(c, es, dosya)
    sunucu(c)
    assert c.komut('sync') == ''
    print(c.ad, '30/30')
    return isler, dosya


def ilerleme(c, es, dosya):
    # İlk gövdeyi son baytına dek aşamalı ver. İkinci istek açıkken
    # aktarımın ve ilk dosyanın bitişini ayrı ayrı okuyabilmeliyiz.
    veri = bytes(range(256))*4096
    c.basla(f'baslat indir --ilerleme {URL}/buyuk veri/buyuk {URL}/son veri/son')
    with istek(es, '/buyuk') as s:
        bas = c.seri.bekle(b'\n', 5)
        assert bas == 'indir başlıyor veri/buyuk\n'.encode(), bas
        s.sendall(yanit(veri[:-1], boy=len(veri)))
        c.beklet(10)
        s.sendall(veri[-1:])
    with istek(es, '/son') as s:
        b = c.seri.bekle('indir başlıyor veri/son\n'.encode(), 8)
        hedef = f'indir bayt {len(veri)}\n{tamam(veri)}\nindir başlıyor veri/son\n'
        assert b == hedef.encode(), ('ilerleme', b)
        s.sendall(yanit(TAM))
    assert sonuc(c, 'indir', c.bitir(), 0) == tamam(TAM)+'\n'
    dosya.update(buyuk=veri, son=TAM)

    c.basla(f'baslat indir --ilerleme {URL}/bekle veri/alti.txt')
    with istek(es, '/bekle') as s:
        assert c.seri.bekle(b'\n', 5) == 'indir başlıyor veri/alti.txt\n'.encode()
        s.sendall(yanit(TAM, boy=8192))
        c.beklet(12)
        c.seri.gonder(b'\x03')
        b = sonuc(c, 'indir', c.bitir(), 143)
        assert b == '^C\n', ('kes', b)
    # Henüz komut çalışmadan iptal edilirse kabuk 130 verir.
    c.seri.gonder(b'baslat indir \x03')
    assert c.bitir().endswith('^C\n')
    durum = c.komut('echo $?')
    assert durum == '130\n', ('satır iptali', durum)
    print(c.ad, 'ilerleme ve kesme doğru')


def kablo(c, es, dosya):
    c.basla(f'baslat indir {URL}/kablo veri/kablo')
    with istek(es, '/kablo') as s:
        s.sendall(yanit(ON, boy=len(TAM)))
        c.beklet(5)
        c.q.call('set_link', {'name': 'nic', 'up': False})
        try:
            c.beklet(15)
            s.sendall(TAM[len(ON):])
            c.beklet(20)
            b = c.seri.kalan + c.seri.cikti.read()
            assert not b, ('hat kapalı', b)
        finally:
            c.q.call('set_link', {'name': 'nic', 'up': True})
        b = c.bitir()
        print(c.ad, 'kablo', repr(b))
        assert sonuc(c, 'indir', b, 0) == tamam(TAM)+'\n'
    dosya['kablo'] = TAM
    c.basla(f'baslat indir {URL}/sonra veri/sonra')
    with istek(es, '/sonra') as s:
        s.sendall(yanit(ON))
        assert sonuc(c, 'indir', c.bitir(), 0) == tamam(ON)+'\n'
    dosya['sonra'] = ON


def sunucu(c):
    bilgi = c.q.call('human-monitor-command', {'command-line': 'info usernet'})
    port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080\b', bilgi)[1])
    c.basla('baslat sunucu http /ev/veri')
    ilk = c.seri.bekle(b'\n', 10)
    assert ilk == b'HTTP dinliyor 8080\n', ilk
    h = HTTPConnection('127.0.0.1', port, timeout=6)
    try:
        for yol, kod, beklenen in [('iki.txt', 200, ON), ('yok.txt', 404, b'')]:
            h.request('GET', '/'+yol)
            r = h.getresponse()
            assert r.status == kod and r.getheader('Content-Length') == str(len(beklenen)), (yol, r.status)
            assert r.read() == beklenen, yol
            satir = c.seri.bekle(b'\n', 5)
            assert satir == f'HTTP {kod} {HTTPStatus(kod).phrase} GET /ev/veri/{yol}\n'.encode(), satir
    finally:
        h.close()
    c.seri.gonder(b'\x03')
    assert sonuc(c, 'sunucu', c.bitir(), 143) == '^C\n'
    print(c.ad, 'sunucu 200, 404, Ctrl+C')
