"""SSH komutunda Türkçe bağlantı tanılarını ve çıkış kodlarını doğrula."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import socket
import subprocess
from tempfile import TemporaryDirectory
import threading

import paramiko

from dalga37_kimlik_qemu import KULLANICI, PAROLA, Kimlik, SshConsole, sunucu
from dalga37_openssh_qemu import uret
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for


def eski_surum(dinleyici):
    baglanti, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with baglanti, baglanti.makefile('rb') as veri:
        baglanti.settimeout(15)
        assert veri.readline(255).startswith(b'SSH-2.0-')
        baglanti.sendall(b'SSH-1.5-KEMGU-test\r\n')
        assert veri.read(1) == b''


def uyumsuz(dinleyici, anahtar, sifre):
    baglanti, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with baglanti, paramiko.Transport(baglanti, server_sig_algs=False) as t:
        ayar = t.get_security_options()
        ayar.kex = ('curve25519-sha256@libssh.org',) if sifre else ('diffie-hellman-group14-sha256',)
        ayar.key_types = ('ssh-ed25519',)
        ayar.ciphers = ('aes256-ctr',) if sifre else ('aes128-ctr',)
        ayar.digests = ('hmac-sha2-256',)
        t.add_server_key(anahtar)
        bitti = threading.Event()
        t.start_server(event=bitti, server=Kimlik(''))
        assert bitti.wait(15) and not t.initial_kex_done


def bekle(c, bas, tani, kod):
    sonuc = wait_for(c.p, lambda: (b if (b := c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),
                     seconds=35)
    assert tani.encode() in sonuc, sonuc
    assert re.search(rb'\[ssh\.elf pid=\d+ cikis=' + str(kod).encode() + rb'\]', sonuc), sonuc
    return sonuc


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = Path('test/kullanici/ssh.kem')
    if sabotaj:
        kod = kaynak.read_text(encoding='utf-8')
        once = 'eğer kag_esit(e,SSH_HATA_SURUM) { ver 5; }'
        assert kod.count(once) == 1
        kaynak = w / kaynak.name
        kaynak.write_text(kod.replace(once, once.replace('ver 5', 'ver 1')), encoding='utf-8')
    elf = w / 'ssh.elf'
    derle(derleyici, kaynak, elf)
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()})
    net = ('-netdev', 'user,id=n0', '-device', 'e1000,id=nic0,netdev=n0')
    with TemporaryDirectory(prefix='tani-', dir=w) as gecici, ThreadPoolExecutor(max_workers=1) as havuz, socket.socket() as s:
        anahtarlar = [Path(gecici) / ad for ad in ('ilk', 'ikinci')]
        for yol in anahtarlar:
            uret(yol)
        ilk, ikinci = [paramiko.Ed25519Key(filename=str(yol)) for yol in anahtarlar]
        s.bind(('127.0.0.1', 0))
        s.listen(1)
        s.settimeout(35)
        port = s.getsockname()[1]
        hedef = f'{KULLANICI}@10.0.2.2:{port}'
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, seri):
            c = SshConsole(w, q, p, seri)
            wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
            komut(c, 'disa HOME=/ram')
            komut(c, 'mkdir /ram/.ssh')
            komut(c, f'yaz /ram/.ssh/known_hosts [10.0.2.2]:{port} ssh-ed25519 {ilk.get_base64()}')
            es = havuz.submit(sunucu, s, ilk, Kimlik(''))
            bas = c.ser.stat().st_size
            c.input(f'ssh --dogrula {hedef}')
            istem = 'SSH parolası: '.encode()
            wait_for(p, lambda: istem in c.ser.read_bytes()[bas:], seconds=25)
            c.input(PAROLA)
            bekle(c, bas, 'SSH kimlik doğrulaması tamamlandı.', 0)
            es.result(timeout=5)

            degisen = Kimlik('')
            for giris, sun, args, tani, kod in (
                (f'ssh {hedef}', sunucu, (ikinci, degisen), 'SUNUCU ANAHTARI DEĞİŞTİ', 3),
                (f'ssh {hedef}', uyumsuz, (ilk, False), 'SSH algoritmaları uyuşmuyor', 4),
                (f'ssh {hedef}', uyumsuz, (ilk, True), 'SSH şifreleme algoritmaları uyuşmuyor', 4),
                (f'ssh kopyala al {hedef} dosya /ram/dosya', eski_surum, (), 'Sunucu SSH-2 desteklemeli.', 5),
            ):
                es = havuz.submit(sun, s, *args)
                bas = c.ser.stat().st_size
                c.input(giris)
                sonuc = bekle(c, bas, tani, kod)
                assert istem not in sonuc, sonuc
                es.result(timeout=5)
            assert not degisen.denemeler, degisen.denemeler
            c.expected = c.output()
            c.shutdown()
    print('SSH QEMU OK tanılar ve çıkış kodları 0, 3, 4, 5', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
