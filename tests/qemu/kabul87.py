"""Dalga 41'in loopback eşlerini ve Dalga 76'nın seri konsolunu aynı konukta çalıştır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path
import socket
import socketserver
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

from dalga41_uzun_qemu import (DNS, IP, PaketSunucu, cekirdek_derle, paramiko,
                               ssh_sunucu, tls_hazirla)
from dalga36_pty_qemu import uefi_komutu
from masa_soket import oturum
from masa_dayanim import Bellek, simgeler
from omur86 import olc
from ovmf_gop_kipi import gop_kipi
from surec_elf import derle
from surec_imaj import usb_hazirla


def derlemeler(w):
    with ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(cekirdek_derle, w, 'build/codegen')]
        for ad in ('ssh', 'indir', 'masaustu'):
            isler.append(havuz.submit(derle, 'build/codegen', Path('test/kullanici', ad+'.kem'), w/(ad+'.elf')))
        for islem in isler:
            islem.result()


@contextmanager
def prova(w):
    tls, kok = tls_hazirla(w)
    for ad in ('host', 'client'):
        subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', w/ad], check=True)
    host = paramiko.Ed25519Key(filename=str(w/'host'))
    acik = (w/'client.pub').read_text(encoding='ascii').split()[1]
    programlar = {a+'.elf': (w/(a+'.elf')).read_bytes() for a in ('ssh', 'indir')}
    usb = usb_hazirla(w, programlar, dosyalar={'client': (w/'client').read_bytes()},
                      guven_pem=kok, masaustu=(w/'masaustu.elf').read_bytes())
    with ExitStack() as yigin:
        web = yigin.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), PaketSunucu))
        web.istekler = []
        web.paketler = {'/olcum': b'KEMGU87 HTTPS OK\n'}
        web.socket = tls.wrap_socket(web.socket, server_side=True)
        dns = yigin.enter_context(socketserver.TCPServer(('127.0.0.1', 0), DNS))
        for sunucu in (web, dns):
            t = Thread(target=sunucu.serve_forever)
            t.start()
            yigin.callback(t.join)
            yigin.callback(sunucu.shutdown)
        ssh = yigin.enter_context(socket.socket())
        ssh.bind(('127.0.0.1', 0))
        ssh.listen()
        ssh.settimeout(30)
        havuz = yigin.enter_context(ThreadPoolExecutor(1))
        fwd = ''.join(f',guestfwd=tcp:{IP}:{port}-cmd:nc -N 127.0.0.1 {yer}'
                      for port, yer in ((443, web.server_port), (53, dns.server_address[1]),
                                        (2222, ssh.getsockname()[1])))
        cmd = uefi_komutu(w, '512M')
        cmd[cmd.index('-vga')+1] = 'std'
        gop_kipi(w/'vars.fd', (1024, 768))
        cmd += ['-no-reboot', '-cpu', 'max,+rdrand', '-netdev', 'user,id=lan,restrict=on'+fwd,
                '-device', 'e1000,netdev=lan', '-device', 'qemu-xhci,id=x',
                '-drive', f'file={usb[0].disk},format=raw,if=none,id=u,snapshot=on',
                '-device', 'usb-storage,bus=x.0,drive=u,bootindex=1']

        @contextmanager
        def dogrula():
            n = len(web.istekler)
            islem = havuz.submit(ssh_sunucu, ssh, host, acik, 1)
            yield
            if islem.result(timeout=30) != 1 or web.istekler[n:] != ['/olcum']:
                raise ValueError('SSH veya HTTPS isteği eksik')

        with oturum(w, cmd, True) as (q, s):
            q.call('cont')
            bas = s.bekle(sure=90)
            if bas.count(b'KEMGU EFI GIRIS') != 1:
                raise ValueError(bas[-300:])
            for komut in ('ag ayarla 10.0.2.15/24 10.0.2.2', 'ag dns tcp '+IP, 'disa HOME=/ram',
                          'mkdir /ram/.ssh', f'yaz /ram/.ssh/known_hosts [{IP}]:2222 ssh-ed25519 {host.get_base64()}'):
                v = s.komut(komut)
                if b'HATA ' in v:
                    raise ValueError(v[-300:])
            bellek = Bellek(w, q)
            elf = simgeler(w/'masaustu.elf')

            def kaynak(satir):
                # DAYANIM sabit adres aralığını verir. Bekleme anında boş blokları düş.
                olc(s, bellek, elf).kaydet(satir)

            yield s, dogrula, kaynak


@contextmanager
def qemu():
    with TemporaryDirectory(dir='build', prefix='kabul87-') as td:
        w = Path(td).resolve()
        derlemeler(w)
        with prova(w) as ortam:
            yield ortam
