#!/usr/bin/env python3
"""UEFI ağ imajlarını yerel TFTP ve HTTP üzerinden salt okunur sun."""

import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Address
from pathlib import Path
import shutil
import socket
from socketserver import BaseRequestHandler, ThreadingUDPServer
import struct
from threading import Event, Thread

DOSYALAR = frozenset(('BOOTX64.EFI', 'CEKIRDEK.ELF'))
TFTP_BLOK = 512


def dosya_yolu(kok, ad):
    if ad not in DOSYALAR:
        return None
    yol = (kok / ad).resolve()
    return yol if yol.parent == kok and yol.is_file() else None


class HttpIstek(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_HEAD(self):
        self.cevap(False)

    def do_GET(self):
        self.cevap(True)

    def cevap(self, govde):
        yol = dosya_yolu(self.server.kok, self.path.removeprefix('/'))
        if yol is None:
            self.send_error(404)
            return
        with yol.open('rb') as akis:
            self.send_response(200)
            self.send_header('Content-Length', str(yol.stat().st_size))
            tur = 'application/efi' if yol.suffix == '.EFI' else 'application/octet-stream'
            self.send_header('Content-Type', tur)
            self.end_headers()
            if govde:
                shutil.copyfileobj(akis, self.wfile)


class TftpIstek(BaseRequestHandler):
    def handle(self):
        istek, bag = self.request
        try:
            if len(istek) > 2048 or not istek.startswith(b'\0\1') or not istek.endswith(b'\0'):
                raise ValueError('geçersiz istek')
            ad, kip, *secenekler = istek[2:-1].split(b'\0')
            if kip.lower() != b'octet' or len(secenekler) % 2:
                raise ValueError('geçersiz kip')
            yol = dosya_yolu(self.server.kok, ad.decode('ascii'))
        except ValueError:
            bag.sendto(b'\0\5\0\4Illegal TFTP operation\0', self.client_address)
            return
        if yol is None:
            bag.sendto(b'\0\5\0\1File not found\0', self.client_address)
            return
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as veri, yol.open('rb') as akis:
            veri.bind((self.server.server_address[0], 0))
            veri.connect(self.client_address)
            veri.settimeout(1)
            sira = 1
            while True:
                parca = akis.read(TFTP_BLOK)
                paket = struct.pack('!HH', 3, sira) + parca
                onay = struct.pack('!HH', 4, sira)
                for _ in range(5):
                    try:
                        veri.send(paket)
                        if veri.recv(5) == onay:
                            break
                    except TimeoutError:
                        continue
                    except ConnectionRefusedError:
                        return
                else:
                    return
                if len(parca) < TFTP_BLOK:
                    return
                sira = (sira + 1) & 65535


@contextmanager
def sun(kok, bagla='127.0.0.1', tftp_port=6969, http_port=8080):
    bagla = IPv4Address(bagla)
    if bagla.is_unspecified or bagla.is_multicast:
        raise ValueError('Tek bir yerel IPv4 arayüz adresi seçilmeli')
    kok = kok.resolve(strict=True)
    with ThreadingUDPServer((str(bagla), tftp_port), TftpIstek) as tftp, \
            ThreadingHTTPServer((str(bagla), http_port), HttpIstek) as http:
        tftp.daemon_threads = True
        isler = []
        try:
            for sunucu in (tftp, http):
                sunucu.kok = kok
                isci = Thread(target=sunucu.serve_forever, daemon=True)
                isci.start()
                isler.append((sunucu, isci))
            yield tftp.server_address, http.server_address
        finally:
            for sunucu, isci in isler:
                sunucu.shutdown()
                isci.join()


def main():
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('imaj', type=Path, help='BOOTX64.EFI ve CEKIRDEK.ELF dizini')
    secenek.add_argument('--bagla', default='127.0.0.1', help='Tek bir yerel IPv4 arayüz adresi')
    secenek.add_argument('--tftp-port', type=int, default=6969)
    secenek.add_argument('--http-port', type=int, default=8080)
    a = secenek.parse_args()
    try:
        with sun(a.imaj, a.bagla, a.tftp_port, a.http_port) as (tftp, http):
            print(f'TFTP {tftp[0]}:{tftp[1]} HTTP {http[0]}:{http[1]}', flush=True)
            Event().wait()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError) as hata:
        secenek.exit(1, f'Ağ açılış sunucusu: {hata}\n')


if __name__ == '__main__':
    main()
