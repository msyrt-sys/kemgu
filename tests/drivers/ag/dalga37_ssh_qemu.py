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


class SayimliAktarim(paramiko.Transport):
    yeni_anahtarlar = 0
    araya = None  # Terrapin: 'once' KEXINIT'ten önce, 'sonra' ondan sonra IGNORE sokar.

    def _parse_newkeys(self, mesaj):
        super()._parse_newkeys(mesaj)
        self.yeni_anahtarlar += 1


    def _send_kex_init(self):
        def sok():
            m = paramiko.Message()
            m.add_byte(b'\x02')
            m.add_string(b'x')
            self._send_message(m)
        ilk = not self.initial_kex_done
        if ilk and self.araya == 'once':
            sok()
        super()._send_kex_init()
        if ilk and self.araya == 'sonra':
            sok()


def sunucu(dinleyici, yol, bozuk, yenile, araya=None):
    baglanti, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with baglanti, SayimliAktarim(baglanti, server_sig_algs=False) as t:
        secenek = t.get_security_options()
        secenek.kex = ('curve25519-sha256@libssh.org',)
        secenek.key_types = ('ssh-ed25519',)
        secenek.ciphers = ('aes128-ctr',)
        secenek.digests = ('hmac-sha2-256',)
        t.add_server_key((BozukImza if bozuk else paramiko.Ed25519Key)(filename=str(yol)))
        hazir = threading.Event()
        t.araya = araya
        t.start_server(event=hazir, server=paramiko.ServerInterface())
        assert hazir.wait(25), 'Paramiko el sıkışması zaman aşımı'
        assert t.agreed_on_strict_kex, 'konuk sıkı değişimi duyurmadı'
        if araya:
            assert not t.initial_kex_done, araya
            return
        assert t.initial_kex_done != bozuk, (bozuk, t.initial_kex_done, t.get_exception())
        if not bozuk:
            assert t.session_id and len(t.session_id) == 32
            assert t.local_cipher == t.remote_cipher == 'aes128-ctr'
            # Konuk şifreli SERVICE_REQUEST/SERVICE_ACCEPT alışverişinden sonra kapatır.
            t.join(timeout=20)
            assert not t.is_alive()
            assert t.yeni_anahtarlar == (2 if yenile else 1), t.yeni_anahtarlar


def kos(w, derleyici, yenile=False):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = w / 'ssh_kex.kem'
    kaynak.write_bytes(Path('examples/drivers/ssh_kex.kem.in').read_bytes())
    elf = w / 'ssh_kex.elf'
    ulasim = None
    if yenile:
        ulasim = w/'kem_ssh_rekey.kem'
        metin = Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
        once = 'SSH_YENILE_PAKET: tam64=1048576;'
        assert metin.count(once)==1
        ulasim.write_text(metin.replace(once,'SSH_YENILE_PAKET: tam64=0;'),encoding='utf-8')
    derle(derleyici, kaynak, elf, ssh_ulasim=ulasim)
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
            for bozuk, araya in ((False, None), (True, None), (False, 'once'), (False, 'sonra')):
                with socket.socket() as s:
                    s.bind(('127.0.0.1', 0))
                    s.listen(1)
                    s.settimeout(30)
                    es = havuz.submit(sunucu, s, anahtar, bozuk, yenile, araya)
                    sonuc = komut(c, f'ssh_kex 10.0.2.2 {s.getsockname()[1]} {pin}', sure=40)
                    es.result(timeout=30)
                if araya:
                    assert b'SSH beklenmeyen ileti' in sonuc, (araya, sonuc)
                    rc = 1
                elif bozuk:
                    assert b'SSH degisim imzasi gecersiz' in sonuc, sonuc
                    rc = 1
                else:
                    assert b'SSH curve25519-sha256 ed25519 dogrulandi' in sonuc, sonuc
                    rc = 0
                assert re.search(rb'\[ssh_kex\.elf pid=\d+ cikis=' + str(rc).encode() + rb'\]', sonuc), sonuc
            c.expected = c.output()
            c.shutdown()
    print('SSH QEMU OK Paramiko NEWKEYS, X25519, Ed25519, sıkı değişim, araya sokulan paket ve bozuk imza reddi')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--yenile', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.yenile)
