"""Yalnız yerel TCP soketleriyle SSH direct-tcpip gidiş dönüşü."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import socket
import subprocess
from tempfile import TemporaryDirectory
import threading
import time

import paramiko

from dalga37_kimlik_qemu import KULLANICI, Kimlik, SshConsole
from dalga37_openssh_qemu import uret
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for

VERI = bytes(range(256)) * 192

class Oturum(Kimlik):
    def __init__(self, anahtar, hedef):
        super().__init__(anahtar)
        self.hedef = hedef
        self.istekler = []

    def check_channel_direct_tcpip_request(self, chanid, origin, destination):
        self.istekler.append((origin, destination))
        if origin[0] == '127.0.0.1' and 0 < origin[1] <= 65535 and destination == self.hedef:
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED


def yankici(dinleyici):
    y, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with y:
        y.settimeout(20)
        with y.makefile('rb') as f:
            veri = f.read()
        assert veri == VERI, len(veri)
        y.sendall(veri[::-1])
        y.shutdown(socket.SHUT_WR)


def sunucu(dinleyici, host, durum, kabul):
    baglanti, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with baglanti, paramiko.Transport(baglanti, server_sig_algs=False) as t:
        ayar = t.get_security_options()
        ayar.kex = ('curve25519-sha256@libssh.org',)
        ayar.key_types = ('ssh-ed25519',)
        ayar.ciphers = ('aes128-ctr',)
        ayar.digests = ('hmac-sha2-256',)
        t.add_server_key(host)
        hazir = threading.Event()
        t.start_server(event=hazir, server=durum)
        assert hazir.wait(20) and t.initial_kex_done, t.get_exception()
        # OpenSSH gibi doğrulamadan sonra anahtar bildirimi. İstemci yanıtlamaz, -L bekleyişi sürer.
        t.global_request('hostkeys-00@openssh.com', (b'x',), wait=False)
        ch = t.accept(timeout=45)
        assert bool(ch) == kabul, durum.istekler
        if not kabul:
            return
        with ch, socket.create_connection(durum.hedef, timeout=15) as uzak:
            ch.settimeout(20)
            while veri := ch.recv(4096):
                uzak.sendall(veri)
            uzak.shutdown(socket.SHUT_WR)
            while veri := uzak.recv(4096):
                ch.sendall(veri)
            ch.shutdown_write()
            ch.close()
        t.join(timeout=10)
        assert not t.is_alive()


def uret_elfler(w, derleyici, sabotaj):
    yon = None
    if sabotaj:
        yon = w/'kem_ssh_yon_sabotaj.kem'
        kod = Path('runtime/kullanici/x86_64/kem_ssh_yon.kem').read_text(encoding='utf-8')
        once = 'ssh_kanal_dogrudan(y.ad,y.port olarak tam32,kaynak olarak tam32)'
        assert kod.count(once) == 1
        yon.write_text(kod.replace(once, 'ssh_kanal_dogrudan(y.ad,(y.port+1) olarak tam32,kaynak olarak tam32)'),encoding='utf-8')
    ssh = w/'ssh.elf'
    nc = w/'nc.elf'
    derle(derleyici,Path('test/kullanici/ssh.kem'),ssh,ssh_yon=yon)
    derle(derleyici,Path('test/kullanici/nc.kem'),nc)
    return {a.name: a.read_bytes() for a in (ssh, nc)}


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    program = uret_elfler(w, derleyici, sabotaj)
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w), 'KEMGU_TAHLIYE': '1',
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    with TemporaryDirectory(prefix='yon-', dir=w) as gecici, socket.socket() as s, socket.socket() as y, ThreadPoolExecutor(max_workers=2) as havuz:
        dizin = Path(gecici)
        host_yol, client = dizin/'host', dizin/'client'
        h = uret(host_yol).split()[1]
        acik = uret(client).split()[1]
        host = paramiko.Ed25519Key(filename=str(host_yol))
        for sun in (s, y):
            sun.bind(('127.0.0.1', 0))
            sun.listen(1)
            sun.settimeout(25)
        ssh_port = s.getsockname()[1]
        hedef = y.getsockname()
        usb, nvme, sata = imajlar(w, program, dosyalar={'client': client.read_bytes(), 'girdi.bin': VERI})
        with socket.socket() as fd:
            fd.bind(('127.0.0.1', 0))
            dis_port = fd.getsockname()[1]
        yerel = 27931
        net = ('-netdev', f'user,id=n0,hostfwd=tcp:127.0.0.1:{dis_port}-:{yerel}', '-device', 'e1000,id=nic0,netdev=n0')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, seri):
            c = SshConsole(w, q, p, seri)
            wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
            komut(c, 'disa HOME=/ram')
            komut(c, 'mkdir /ram/.ssh')
            komut(c, 'bagla yaz usb0p2')
            komut(c, f'yaz /ram/.ssh/known_hosts [10.0.2.2]:{ssh_port} ssh-ed25519 {h}')
            komut(c, f'disa HEDEF={KULLANICI}@10.0.2.2:{ssh_port}')
            red = komut(c, 'ssh -L 0:127.0.0.1:1 $HEDEF')
            assert 'portu geçersiz'.encode() in red and b'cikis=2' in red, red
            for kabul in (True, False):
                durum = Oturum(acik, hedef)
                servis = havuz.submit(sunucu, s, host, durum, kabul and not sabotaj)
                port = hedef[1] if kabul else hedef[1]+1
                komut(c, f'disa YON={yerel}:127.0.0.1:{port}')
                bas = c.ser.stat().st_size
                c.input('ssh -L $YON -i /diskler/usb0p2/veri/client $HEDEF &')
                wait_for(p, lambda: 'yönlendirme portu hazır'.encode() in c.ser.read_bytes()[bas:], seconds=25)
                if kabul and not sabotaj:
                    # QEMU NIC üzerinden gelen yerel konak bağlantısı konuk döngü soketine ulaşmamalı.
                    with socket.create_connection(('127.0.0.1', dis_port), timeout=2) as dis:
                        dis.settimeout(2)
                        assert dis.recv(1) == b''
                    yank = havuz.submit(yankici, y)
                    time.sleep(13)  # Bildirimden sonra 12 sn'lik okuma süresi dolsun.
                dosya = '/diskler/usb0p2/yon.bin' if kabul else '/diskler/usb0p2/red.bin'
                nc_bas = c.ser.stat().st_size
                c.input(f'nc -z 8000 127.0.0.1 {yerel} < /diskler/usb0p2/veri/girdi.bin > {dosya}')
                sonuc = wait_for(p, lambda: (b if (b := c.ser.read_bytes()[nc_bas:]).endswith(b'KABUK_HAZIR\n') else None),
                                 seconds=20)
                servis.result(timeout=8)
                assert len(durum.istekler) == 1, durum.istekler
                _, gercek = durum.istekler[0]
                if kabul:
                    assert gercek == hedef, (gercek, hedef)
                    yank.result(timeout=10)
                    beklenen = sha256(VERI[::-1]).hexdigest().encode()
                    assert beklenen in komut(c, f'ozet sha256 {dosya}')
                else:
                    assert 'SSH yönlendirme kanalı reddedildi'.encode() in c.ser.read_bytes()[bas:], sonuc
            c.expected = c.output()
            c.shutdown()
    print('SSH -L QEMU OK yerel döngü, iki yön, EOF ve uzak port reddi', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
