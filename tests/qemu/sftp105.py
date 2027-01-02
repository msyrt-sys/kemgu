"""KEMGU dinleyicisi üzerinden Dalga 37'nin yerel SFTP sunucusuna 20 oturum."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import importlib.util
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

from bekle import bekle
from ag104 import IP, CEKIRDEK, cekirdek_derle
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from dalga35_arm_omur_kahin import canli
from smp_kahin import sayac, semboller
from dalga42_saglam_kahin import semboller as elf_sembolleri
from yigin105 import tek_is, acik_fd, kullanici_canli
from surec_elf import derle
from yuk.kabul_egilim import egilim

VERI = bytes(range(256))*17+b'105'


class SunucuUcu:
    # Dalga 37 sunucusunun accept arayüzünü QEMU'nun ikinci test ucuna uyarla.
    def __init__(self, port):
        self.adres = ('127.0.0.1', port)

    def accept(self):
        return socket.create_connection(self.adres, timeout=20), self.adres


@contextmanager
def istemci(w, d, port, host, yerel):
    import dalga37_sftp_qemu as sftp
    if yerel:
        # Tek konuklu tanı. Aynı dosyayı doğrudan Paramiko istemcisiyle oku.
        def oku(havuz, uc):
            istek = havuz.submit(sftp.sunucu, uc, host, w, False)
            with socket.create_connection(('127.0.0.1', port), timeout=20) as sock:
                with sftp.paramiko.Transport(sock) as t:
                    t.connect(hostkey=host, username=sftp.KULLANICI, password=sftp.PAROLA)
                    with t.open_sftp_client() as s, s.open('al.bin') as f:
                        assert f.read() == VERI
            istek.result(timeout=20)
        yield oku
        return
    elf = w/'ssh.elf'
    derle(d, Path('test/kullanici/ssh.kem'), elf)
    cekirdek_derle(w, d, CEKIRDEK)
    usb, nvme, sata = sftp.imajlar(w, {'ssh.elf': elf.read_bytes()}, dosyalar={'sftp.bin': VERI})
    yon = f'user,id=n0,restrict=on,guestfwd=tcp:{IP}:2200-cmd:nc -N 127.0.0.1 {port}'
    ag = ('-netdev', yon, '-device', 'e1000,id=nic0,netdev=n0')
    with sftp.boot(w, usb[0], nvme, sata, ag_aygitlari=ag, cpu_modeli='max,+rdrand') as (q, p, seri):
        c = sftp.SshConsole(w, q, p, seri)
        sftp.wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
        for k in ('disa HOME=/ram', 'mkdir /ram/.ssh', 'bagla yaz usb0p2',
                  f'yaz /ram/.ssh/known_hosts [{IP}]:2200 ssh-ed25519 {host.get_base64()}'):
            sftp.komut(c, k)
        def gonder(havuz, uc):
            yol = w/'gonder.bin'
            yol.unlink(missing_ok=True)
            cmd = f'ssh kopyala gonder {sftp.KULLANICI}@{IP}:2200 /diskler/usb0p2/veri/sftp.bin gonder.bin'
            sftp.aktar(c, p, havuz, uc, host, w, cmd, f'SFTP aktarılan bayt: {len(VERI)}', parcali=False)
            assert yol.read_bytes() == VERI
        yield gonder


def kos(w, d, yerel=False):
    from dalga37_sftp_qemu import paramiko
    elf = w/'sftp105.elf'
    derle(d, Path('tests/qemu/sftp105.kem'), elf, arm=True)
    uygulama = elf_sembolleri(elf)
    anahtar = w/'host'
    subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', anahtar], check=True)
    host = paramiko.Ed25519Key(filename=str(anahtar))
    img = Path('build/kem_os.img').resolve()
    sim = semboller(img.with_suffix('.elf'))
    yon = 'user,id=n0,restrict=on'+''.join(f',hostfwd=tcp:127.0.0.1:0-:{p}' for p in (2200, 2201))
    ag = ('-netdev', yon, '-device', 'virtio-net-device,netdev=n0')
    with kabuk_ac(w/'arm', img, dosyalar={'bin': {elf.name: elf.read_bytes()}},
                  ag=ag, ek=('-no-reboot',)) as (c, q, _):
        aglar = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = {int(p): int(h) for h, p in re.findall(
            r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+\S+\s+(220[01])', aglar)}
        uc = SunucuUcu(port[2201])
        x = w/'x86'
        x.mkdir()
        with istemci(x, d, port[2200], host, yerel) as aktar, ThreadPoolExecutor(1) as havuz:
            (x/'al.bin').write_bytes(VERI)
            c.yaz(b'baslat sftp105\n')
            olcum = []
            for i in range(21):
                b = c.bekle((b'SFTP105 HAZIR\n', ISTEM), sure=30)
                if b.endswith(ISTEM):
                    raise AssertionError((b, c.komut('sonuc')))
                if i:
                    # Seri yazma ile kabul arasında örnek alınırsa komutun
                    # geçici bölgesi henüz iade edilmemiş olabilir.
                    r = tek_is(q, w, sim)
                    bekle('Sıradaki kabul', lambda: sayac(q, w, r+72),
                          lambda n: n == 77, surec=c.surec)
                    q.call('stop')
                    try:
                        assert acik_fd(q, w, r) == 2
                        alan = sayac(q, w, sim['sk_alan'])
                        assert sum(bool(sayac(q, w, alan+j*1024)) for j in range(32)) == 2
                        olcum.append((canli(q, w, sim), kullanici_canli(q, w, r, uygulama)))
                    finally:
                        q.call('cont')
                aktar(havuz, uc)
                print('SFTP', i or 'ısınma', len(VERI), 'bayt', olcum[-1:], flush=True)
            son = c.bekle(ISTEM)
            assert b'SFTP105 SON\n' in son, son
            c.komut('sonuc', b'0\n')
            assert not any(sayac(q, w, alan+j*1024) for j in range(32))
            assert len(olcum) == 20
            for ad, olculer in zip(('çekirdek', 'taşıma süreci'), zip(*olcum)):
                sonuc = egilim(range(20), olculer)
                print('ARM64', ad, 'bayt/oturum', sonuc, flush=True)
                assert abs(sonuc['egim']) <= sonuc['sinir'], sonuc
            assert len({kullanici for _, kullanici in olcum}) == 1, olcum


if __name__ == '__main__':
    yerel = '--yerel' in sys.argv
    araclar = ['ssh-keygen', 'qemu-system-aarch64']+([] if yerel else ['qemu-system-x86_64', 'nc'])
    if not all(map(shutil.which, araclar)) or not importlib.util.find_spec('paramiko'):
        print('ATLANDI (QEMU, nc, ssh-keygen veya Paramiko yok): sftp105')
    else:
        with TemporaryDirectory(dir='build', prefix='sftp105-') as td:
            kos(Path(td).resolve(), sys.argv[1], yerel)
