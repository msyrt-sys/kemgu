"""Dalga 43 metin tarayıcısını yerel HTTPS ve PSF kâhiniyle sınar."""

import argparse
from contextlib import ExitStack
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import socketserver
import threading

from dalga12_kahin import boot
from dalga39_https_qemu import DNS, IP
from dalga41_guncel_qemu import tls_hazirla
from dalga42_masaustu_kahin import uygulama_hucre, seri_komut, tus_vur
from dalga43_masaustu import tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


class Sayfalar(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_GET(self):
        self.server.ziyaretler.append(self.path)
        print(f'Yerel HTTPS {self.path}', flush=True)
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


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masaustu, indir = w / 'masaustu.elf', w / 'indir.elf'
    derle(derleyici, kaynak, masaustu)
    derle(derleyici, 'test/kullanici/indir.kem', indir)
    with ExitStack() as yigin:
        tls, kok = tls_hazirla(w)
        web = yigin.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), Sayfalar))
        dns = yigin.enter_context(socketserver.TCPServer(('127.0.0.1', 0), DNS))
        web.ziyaretler = []
        web.socket = tls.wrap_socket(web.socket, server_side=True)
        for sunucu in (web, dns):
            isci = threading.Thread(target=sunucu.serve_forever)
            isci.start()
            yigin.callback(isci.join)
            yigin.callback(sunucu.shutdown)
        fwd = ''.join(f',guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {q}' for p, q in
                      ((443, web.server_port), (53, dns.server_address[1])))
        usb, nvme, sata = imajlar(w, {indir.name: indir.read_bytes()},
                                 guven_pem=kok, masaustu=masaustu.read_bytes(),
                                 masa_menu=b'tarayici\nterminal\nkapat\n')
        ag = ('-netdev', f'user,id=n0,restrict=on{fwd}', '-device', 'e1000,netdev=n0')
        with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
                  ag_aygitlari=ag, seri_baglanti=True, cpu_modeli='max,+rdrand') as (q, p, dosya):
            c = SurecConsole(w, q, p, dosya)
            uygulama_hucre(c, 72, 92, '> ')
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
                satir(2, 'Ctrl+L ile HTTPS adresi girin')
                git('https://dalga39.test/yon')
                satir(1, 'https://dalga39.test/yon')
                _, ekran = satir(3, '> Ikinci belge', on=0x73d6f5)
                satir(4, 'Birinci sayfa')
                ornek.write_bytes(ekran.read_bytes())
                tikla(c, 133, 152)
                satir(1, 'https://dalga39.test/m/ikinci')
                satir(3, 'Ikinci sayfa')
                tikla(c, 100, 106)
                satir(3, '> Ikinci belge', on=0x73d6f5)
                tus_vur(c, 'right', 'alt')
                satir(3, 'Ikinci sayfa')
                git('https://yanlis.test/m/ikinci')
                satir(2, 'Sertifika doğrulanamadı', on=0xf8c673)
                git('http://dalga39.test/m/ilk')
                satir(2, 'Geçerli bir HTTPS adresi girin')
                git('https://dalga39.test/buyuk')
                satir(2, 'Sayfa 64 KiB sınırını aşıyor')
                assert web.ziyaretler == ['/yon', '/m/ilk', '/m/ikinci', '/yon',
                                          '/m/ilk', '/m/ikinci', '/buyuk'], web.ziyaretler
                seri_komut(c, seri, 'masaustu kapat', b'cikis=0]\n')
            c.expected = c.output()
            c.shutdown()
    print('DALGA43 TARAYICI OK yerel TLS, HTML, bağlantı, geçmiş, sertifika ve boyut sınırı')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    a = p.parse_args()
    kos(a.calisma.resolve(), a.derleyici, a.kaynak, a.ornek)
