"""TLS ve SSH için geçici ARM64 ve PC imajları, yalnız geri döngü sunucuları."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
import os
from pathlib import Path
import socket
import ssl
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
import paramiko

from dalga39_tls_qemu import sert
from dalga12_kahin import Console, boot
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from surec_imaj import imajlar
from olc205 import D, OKU, CODEGEN, derle, eski, saat, kabuk_ac, olc200

VERI = bytes(range(256))*16


def tls(sock, ctx):
    with ctx.wrap_socket(sock, server_side=True) as c:
        assert c.version() == 'TLSv1.3' and c.recv(1) == bytes([205])
        c.sendall(VERI)


def ssh(sock, key):
    alinan = []

    class Paket(paramiko.Packetizer):
        def read_message(self):
            tur, m = super().read_message()
            if tur == 2:
                alinan.append(m.asbytes())
            return tur, m

    with paramiko.Transport(sock, server_sig_algs=False, packetizer_class=Paket) as t:
        sec = t.get_security_options()
        sec.kex = ('curve25519-sha256@libssh.org',)
        sec.key_types = ('ssh-ed25519',)
        sec.ciphers = ('aes128-ctr',)
        sec.digests = ('hmac-sha2-256',)
        t.add_server_key(key)
        t.start_server(server=paramiko.ServerInterface())
        t.join(25)
        assert t.initial_kex_done and not t.is_alive()
        assert alinan == [len(VERI).to_bytes(4, 'big')+VERI]


def sunucu(s, fn, k):
    c, adr = s.accept()
    with c:
        assert adr[0] == '127.0.0.1'
        c.settimeout(25)
        fn(c, k)


def uret(w, ad, pin, ilk, arm):
    # ARM64 EL0 üretimde entropi isteğini reddeder. Sadece bu kopyada,
    # her bağlantıya yeni girdi sağlayan deney işlevlerini bağla.
    tur = 'tls' if ad == 'tls' else 'ssh_ulasim'
    kaynak = w/('tls_probe.kem' if ad == 'tls' else 'ssh_kex.kem')
    kod = (saat(arm)+OKU(D/'ag.kem.in').replace('@AD@', ad)+
           OKU(D/(ad+'.kem.in')).replace('@PIN@', pin))
    if not arm:
        kod = kod.replace('/veri/', '/diskler/usb0p2/veri/')
    kaynak.write_text(kod, encoding='utf-8', newline='')
    s = OKU(Path('runtime/kullanici/ortak')/('kem_'+tur+'.kem'))
    for isim in ('kaynak', 'tohum'):
        ara = 'kul_rastgele_'+isim+'()'
        assert s.count(ara) == 1
        s = s.replace(ara, 'deney205_'+isim+'()')
    uyum = w/(tur+'.kem')
    uyum.write_text(s, encoding='utf-8', newline='')
    p = w/(ad+'.elf')
    with eski() if ilk else nullcontext():
        derle(CODEGEN, kaynak, p, arm=arm, **{tur: uyum})
    return p.read_bytes()


def tur(w, ad, kip, elf, kok, anahtar):
    w.mkdir()
    tcg = kip != 'kvm'
    ek = olc200.eklenti(w) if tcg else []
    fn, port = (tls, 443) if ad == 'tls' else (ssh, 2222)
    veri = {'bin': {ad+'.elf': elf}, 'veri': {'kok.pem': kok, ad+'.bin': os.urandom(1088)}}
    with socket.socket() as s, ThreadPoolExecutor(1) as havuz:
        s.bind(('127.0.0.1', 0))
        s.listen(1)
        s.settimeout(15)
        yon = f'guestfwd=tcp:10.0.2.100:{port}-cmd:nc -N 127.0.0.1 {s.getsockname()[1]}'
        ag = ('-netdev', 'user,id=n0,restrict=on,'+yon, '-device', 'virtio-net-device,netdev=n0')
        if kip == 'pc':
            for isim in ('k.elf', 'esp'):
                (w/isim).symlink_to(Path('build/onbellek197_pc', isim).resolve())
            usb, nvme, sata = imajlar(w, veri['bin'], dosyalar=veri['veri'])
            with boot(w, usb[0], nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
                      ag_aygitlari=(*ag[:2], '-device', 'e1000,netdev=n0'), qemu_ek=ek) as (q, p, seri), seri.open('rb') as f:
                c = Console(w, q, p, seri)
                assert not q.call('query-kvm')['enabled']
                f.seek(0, 2)
                uart = SeriAkis(p, f)
                assert b'AG AYAR OK' in seri_komut(uart, 'ag ayarla 10.0.2.15/24 10.0.2.2')
                isci = havuz.submit(sunucu, s, fn, anahtar)
                ham = seri_komut(uart, f'calistir /diskler/usb0p2/bin/{ad}.elf')
                print(ad, kip, ham, flush=True)
                assert ham.endswith(b' cikis=0]\nKABUK_HAZIR\n')
                isci.result(timeout=30)
                _, n, a, b, x, y, *_ = olc200.oku_say(w)
                assert n == 4 and 0 < a < b < x < y, (n, a, b, x, y)
                c.expected = c.output()
                c.shutdown()
                return b-a, y-x
        with patch.dict(os.environ, KEMGU_ARM_HIZ=kip), kabuk_ac(w/'q', Path('build/kem_os.img'),
                dosyalar=veri, ag=ag, ek=('-no-reboot', '-rtc', 'base=2026-01-02T03:04:05', *ek)) as (c,q,_):
            cpu, = q.call('query-cpus-fast')
            assert q.call('query-kvm')['enabled'] != tcg
            if not tcg:
                os.sched_setaffinity(cpu['thread-id'], {12})
            isci = havuz.submit(sunucu, s, fn, anahtar)
            ham = c.komut('baslat '+ad, sure=40)
            kod = c.komut('sonuc')
            print(ad, kip, ham, kod, flush=True)
            assert kod == b'0\n', (ad, ham, kod)
            isci.result(timeout=30)
            hz, el, aktar = map(int, ham.splitlines())
            assert min(hz, el, aktar) > 0
            if tcg:
                _, n, a, b, x, y, *_ = olc200.oku_say(w)
                assert n == 4 and 0 < a < b < x < y
                return b-a, y-x
            return round(el*1e9/hz), round(aktar*1e9/hz)


def dene(w, arm):
    ca, site = (ed25519.Ed25519PrivateKey.generate() for _ in range(2))
    kok = sert('kok', 'kok', ca, ca, 1, True)
    pem = w/'site.pem'
    pem.write_bytes(sert('web', 'kok', site, ca, 2, False)+site.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ctx.maximum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(pem)
    ctx.num_tickets = 0
    yol = w/'sunucu'
    subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', yol], check=True)
    key = paramiko.Ed25519Key(filename=str(yol))
    for ad, anahtar in [('tls', ctx), ('ssh', key)]:
        for ilk in (True, False):
            elf = uret(w, ad, key.asbytes()[-32:].hex(), ilk, arm)
            for kip in (('kvm','tcg') if arm else ('pc',)):
                sonuc = [tur(w/f'{ad}{ilk}{kip}{i}', ad, kip, elf, kok, anahtar) for i in range(3)]
                print('AG205', ad, ilk, len(elf), kip, *map(median, zip(*sonuc)), sonuc, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='ag205-') as td:
        dene(Path(td).resolve(), '--pc' not in sys.argv)
