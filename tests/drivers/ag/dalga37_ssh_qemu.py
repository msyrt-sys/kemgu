"""KEMGU SSH'i 127.0.0.1'e bağlı Paramiko kâhiniyle doğrula."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading

import paramiko

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from ag_arac_kahin import komut
from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


class BozukImza(paramiko.Ed25519Key):
    """Yalnız test bağlantısında doğru anahtarın imza baytını değiştir."""

    def sign_ssh_data(self, data, algorithm=None):
        gercek = super().sign_ssh_data(data, algorithm)
        icerik = bytearray(gercek.asbytes())
        icerik[-1] ^= 1
        return paramiko.Message(bytes(icerik))


def sunucu(dinleyici, yol, bozuk):
    baglanti, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with baglanti, paramiko.Transport(baglanti, server_sig_algs=False) as t:
        secenek = t.get_security_options()
        secenek.kex = ('curve25519-sha256@libssh.org',)
        secenek.key_types = ('ssh-ed25519',)
        secenek.ciphers = ('aes128-ctr',)
        secenek.digests = ('hmac-sha2-256',)
        t.add_server_key((BozukImza if bozuk else paramiko.Ed25519Key)(filename=str(yol)))
        hazir = threading.Event()
        t.start_server(event=hazir, server=paramiko.ServerInterface())
        assert hazir.wait(25), 'Paramiko el sıkışması zaman aşımı'
        assert t.initial_kex_done != bozuk, (bozuk, t.initial_kex_done, t.get_exception())
        if not bozuk:
            assert t.session_id and len(t.session_id) == 32
            assert t.local_cipher == t.remote_cipher == 'aes128-ctr'


def kos(w, derleyici):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = w / 'ssh_kex.kem'
    kaynak.write_bytes(Path('examples/drivers/ssh_kex.kem.in').read_bytes())
    elf = w / 'ssh_kex.elf'
    derle(derleyici, kaynak, elf)
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb, nvme, sata = imajlar(w, {'ssh_kex.elf': elf.read_bytes()})
    with TemporaryDirectory(prefix='paramiko-', dir=w) as ozel, ThreadPoolExecutor(max_workers=1) as havuz:
        anahtar = Path(ozel) / 'sunucu'
        subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', anahtar], check=True)
        pin = base64.b64decode(anahtar.with_suffix('.pub').read_text(encoding='ascii').split()[1])[-32:].hex()
        net = ('-netdev', 'user,id=n0', '-device', 'e1000,id=nic0,netdev=n0')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
            for bozuk in (False, True):
                with socket.socket() as s:
                    s.bind(('127.0.0.1', 0))
                    s.listen(1)
                    s.settimeout(30)
                    es = havuz.submit(sunucu, s, anahtar, bozuk)
                    sonuc = komut(c, f'ssh_kex 10.0.2.2 {s.getsockname()[1]} {pin}', sure=40)
                    es.result(timeout=30)
                if bozuk:
                    assert b'SSH degisim imzasi gecersiz' in sonuc, sonuc
                    rc = 1
                else:
                    assert b'SSH curve25519-sha256 ed25519 dogrulandi' in sonuc, sonuc
                    rc = 0
                assert re.search(rb'\[ssh_kex\.elf pid=\d+ cikis=' + str(rc).encode() + rb'\]', sonuc), sonuc
            c.expected = c.output()
            c.shutdown()
    print('SSH QEMU OK Paramiko NEWKEYS, X25519, Ed25519 ve bozuk imza reddi')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici)
