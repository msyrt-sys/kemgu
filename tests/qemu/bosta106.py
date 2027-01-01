"""ARM64 çekirdeği boşta uyur, girdiyle uyanır, iş varken uyumaz. Süre değil konuğun kendi sayaçları ölçülür."""
from collections import namedtuple
from pathlib import Path
import os
import re
import shutil
import socket
import struct
import sys
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, tik_bekle
from dalga43_arm import EK, git
from gorunum139 import ODAK, baslik
from oturum104 import Tablet, hucre
from qemu_arm import hizlandirici
from smp_kahin import bellek, sayac, semboller
from surec_elf import derle

FB, KARE = 0x43100000, 1280*800*4
AG, GIRIS, SERI = 1, 18, 0
Olcum = namedtuple('Olcum', 'tik tur uyku ap hat')


class Sayaclar:
    def __init__(self, w, q, p, sim, cekirdek):
        self.w, self.q, self.p, self.sim, self.cekirdek = w, q, p, sim, cekirdek
        self.tablo = bekle('Bekleme tablosu', lambda: sayac(q, w, sim['kbk_tablo']), surec=p)

    def oku(self):
        self.q.call('stop')
        try:
            t = struct.unpack('<31q', bellek(self.q, self.w, self.tablo, 248))
            tik = sayac(self.q, self.w, self.sim['kem_tik'])
            ap = ()
            if self.cekirdek > 1:
                k = sayac(self.q, self.w, self.sim['kas_kayitlar'])
                ap = tuple(sayac(self.q, self.w, k+i*512+376) for i in range(1, self.cekirdek))
            hat = {}
            for i in range(t[2]):
                taban, _, uyandirma = t[4+i*3:7+i*3]
                tur = SERI
                if taban:
                    tur = int.from_bytes(bellek(self.q, self.w, taban+8, 4), 'little')
                hat.setdefault(tur, []).append(uyandirma)
        finally:
            self.q.call('cont')
        return Olcum(tik, t[0], t[1], ap, hat)

    def arada(self, n):
        a = self.oku()
        tik_bekle(lambda: sayac(self.q, self.w, self.sim['kem_tik']), n, ilk=a.tik,
                  sure=60, aralik=.01, surec=self.p)
        return a, self.oku()

    def uyku_bekle(self, ad):
        # Başka hatlar da uyandırabilir. Her girdi için yeni bir uykuya
        # giriş bekle, sınanan hattın sayacını başarı koşuluna katma.
        def oku():
            return sayac(self.q, self.w, self.tablo+8)
        ilk = oku()
        bekle(ad+' uykuya giriş', oku, lambda n: n > ilk, surec=self.p, aralik=.002)

    def bosta(self, ad):
        # Tık 100 Hz'dir. Uyuyan döngü tık başına bir tur atar, uyumayan binlerce.
        self.uyku_bekle(ad)
        a, b = self.arada(100)
        tik = b.tik-a.tik
        tur, uyku, ap = b.tur-a.tur, b.uyku-a.uyku, [y-x for x, y in zip(a.ap, b.ap)]
        print(f'{ad}: {tik} tıkta BSP {tur} tur {uyku} uyku, AP {ap} tur', flush=True)
        assert uyku > 0 and all(ap), ('sayaç durmuş', ad, uyku, ap)
        assert tur <= 3*tik+20, ('BSP boşta dönüyor', ad, tur, tik)
        assert max(ap, default=0) <= 3*tik+20, ('AP boşta dönüyor', ad, ap, tik)

    def uyandirir(self, ad, tur, olay, n=20):
        a = self.oku()
        for i in range(n):
            self.uyku_bekle(ad)
            olay(i)
        self.uyku_bekle(ad)
        b = self.oku()
        fark = sum(b.hat.get(tur, [0]))-sum(a.hat.get(tur, [0]))
        print(f'{ad}: {n} olayda {fark} kesmeyle uyanma', flush=True)
        # Yüklü konakta olay uyanık ana ya da tıka denk gelebilir. Hat kapalıysa uykuyu yalnız tık bitirir, sayı sıfırdır.
        assert fark >= n//4, ('kesme uyandırmıyor', ad, fark, n)


def kuyruk_ilk_kareden_once(s, q, w, sim, p):
    """Klavye kuyruğu yokken masaüstü pikseli görünürse o an basılan tuş kaybolur."""
    def an():
        q.call('stop')
        try:
            return sayac(q, w, sim['avk_sahip']), any(bellek(q, w, FB, KARE))
        finally:
            q.call('cont')
    # Önceki açılıştan kalan bellek yok: ilk masaüstünde alan sıfırdır.
    def hazir():
        # İlk kareden önce ölen konuğu bir çizim gecikmesi gibi raporlama.
        seri = s.seri.read_bytes()[s.konum:]
        assert b'PANIK:' not in seri, ('İlk kare öncesi panik', seri[-256:])
        kuyruk, kare = an()
        assert kuyruk or not kare, ('kuyruk ilk kareden sonra', kuyruk, kare)
        return kare
    bekle('İlk kare', hazir, sure=60, surec=p)


def kos(w, img, derleyici, cekirdek, hiz, gic):
    os.environ['KEMGU_ARM_HIZ'] = hiz
    sim = semboller(img.with_suffix('.elf'))
    dosya = {'bin': {}}
    for ad, kaynak in (('bosta106', 'tests/qemu/bosta106.kem'), ('masaustu', 'test/kullanici/masaustu.kem')):
        elf = w/(ad+'.elf')
        if not elf.exists():
            derle(derleyici, Path(kaynak), elf, arm=True)
        dosya['bin'][elf.name] = elf.read_bytes()
    ag = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:9106', '-device', 'virtio-net-device,netdev=n0')
    vm = w/f'{hiz}{gic}'
    with kabuk_ac(vm, img, True, dosyalar=dosya, ag=ag,
                  ek=(*EK, '-no-reboot', '-smp', str(cekirdek), '-machine', f'gic-version={gic}')) as (s, q, _):
        p = s.surec
        o = Sayaclar(vm, q, p, sim, cekirdek)
        assert len(o.oku().hat) == 3, ('hatlar', o.oku().hat)
        o.bosta('kabuk')

        def harf(i):
            s.yaz(b'x')
            s.bekle(b'x')
        o.uyandirir('seri', SERI, harf)
        s.yaz(b'\b'*20)
        s.bekle(b'\b \b'*20)
        # QEMU sıradaki baytı okumadan hemen sonra verir. Biri FIFO denetimiyle hattın açılması arasına düşer.
        # QEMU GICv2 o an mandalladığı biti kendisi silmez.
        s.yaz(b'x\b'*1500)
        s.bekle(b'x\b \b'*1500, sure=60)
        o.bosta('seri yağmurundan sonra')

        s.yaz(b'baslat bosta106 ag\n')
        s.bekle(b'BOSTA HAZIR\n')
        o.bosta('ELF soket bekliyor')
        port = re.search(r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)',
                         q.call('human-monitor-command', {'command-line': 'info usernet'}))[1]
        with socket.create_connection(('127.0.0.1', int(port)), timeout=30) as c:
            def yanki(i):
                c.sendall(bytes([i]))
                assert c.recv(1) == bytes([i])
            yanki(0)
            o.uyandirir('ağ', AG, yanki)
        s.bekle(b'BOSTA AG BITTI\n'+ISTEM)

        s.yaz(b'baslat bosta106 hesap\n')
        s.bekle(b'BOSTA HESAP\n')
        a, b = o.arada(50)
        print(f'hesap: {b.tik-a.tik} tıkta {b.tur-a.tur} tur, {b.uyku-a.uyku} uyku', flush=True)
        assert b.tur > a.tur and b.uyku == a.uyku, ('iş varken uyudu', b.uyku-a.uyku)
        # Ölçümü bitiren konaktır. Erken çıkış ya da kaybolan Ctrl+C kabul edilmez.
        s.yaz(b'\x03')
        s.bekle(b'^C\n'+ISTEM, sure=60)
        s.komut('sonuc', b'143\n')

        # PID sırayla her işlemciye düşer. Boştaki AP işi beklemeden almalı.
        for _ in range(cekirdek):
            s.komut('baslat bosta106 cagrilar', b'')
            s.komut('sonuc', b'0\n')

        s.yaz(b'sunucu http /ev\n')
        s.bekle(b'HTTP dinliyor 8080\n')
        o.bosta('HTTP sunucusu')
        s.yaz(b'\x03')
        s.bekle(ISTEM)

        s.yaz(b'baslat masaustu oturum\n')
        kuyruk_ilk_kareden_once(s, q, vm, sim, p)
        c = Tablet(vm, s, q, img)
        hucre(c, *baslik(), 'Terminal 1', arka=ODAK)
        c.hazir()
        o.bosta('masaüstü')
        o.uyandirir('klavye', GIRIS, lambda i: c.vurus('a'))
        from piksel139 import istem
        istem(c, 'a'*20)
        o.uyandirir('tablet', GIRIS, lambda i: git(q, 700+10*i, 500, 1280, 800))
        c.vurus('esc')
        s.bekle(ISTEM)
        o.bosta('masaüstünden sonra kabuk')
    print(f'{hiz} {cekirdek} çekirdek, GICv{gic}: boşta uyku ve uyanma OK', flush=True)


if __name__ == '__main__':
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): bosta106')
    else:
        kosular = [(1, 'tcg', 2), (2, 'tcg', 3)]
        if hizlandirici() == 'kvm':
            kosular.append((2, 'kvm', 3))
        else:
            print('ATLANDI (KVM yok): boşta bekleme yalnız TCG ile ölçülüyor')
        with TemporaryDirectory(dir='build', prefix='b106-') as tmp:
            for kosu in kosular:
                kos(Path(tmp).resolve(), Path('build/kem_os.img').resolve(), sys.argv[1], *kosu)
