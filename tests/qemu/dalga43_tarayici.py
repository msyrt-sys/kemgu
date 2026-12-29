"""Dalga 43 metin tarayıcısını yerel HTTPS ve PSF kâhiniyle sınar."""

import gorunum139
import argparse
from contextlib import ExitStack
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import socket
import socketserver
import threading
from time import monotonic

from PIL import Image

from acilis_kaydi import icerik
from dalga12_kahin import boot
from dalga12_fat import Fat
from dalga39_https_qemu import DNS, IP
from dalga41_guncel_qemu import tls_hazirla
from dalga42_masaustu_kahin import uygulama_hucre, seri_komut, tus_vur
from dalga43_masaustu import tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


HTML = (
    '<title>HTML örneği</title><h1>Birinci başlık</h1><h2>İkinci başlık</h2><h3>Üçüncü başlık</h3>'
    '<p>Normal <b>koyu</b> <i>eğik</i><br>Alt satır</p>'
    '<ul><li>İşaret</li></ul><ol><li>Bir</li><li>İki</li></ol>'
    '<pre><code>  örnek\n    satır</code></pre>'
    '<p>' + 'sözcük ' * 15 + 'son</p>' +
    ''.join(f'<p>Satır {n:02}</p>' for n in range(24))
).encode()
BOZUK = '<h1>Bozuk<h2>Yeni<p><script-kutu>Görünür</script-kutu><!--kapanmamis'.encode()


class Sayfalar(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_GET(self):
        self.server.ziyaretler.append(self.path)
        print(f'Yerel HTTP {self.path}', flush=True)
        if adim := re.fullmatch(r'/(bes|dongu)/([0-9])', self.path):
            dizi, sira = adim[1], int(adim[2])
            self.server.yon_portlari.setdefault(dizi, set()).add(self.client_address[1])
            if dizi == 'bes' and sira == 5:
                self.send_response(200)
                veri = b'<p>Bes yonlendirme</p>'
            else:
                self.send_response(301 if sira % 2 == 0 else 302)
                self.send_header('Location', f'/{dizi}/{sira + 1}')
                veri = b''
            self.send_header('Content-Length', str(len(veri)))
            self.end_headers()
            self.wfile.write(veri)
            return
        if self.path == '/parcali':
            veri = gzip.compress(b'<p>Parcali gzip belge</p>', mtime=0)
            self.send_response(200)
            self.send_header('Transfer-Encoding', 'chunked')
            self.send_header('Content-Encoding', 'gzip')
            self.end_headers()
            for parca in (veri[:3], veri[3:15], veri[15:]):
                self.wfile.write(f'{len(parca):x}\r\n'.encode()+parca+b'\r\n')
            self.wfile.write(b'0\r\nX-Son: tamam\r\n\r\n')
            return
        if self.path == '/kesik':
            self.send_response(200)
            self.send_header('Transfer-Encoding', 'chunked')
            self.end_headers()
            self.wfile.write(b'gecersiz\r\n')
            return
        if self.path == '/zaman':
            self.send_response(200)
            self.send_header('Content-Length', '72')
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(b'Tamamlanmamis')
            self.wfile.flush()
            self.server.dur.wait(20)
            self.close_connection = True
            return
        if self.path == '/yok':
            self.send_error(404)
            return
        if self.path == '/yon':
            self.send_response(302)
            self.send_header('Location', '/m/ilk')
            veri = b''
        else:
            self.send_response(200)
            veri = {
                '/m/ilk': (b'<h1>Birinci sayfa</h1><!-- <a href="/yok">Gizli</a> -->'
                           b'<A title="bir > iki" HREF="ikinci"><b>Ikinci belge</b></A>'),
                '/m/ikinci': b'<p>Ikinci sayfa</p>',
                '/buyuk': b'a' * 65537,
                '/html': HTML,
                '/bozuk': BOZUK,
            }[self.path]
            if self.path == '/m/ikinci':
                veri = gzip.compress(veri, mtime=0)
                self.send_header('Content-Encoding', 'gzip')
        self.send_header('Content-Length', str(len(veri)))
        self.end_headers()
        try:
            self.wfile.write(veri)
        except (BrokenPipeError, ConnectionResetError):
            # Boyut sınırını aşan sayfada konuk bağlantıyı erken kapatır.
            if self.path != '/buyuk':
                raise

    def log_message(self, *_):
        pass


def kos(w, derleyici, kaynak, ornek, *, sunucu_sinifi=Sayfalar, sinama=None, menu=b'tarayici',
        ek_dizinler=None, disk_denetle=None, dns_sinifi=DNS):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masaustu, indir = w / 'masaustu.elf', w / 'indir.elf'
    derle(derleyici, kaynak, masaustu)
    istemci = Path('test/kullanici/indir.kem')
    if os.environ.get('DALGA48_YON_MUTASYON') == '1':
        metin = istemci.read_text(encoding='utf-8')
        assert metin.count('iken yon<=YON_SINIR') == metin.count('eğer yon==YON_SINIR') == 1
        istemci = w / 'indir.kem'
        istemci.write_text(metin.replace('iken yon<=YON_SINIR', 'iken yon<=YON_SINIR+1').replace('eğer yon==YON_SINIR', 'eğer yon==YON_SINIR+1'),
                           encoding='utf-8')
    derle(derleyici, istemci, indir)
    with ExitStack() as yigin:
        tls, kok = tls_hazirla(w)
        web = yigin.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), sunucu_sinifi))
        acik_web = yigin.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), sunucu_sinifi))
        dns = yigin.enter_context(socketserver.TCPServer(('127.0.0.1', 0), dns_sinifi))
        web.ziyaretler = []
        acik_web.ziyaretler = []
        acik_web.yon_portlari = {}
        acik_web.dur = threading.Event()
        web.socket = tls.wrap_socket(web.socket, server_side=True)
        sunucular = [web, acik_web, dns]
        if sinama:
            # İkinci zincirin kökü konuğun güven deposunda yok.
            (w/'ikinci').mkdir()
            yabanci_tls, _ = tls_hazirla(w/'ikinci')
            yabanci = yigin.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), sunucu_sinifi))
            yabanci.socket = yabanci_tls.wrap_socket(yabanci.socket, server_side=True)
            yabanci.ziyaretler = []
            sunucular.append(yabanci)
        for sunucu in sunucular:
            isci = threading.Thread(target=sunucu.serve_forever)
            isci.start()
            yigin.callback(isci.join)
            yigin.callback(sunucu.shutdown)
        yigin.callback(acik_web.dur.set)
        fwd = ''.join(f',guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {q}' for p, q in
                      ((443, web.server_port), (80, acik_web.server_port), (53, dns.server_address[1])))
        if sinama:
            fwd += f',guestfwd=tcp:{IP}:444-cmd:nc -N 127.0.0.1 {yabanci.server_port}'
        usb, nvme, sata = imajlar(w, {indir.name: indir.read_bytes()},
                                 guven_pem=kok, masaustu=masaustu.read_bytes(), ek_dizinler=ek_dizinler,
                                 masa_menu=menu+b'\nterminal\nkapat\n')
        if disk_denetle:
            # Konuk kapandıktan sonra imajın iki FAT kopyasını da doğrula.
            yigin.callback(lambda: disk_denetle(Fat(usb[1].read())))
        ag = ('-netdev', f'user,id=n0,restrict=on{fwd}', '-device', 'e1000,netdev=n0')
        with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
                  ag_aygitlari=ag, seri_baglanti=True, cpu_modeli='max,+rdrand') as (q, p, dosya):
            c = SurecConsole(w, q, p, dosya)
            uygulama_hucre(c, *gorunum139.hucre(), '> ')
            with socket.socket(socket.AF_UNIX) as seri:
                seri.connect(str(w / 'dalga12-uart.sock'))
                seri_komut(c, seri, 'ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK\n')
                seri_komut(c, seri, 'ag dns tcp 10.0.2.100', b'DNS TCP 10.0.2.100\n')

                def satir(i, metin, **renk):
                    return uygulama_hucre(c, 88, 100 + i * 16, metin, **renk)

                def git(adres):
                    tus_vur(c, 'l', 'ctrl')
                    satir(1, ' ' * 12, arka=0x285482)
                    c.input(adres)

                tus_vur(c, 'f1', 'alt')
                tus_vur(c, 'ret')
                satir(2, 'Ctrl+L ile HTTP veya HTTPS adresi girin')
                if sinama is not None:
                    return sinama(c, git, satir, acik_web, web, yabanci, ornek)
                tus_vur(c, 'b', 'ctrl')
                satir(2, 'Yer imleri')
                satir(3, 'Henüz kayıt yok')
                tus_vur(c, 'esc')
                satir(2, 'Ctrl+L ile HTTP veya HTTPS adresi girin')
                git('https://dalga39.test/yon')
                satir(1, 'https://dalga39.test/yon')
                satir(3, 'Birinci sayfa', on=0xffffff)
                _, ekran = satir(4, 'Ikinci belge', on=0x73d6f5)
                ornek.write_bytes(ekran.read_bytes())
                tikla(c, 133, 168)
                satir(1, 'https://dalga39.test/m/ikinci')
                satir(3, 'Ikinci sayfa')
                tikla(c, 100, 106)
                satir(4, 'Ikinci belge', on=0x73d6f5)
                tus_vur(c, 'right', 'alt')
                satir(3, 'Ikinci sayfa')
                git('https://yanlis.test/m/ikinci')
                satir(2, 'Sertifika doğrulanamadı', on=0xf8c673)
                git('ftp://dalga39.test/m/ilk')
                satir(2, 'Geçerli bir HTTP(S) adresi girin')
                git('https://dalga39.test/buyuk')
                satir(2, 'Sayfa 64 KiB sınırını aşıyor')
                assert web.ziyaretler == ['/yon', '/m/ilk', '/m/ikinci', '/yon',
                                          '/m/ilk', '/m/ikinci', '/buyuk'], web.ziyaretler
                git(f'http://{IP}/bes/0')
                satir(3, 'Bes yonlendirme')
                git(f'http://{IP}/dongu/0')
                satir(2, 'Yönlendirme sınırı aşıldı')
                assert acik_web.ziyaretler == ([f'/bes/{n}' for n in range(6)]+
                                               [f'/dongu/{n}' for n in range(6)]), acik_web.ziyaretler
                assert {d: len(p) for d, p in acik_web.yon_portlari.items()} == {'bes': 1, 'dongu': 1}
                git(f'http://{IP}/parcali')
                satir(3, 'Parcali gzip belge')
                git(f'http://{IP}/kesik')
                satir(2, 'HTTP yanıtı eksik veya bozuk')
                git(f'http://{IP}/yok')
                satir(2, 'Sunucu sayfayı vermedi')
                git(f'http://{IP}/zaman')
                bas = monotonic()
                _, ppm = uygulama_hucre(c, *gorunum139.yalin(2, satir=2), 'Sunucu yanıtı zaman aşımına uğradı', sure=20)
                with Image.open(ppm) as kare:
                    kare.save(ornek.with_suffix('.zaman.png'))
                assert acik_web.ziyaretler[-4:] == ['/parcali', '/kesik', '/yok', '/zaman']
                assert monotonic()-bas >= 8, 'zaman aşımı yanıt penceresinden önce'
                git(f'http://{IP}/html')
                satir(2, 'HTML örneği')
                satir(3, 'Birinci başlık', on=0xffffff)
                satir(4, 'İkinci başlık', on=0x9dd9ff)
                satir(5, 'Üçüncü başlık', on=0x94dfca)
                satir(6, 'Normal ')
                uygulama_hucre(c, *gorunum139.yalin(2, sutun=7, satir=6), 'koyu', on=0xffffff)
                uygulama_hucre(c, *gorunum139.yalin(2, sutun=12, satir=6), 'eğik', on=0xd4b8ff)
                satir(7, 'Alt satır')
                satir(8, '• İşaret')
                satir(9, '1. Bir')
                satir(10, '2. İki')
                satir(11, '  örnek', on=0xf8c673)
                satir(12, '    satır', on=0xf8c673)
                uygulama_hucre(c, *gorunum139.yalin(2, sutun=67, satir=3), '█', on=0x73d6f5)
                uygulama_hucre(c, *gorunum139.yalin(2, sutun=67, satir=4), '│', on=0x72839a)
                _, ppm = satir(13, ' '.join(['sözcük'] * 9))
                satir(14, ' '.join(['sözcük'] * 6) + ' son')
                with Image.open(ppm) as kare:
                    kare.save(ornek.with_suffix('.html.png'))
                tus_vur(c, 'down')
                satir(3, 'İkinci başlık', on=0x9dd9ff)
                tus_vur(c, 'up')
                tus_vur(c, 'f', 'ctrl')
                satir(2, 'Bulunacak metin')
                c.input('Koyu')
                _, ppm = uygulama_hucre(c, *gorunum139.yalin(2, sutun=7, satir=6), 'koyu', on=0xffffff, arka=0x285482)
                with Image.open(ppm) as kare:
                    kare.save(ornek.with_suffix('.bul.png'))
                tus_vur(c, 'f', 'ctrl')
                c.input('bulunmaz')
                satir(2, 'Eşleşme bulunamadı')
                tus_vur(c, 's', 'ctrl')
                satir(2, 'Dosya adı (/ev)')
                c.input('../bozuk.html')
                satir(2, 'Geçerli bir dosya adı girin')
                tus_vur(c, 's', 'ctrl')
                c.input('sayfa.html')
                satir(2, 'Sayfa /ev altına kaydedildi')
                tus_vur(c, 's', 'ctrl')
                c.input('sayfa.html')
                satir(2, 'Bu adda dosya zaten var')
                git(f'http://{IP}/bozuk')
                satir(5, 'Görünür', on=0x9dd9ff)
                tus_vur(c, 'd', 'ctrl')
                satir(2, 'Yer imi eklendi')
                tus_vur(c, 'd', 'ctrl')
                satir(2, 'Yer imi zaten var')
                tus_vur(c, 'h', 'ctrl')
                satir(2, 'Geçmiş')
                satir(3, f'http://{IP}/bozuk', arka=0x285482)
                tus_vur(c, 'down')
                satir(4, f'http://{IP}/html', arka=0x285482)
                tus_vur(c, 'esc')
                satir(5, 'Görünür', on=0x9dd9ff)
                tus_vur(c, 'f4', 'alt')
                uygulama_hucre(c, *gorunum139.hucre(), '> ')
                tus_vur(c, 'f1', 'alt')
                tus_vur(c, 'ret')
                tus_vur(c, 'b', 'ctrl')
                satir(2, 'Yer imleri')
                _, ppm = satir(3, f'http://{IP}/bozuk', arka=0x285482)
                with Image.open(ppm) as kare:
                    kare.save(ornek.with_suffix('.yerimi.png'))
                tus_vur(c, 'ret')
                satir(5, 'Görünür', on=0x9dd9ff)
                seri_komut(c, seri, 'masaustu kapat', b'cikis=0]\n')
            c.expected = c.output()
            c.shutdown()
        fat = Fat(usb[1].read())
        assert fat.get('/sayfa.html') == HTML
        assert icerik(fat, '.web/yer-imleri.txt') == f'http://{IP}/bozuk\n'.encode()
        gecmis = icerik(fat, '.web/gecmis.txt').splitlines()
        assert gecmis[:2] == [f'http://{IP}/{y}'.encode() for y in ('bozuk', 'html')]
        assert f'http://{IP}/yok'.encode() not in gecmis
        assert len(gecmis) == len(set(gecmis)) <= 16
        print('DALGA48 YER İMİ ve GEÇMİŞ pencere yeniden açıldı, FAT doğrulandı', flush=True)
    print('DALGA48 HTTP OK HTTP/TLS, 301/302 sınırı, uzunluk, parçalı gzip, kesik yanıt ve zaman aşımı')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    a = p.parse_args()
    kos(a.calisma.resolve(), a.derleyici, a.kaynak, a.ornek)
