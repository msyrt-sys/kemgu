"""Kopma halinde anahtarı tekrar okumadan tek SSH oturumu açıldığını sına."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import socket
import subprocess
from tempfile import TemporaryDirectory
import threading

import paramiko

from dalga37_kanal_qemu import Oturum
from dalga37_kimlik_qemu import KULLANICI, SshConsole
from dalga37_openssh_qemu import uret
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for
from dalga37_tani_qemu import bekle


def sunucu(dinleyici, host, acik, kip):
    baglanti, adres = dinleyici.accept()
    assert adres[0] == '127.0.0.1'
    with baglanti, paramiko.Transport(baglanti, server_sig_algs=False) as t:
        ayar = t.get_security_options()
        ayar.kex = ('curve25519-sha256@libssh.org',)
        ayar.key_types = ('ssh-ed25519',)
        ayar.ciphers = ('aes128-ctr',)
        ayar.digests = ('hmac-sha2-256',)
        t.add_server_key(host)
        oturum = Oturum()
        oturum.acik = acik
        hazir = threading.Event()
        t.start_server(event=hazir, server=oturum)
        assert hazir.wait(20) and t.initial_kex_done, t.get_exception()
        ch = t.accept(timeout=20)
        if kip == 'degisen':
            assert ch is None and not oturum.denemeler
            return
        assert ch is not None and oturum.hazir.wait(20)
        assert ('shell',) in oturum.istek and oturum.denemeler == [('publickey', True)]
        if kip == 'kop':
            baglanti.shutdown(socket.SHUT_RDWR)
            return
        ch.send_exit_status(7)
        ch.shutdown_write()
        ch.close()
        t.join(timeout=10)
        assert not t.is_alive()


def elf_derle(w, derleyici, elf, sabotaj):
    kimlik_yol = w/'kem_ssh_iz_kimlik.kem'
    kimlik = Path('runtime/kullanici/x86_64/kem_ssh_kimlik.kem').read_text(encoding='utf-8')
    once = 'işlev ssh_tohum_oku(yol: metin,p: tam64) -> sonuç<Dizi<sabitsüre<dtam8>>,metin> {'
    assert kimlik.count(once) == 1
    kimlik = kimlik.replace(once, once + '\n    ssh_tani("KÂHİN ANAHTAR OKUNDU"); sis_bayt_yaz(2,10);')
    if sabotaj == 'bellek':
        once = 'eğer dizi_boyut(bellek.tohum)==0 {'
        assert kimlik.count(once) == 1
        kimlik = kimlik.replace(once, 'eğer doğru { ssh_gizli_sifirla(bellek.tohum);')
    kimlik_yol.write_text(kimlik, encoding='utf-8')
    kaynak = Path('test/kullanici/ssh.kem')
    if sabotaj == 'yeniden':
        komut_kodu = kaynak.read_text(encoding='utf-8')
        once = 'eğer ssh_kopma(e) {'
        assert komut_kodu.count(once) == 1
        kaynak = w/'ssh.kem'
        kaynak.write_text(komut_kodu.replace(once, 'eğer yanlış {'), encoding='utf-8')
    derle(derleyici,kaynak,elf,ssh_kimlik=kimlik_yol)


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    elf = w / 'ssh.elf'
    elf_derle(w, derleyici, elf, sabotaj)
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    net = ('-netdev', 'user,id=n0', '-device', 'e1000,id=nic0,netdev=n0')
    with TemporaryDirectory(prefix='yeniden-', dir=w) as gecici, socket.socket() as s, ThreadPoolExecutor(max_workers=1) as havuz:
        dizin = Path(gecici)
        anahtar, farkli, istemci = (dizin / ad for ad in ('host', 'farkli', 'client'))
        uret(anahtar)
        uret(farkli)
        acik = uret(istemci).split()[1]
        host = paramiko.Ed25519Key(filename=str(anahtar))
        degisen = paramiko.Ed25519Key(filename=str(farkli))
        usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()}, dosyalar={'client': istemci.read_bytes()})
        s.bind(('127.0.0.1', 0))
        s.listen(1)
        s.settimeout(12)
        port = s.getsockname()[1]
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, seri):
            c = SshConsole(w, q, p, seri)
            wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
            komut(c, 'disa HOME=/ram')
            komut(c, 'mkdir /ram/.ssh')
            komut(c, f'disa HEDEF={KULLANICI}@10.0.2.2:{port}')
            komut(c, f'yaz /ram/.ssh/known_hosts [10.0.2.2]:{port} ssh-ed25519 {host.get_base64()}')
            bas = c.ser.stat().st_size
            c.input('ssh --yeniden $HEDEF cikti')
            bekle(c, bas, 'etkileşimli SSH oturumu gerektirir', 2)
            for kip, ikinci, kod, tani in (
                ('iyi', host, 7, 'Yeniden bağlanılıyor.'),
                ('degisen', degisen, 3, 'SUNUCU ANAHTARI DEĞİŞTİ'),
            ):
                ilk = havuz.submit(sunucu, s, host, acik, 'kop')
                bas = c.ser.stat().st_size
                c.input('ssh --yeniden -i /diskler/usb0p2/veri/client $HEDEF')
                ilk.result(timeout=25)
                devam = havuz.submit(sunucu, s, ikinci, acik, kip)
                sonuc = bekle(c, bas, tani, kod)
                assert sonuc.count('Yeniden bağlanılıyor.'.encode()) == 1, sonuc
                assert sonuc.count('KÂHİN ANAHTAR OKUNDU'.encode()) == 1, sonuc
                devam.result(timeout=10)
            c.expected = c.output()
            c.shutdown()
    print('SSH QEMU OK tek yeniden bağlantı, bellekten imza, değişen anahtar reddi', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', choices=('bellek', 'yeniden'))
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
