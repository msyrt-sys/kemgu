"""Günlük ağ araçlarını aynı komutlarla iki gerçek seri kabukta çalıştır."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path[:0] = ['tests/kabuk259']
from gunluk import (Console, HAZIR, ISTEM, SeriAkis, boot, derle, imajlar,
                    kabuk_ac, sayac, veri_fat, cekirdek_derle, CEKIRDEK)

from senaryo import VERI, dene
from smp_kahin import sayac as bellek_oku, semboller
from bekle import tik_bekle


class Kabuk:
    def __init__(self, arm, q, seri, say, w, olc):
        self.ad = 'arm64' if arm else 'x86_64'
        self.q = q
        self.w = w
        self.sim = semboller(Path('build/kem_os.elf') if arm else w/'k.elf')
        self.tik = self.sim['kem_tik' if arm else 'kap_lapic_tik']
        self.olc = olc
        self.say = say
        self.istem = ISTEM if arm else HAZIR
        self.son = b'\n' if arm else b'\r'
        self.seri = seri
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']

    def beklet(self, adet):
        tik_bekle(lambda: bellek_oku(self.q, self.w, self.tik), adet, surec=self.seri.surec)

    def basla(self, satir):
        self.seri.gonder(satir.encode()+self.son)
        b = self.seri.bekle(b'\n', 8)
        assert b.rstrip(b'\r\n').endswith(satir.encode()), (satir, b)

    def bitir(self, sure=15):
        b = self.seri.bekle(self.istem, sure)
        return b[:-len(self.istem)].replace(b'\r\n', b'\n').decode()

    def komut(self, satir):
        self.basla(satir)
        return self.bitir()


@contextmanager
def konuk(w, arm, pc, port, olc):
    ek, say = sayac(w) if olc else ([], lambda: 0)
    def hazirla(ad):
        yol = w/(ad+'.elf')
        derle('build/codegen', Path('test/kullanici')/(ad+'.kem'), yol, arm=arm)
        return yol.name, yol.read_bytes()

    # Derleyiciler ayrı geçici dizinler kullanır. Konuklar sırayla açılır.
    with ThreadPoolExecutor(max_workers=2) as havuz:
        elf = dict(havuz.map(hazirla, ('indir', 'ssh', 'sunucu', 'cozumle')))
    kart = 'virtio-net-device' if arm else 'e1000'
    ag = ('-netdev', 'user,id=n0,restrict=on,ipv6=off,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080,'
          f'guestfwd=tcp:10.0.2.100:80-cmd:nc -N 127.0.0.1 {port}',
          '-device', kart+',netdev=n0,id=nic')
    if arm:
        with kabuk_ac(w/'q', Path('build/kem_os.img'), dosyalar={'bin': elf, 'veri': VERI},
                      ag=ag, ek=['-no-reboot', *ek]) as (c, q, _), c.seri.open('rb') as f:
            f.seek(c.konum)
            kabuk = Kabuk(arm, q, SeriAkis(c.surec, f), say, w, olc)
            yield kabuk
        disk = w/'q/disk.img'
    else:
        if pc:
            for ad in ('k.elf', 'esp'):
                (w/ad).symlink_to((pc/ad).resolve())
        else:
            cekirdek_derle(w, 'build/codegen', CEKIRDEK)
        usb, nvme, sata = imajlar(w, elf, dosyalar=VERI)
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, smp=1,
                  ag_aygitlari=ag, qemu_ek=ek) as (q, p, seri), seri.open('rb') as f:
            c = Console(w, q, p, seri)
            f.seek(0, 2)
            kabuk = Kabuk(arm, q, SeriAkis(p, f), say, w, olc)
            yield kabuk
            c.expected = c.output()
            c.shutdown()
        disk = w/'kem_os_usb.img'
    dosya = kabuk.dosya
    fat = veri_fat(disk)
    fat.verify_info()
    assert set(fat.get('/VERI')) == set(dosya) | {'.', '..'}, fat.get('/VERI')
    for ad, veri in dosya.items():
        assert fat.get('/VERI/'+ad) == veri, ad
    print('FAT', len(dosya), 'dosya doğru')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    parser = argparse.ArgumentParser()
    parser.add_argument('--pc', type=Path)
    parser.add_argument('--olc', action='store_true')
    parser.add_argument('--uzun', action='store_true')
    parser.add_argument('--tek', choices=['arm64', 'x86_64'])
    a = parser.parse_args()
    if a.pc and not a.pc.resolve().is_relative_to(Path('build').resolve()):
        parser.error('Çekirdek build altında olmalı')
    os.environ.update(KEMGU_HIZLANDIRICI='tcg', KEMGU_ELF_ONBELLEK='1')
    sonuclar = {}
    bas = monotonic()
    for ad in ([a.tek] if a.tek else ['arm64', 'x86_64']):
        print(ad, round(monotonic()-bas, 2))
        with TemporaryDirectory(dir='build', prefix='a271-') as td, socket.socket() as es:
            es.bind(('127.0.0.1', 0))
            es.listen()
            es.settimeout(10)
            with konuk(Path(td).resolve(), ad == 'arm64', a.pc, es.getsockname()[1], a.olc) as c:
                print('hazır', round(monotonic()-bas, 2))
                sonuclar[ad], c.dosya = dene(c, es)
                if a.uzun:
                    from ek import ek
                    ek(c, es, c.dosya)
    if not a.tek:
        arm, pc = sonuclar['arm64'], sonuclar['x86_64']
        assert arm == pc, ('mimari farkı', [k for k in arm.keys() | pc.keys() if arm.get(k) != pc.get(k)])
        print('İleti ve kod eşliği', len(arm))
    print('ARAC271 OK', round(monotonic()-bas, 2), 'sn')
