"""Yalnız yerel seri soket. Okuma istekleri dışında komut kabul etmez."""
import re
import select
import struct
import time
from pathlib import Path
import os
import sys

from kahin import paket, bekle, calisma_dizini, derle, yardimci, al, oku, sar, kg, oturum
from yer import istasyon, HAZIR
from qemu66 import cekirdek_derle, CEKIRDEK, Fat
from otp import baslik, kayit as otp_kayit, kontrol


class Ucus:
    def __init__(self, k, hedef=(1, 1)):
        self.hedef = hedef
        self.k = k
        self.giden = []
        self.gelen = []
        self.adim = 0

    def yolla(self, f, no, veri):
        b = paket(no, veri, len(self.giden), *self.hedef)
        self.giden.append(b)
        f.sendall(b)

    def tik(self, f):
        # Zaman tabanı 100 ms. Her onuncu örnekle bir kalp atışı.
        if self.adim % 10 == 0:
            self.yolla(f, 0, struct.pack('<IBBBBB', 0, 2, 3, 0, 3, 3))
        self.yolla(f, 30, struct.pack('<I6f', self.adim*100, .5, -1, .25, 0, 0, 0))
        self.adim += 1

    def yanit(self, f):
        bas = al(f, 10)
        assert bas[:1] == b'\xfd' and bas[2] == 1, 'İmzasız veya bozuk komut'
        b = bas + al(f, bas[1]+15)
        an = int.from_bytes(b[-12:-6], 'little')
        assert abs(time.time()-1420070400-an/100000) < 60
        y = struct.pack('<7fHBBB', 30, 0, 0, 0, 0, 0, 0, 512, *self.hedef, 0)
        assert b == paket(76, y, 0, 255, 190, self.k, an), 'Beklenmeyen uçuş girişi'
        self.gelen.append(b)
        assert len(self.gelen) == 1, 'Yinelenen istek'
        self.yolla(f, 77, struct.pack('<HB', 512, 0))


def zincir(w, imaj, izle, bozuk=False, cok=False, gunluk=None):
    psk, k = os.urandom(48), os.urandom(32)
    dosya = {'hat.psk': psk, 'mav.key': k}
    ucus = Ucus(k, (2, 42) if cok else (1, 1))
    yer = dosya.copy()
    if gunluk:
        kimlik = os.urandom(16) if gunluk == 'ayri' else psk[:16]
        defter = baslik(kimlik, 0, 8192) + os.urandom(8192)
        yer['log.kgd'] = defter
    with istasyon(w, yer) as (x, sol, xl, disk), yardimci(w, imaj, dosya) as (f, sag, a, log, _):
        komut = b'mavlink komut 512 30'
        if cok:
            komut += b' --hedef 2 42'
        if izle:
            komut = b'mavlink izle --kaydet' if gunluk else b'mavlink izle --ham'
        x.sendall(komut+b'\r')
        bekle(x, xl, b'MAV UART HAZIR', 15)
        ilk = oku(sol)
        sag.sendall(sar(ilk))
        son = oku(sag)
        sol.sendall(sar(son))
        kok = oturum(psk, ilk[20:], son[20:])
        basla = None
        bitis = time.monotonic()+35
        sonlandi = False
        kayit = bytearray()
        tel = []
        while HAZIR not in kayit or not sonlandi:
            simdi = time.monotonic()
            assert simdi < bitis, ('Zincir zaman aşımı', len(tel), kayit[-120:])
            sure = bitis-simdi
            if izle and basla is not None and ucus.adim < (54 if bozuk else 50):
                siradaki = basla + ucus.adim/10
                if simdi >= siradaki:
                    ucus.tik(f)
                    continue
                sure = min(sure, siradaki-simdi)
            for s in select.select([sol, sag, f, x], [], [], sure)[0]:
                if s == f:
                    ucus.yanit(f)
                elif s == x:
                    b = x.recv(8192)
                    assert b
                    xl.write(b)
                    kayit.extend(b)
                elif s == sol:
                    t = oku(sol)
                    if bozuk and t[5] == 3:
                        # Bozuk etiket ve geçerli kaydın kopyası arasında yalnız bir teslim.
                        sag.sendall(sar(t[:-1]+bytes([t[-1]^1])) + sar(t))
                    sag.sendall(sar(t))
                    no = int.from_bytes(t[24:32], 'little')
                    if t == kg(psk, kok, 0, 1, no, b'MVSON'):
                        sonlandi = True
                else:
                    t = oku(sag)
                    no = int.from_bytes(t[24:32], 'little')
                    if t[5] == 1:
                        assert t == kg(psk, kok, 1, 1, no, b'MVCAN')
                        if basla is None:
                            basla = time.monotonic()
                            if cok:
                                # Uçuş hattından gelen iki farklı aracın adreslerini öğren.
                                for hedef in [(1, 1), (2, 1), (2, 42)]:
                                    b = paket(0, struct.pack('<IBBBBB', 0, 2, 3, 0, 3, 3), 1, *hedef)
                                    f.sendall(b)
                                    ucus.giden.append(b)
                                    kayit_t = oku(sag)
                                    assert kayit_t == kg(psk, kok, 1, 2, len(ucus.giden), b)
                                    tel.append(kayit_t)
                                sol.sendall(sar(t))
                                for kayit_t in tel:
                                    sol.sendall(sar(kayit_t))
                                continue
                    else:
                        assert t == kg(psk, kok, 1, 2, no, ucus.giden[len(tel)])
                        tel.append(t)
                        if bozuk and izle:
                            if len(tel) in (10, 30, 50):
                                continue
                            if len(tel) == 21:
                                t = t[:-1]+bytes([t[-1]^1])
                    sol.sendall(sar(t))
        rapor = bekle(a, log, b'kemgu> ', 15)
        assert len(tel) == len(ucus.giden)
        if gunluk:
            fat = Fat(disk.read())
            loglar = {ad.lower(): ad for ad in fat.get('/GIZLI')}
            if gunluk == 'ayri':
                veri = b''.join(ucus.giden)
                veri = struct.pack('<4sII', b'MLOG', len(veri)+12, len(tel)) + veri
                konum = 0
                sonuc = bytearray()
                for no, ilk in enumerate(range(0, len(veri), 1024)):
                    b = veri[ilk:ilk+1024]
                    sonuc.extend(otp_kayit(defter, 0, 2, no, konum, b))
                    konum += len(b)+32
                assert len(tel) == 55 and len(veri) > 1024
                assert b'MAV /gizli/ucus.kgl' in kayit, kayit[-200:]
                assert fat.get('/GIZLI/'+loglar['ucus.kgl']) == sonuc
            else:
                konum = 0
                assert b'MAV ayri yeni kayit defteri gerekir' in kayit
                assert 'ucus.kgl' not in loglar
            kontrol(defter, fat.get('/GIZLI/'+loglar['log.kgd']), konum, 0)
            print('Kayıt defteri', gunluk, 'tüketim', konum, flush=True)
        elif izle:
            ham = [bytes(map(int, satir.split())) for satir in re.findall(rb'MAV HAM ([0-9 ]+)', kayit)]
            if bozuk:
                assert len(tel) == 60 and len(ham) == 56
                assert ham == [b for i, b in enumerate(ucus.giden, 1) if i not in (10, 21, 30, 50)]
                assert b'MAV iletim ret 56 1' in kayit
                print('60 kayıtta 3 kayıp ve 1 bit hatası, doğrulanmış teslim 56/60 = %93,33')
            else:
                assert ham == ucus.giden and len(ham) == 55, (len(ham), len(tel))
                assert kayit.count(b'HEARTBEAT 1 1') == 5
                assert kayit.count(b'ATTITUDE mrad 500 -1000 250 1 1') == 50
            assert not ucus.gelen and b'MAV iletim ret 0 0' in rapor
        else:
            if cok:
                for ad in (b'HEARTBEAT 1 1', b'HEARTBEAT 2 1', b'HEARTBEAT 2 42'):
                    assert ad in kayit
            assert len(ucus.gelen) == 1 and (b'COMMAND_ACK 512 0 2 42' if cok else b'COMMAND_ACK 512 0 1 1') in kayit
            assert (b'MAV iletim ret 1 2' if bozuk else b'MAV iletim ret 1 0') in rapor
            assert not select.select([f], [], [], .15)[0], 'Uçuş hattında fazladan bayt'
        print('ZİNCİR OK', len(tel), 'telemetri,', len(ucus.gelen), 'istek', flush=True)


if __name__ == '__main__':
    with calisma_dizini('z69-') as td:
        w = Path(td)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        imaj = derle(w/'arm', Path(sys.argv[1]), Path('build/kem_os_comb.kem'))
        for izle in (False, True):
            zincir(w, imaj, izle)
