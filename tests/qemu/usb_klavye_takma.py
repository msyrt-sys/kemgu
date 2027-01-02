#!/usr/bin/env python3
"""Çalışırken takılan USB klavye yazar (D-1825, U17 ve kb_usb_bozuk).

1. Klavyesiz, kesmesiz PS/2 yoklamalı açılışta sonradan takılan klavye çalışır, sökülüp takılınca da.
2. Aktarım hatasıyla bırakılan klavyenin yerine takılan klavye çalışır. Hata, kabuğun hata durumunda
   yazdığı `kb_usb_bozuk` bayrağı QEMU gdb ucundan yazılarak kurulur.
4. Sekiz bayttan kısa klavye raporu (G830) kabuğu bitirmez, sonraki raporlar okunur.
3. Numaralama başlarken çıkarılan aygıt, aynı anda takılan klavyeyi engellemez.
"""
from pathlib import Path
import shutil
import socket
import subprocess
import sys

from fat_yazici import hazirla
from usb_depo_acilis import Konuk, iyi


class Gdb:
    """Yalnız bellek yazma, durma noktası, durdurma ve sürdürme."""
    def __init__(self, yol):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(60)
        self.s.connect(str(yol))
        self.b = b''
        self.iste('?')

    def bayt(self):
        while not self.b:
            self.b = self.s.recv(4096)
            assert self.b, 'gdb ucu kapandı'
        c, self.b = self.b[:1], self.b[1:]
        return c

    def al(self):
        while self.bayt() != b'$':
            pass
        v = b''
        while (c := self.bayt()) != b'#':
            v += c
        self.bayt(), self.bayt()
        self.s.sendall(b'+')
        return v.decode()

    def yolla(self, m):
        self.s.sendall(f'${m}#{sum(m.encode()) & 255:02x}'.encode())

    def iste(self, m):
        self.yolla(m)
        return self.al()

    def durdur(self):
        self.s.sendall(b'\x03')
        assert self.al()[0] in 'ST'


def adres(elf, ad):
    c = subprocess.run(['nm', str(elf)], capture_output=True, text=True, check=True).stdout
    x = [s.split()[0] for s in c.splitlines() if s.split()[-1] == ad]
    assert len(x) == 1, (ad, x)
    return int(x[0], 16)


def tak(k, ad='k1', port='1'):
    k.komut('device_add', driver='usb-kbd', bus='x.0', port=port, id=ad)


def yazar(k):
    """Takma işlenene dek ilk tuşlar kaybolabilir: boş Enter yeni istem getirene dek denenir."""
    def enter():
        bas = k.cikti().count(b'KABUK_HAZIR\n')
        k.tus('ret', True)
        k.tus('ret', False)
        return k.cikti().count(b'KABUK_HAZIR\n') > bas
    k.bekle('klavye yazmadı', enter, 20)
    k.bekle('istem', lambda: k.cikti().endswith(b'KABUK_HAZIR\n'))
    k.saglam_bellek()


def sok(k, ad='k1'):
    k.komut('device_del', id=ad)


def sonradan(elf, w):
    k = Konuk(elf, w, iyi(w), ())
    try:
        tak(k)
        yazar(k)
        sok(k)
        tak(k, 'k2')
        yazar(k)
    finally:
        k.kapat()


def bozuk(elf, w):
    uc = w/'klavye-gdb.sock'
    uc.unlink(missing_ok=True)
    k = Konuk(elf, w, [*iyi(w), '-gdb', f'unix:{uc},server=on,wait=off'],
              ('-device', 'usb-kbd,bus=x.0,port=1,id=k1'))
    try:
        k.saglam_bellek()
        g = Gdb(uc)
        assert g.iste(f'M{adres(elf, "kb_usb_bozuk"):x},1:01') == 'OK'
        g.yolla('c')
        # Bırakılan klavye yazmamalı: bayrağın gerçekten etkili olduğu da böylece ölçülür.
        k.tus('ret', True)
        k.tus('ret', False)
        bas = len(k.cikti())
        for _ in range(20):
            k.tus('ret', True)
            k.tus('ret', False)
        assert b'KABUK_HAZIR' not in k.cikti()[bas+12:], 'bayrak etkisiz, sınama bir şey ölçmüyor'
        sok(k)
        tak(k, 'k2')
        yazar(k)
    finally:
        k.kapat()


def kisa(elf, w):
    uc = w/'klavye-gdb.sock'
    uc.unlink(missing_ok=True)
    k = Konuk(elf, w, [*iyi(w), '-gdb', f'unix:{uc},server=on,wait=off'])
    try:
        g = Gdb(uc)
        def oku(a):
            return int.from_bytes(bytes.fromhex(g.iste(f'm{a:x},8')), 'little')
        # Aktarım kaydı: 0. sözcük durum (2 tamam), 40. bayt alınan boy. Boy durumdan önce yazılır.
        kayit = oku(adres(elf, 'bh_kayitlar'))
        nokta = f'2,{kayit:x},8'
        assert g.iste('Z'+nokta) == 'OK'
        g.yolla('c')
        k.tus('a', True)
        assert g.al()[0] in 'ST'
        assert (oku(kayit), oku(kayit+40)) == (2, 8)
        assert g.iste(f'M{kayit+40:x},1:03') == 'OK'
        assert g.iste('z'+nokta) == 'OK'
        g.yolla('c')
        k.tus('a', False)
        yazar(k)
        assert b'KABUK HATA' not in k.cikti(), k.cikti()[-400:]
    finally:
        k.kapat()


def cekilen(elf, w):
    uc = w/'klavye-gdb.sock'
    uc.unlink(missing_ok=True)
    k = Konuk(elf, w, [*iyi(w), '-gdb', f'unix:{uc},server=on,wait=off'], ())
    try:
        g = Gdb(uc)
        nokta = f'1,{adres(elf, "drivers.usb.xhci_cekirdek.xhci_kok_baslat"):x},1'
        assert g.iste('Z'+nokta) == 'OK'
        k.komut('device_add', driver='usb-mouse', bus='x.0', port='2', id='giden')
        tak(k, 'k1', '4')
        g.yolla('c')
        assert g.al()[0] in 'ST'
        sok(k, 'giden')
        assert g.iste('z'+nokta) == 'OK'
        g.yolla('c')
        yazar(k)
    finally:
        k.kapat()


def main(elf, w):
    hazirla(w/'nvme.img', True, True)
    shutil.copyfile(w/'nvme.img', w/'iyi.img')
    for ad, is_ in (('sonradan takılan', sonradan), ('hata sonrası takılan', bozuk), ('numaralamada çekilen', cekilen),
                    ('kısa rapor', kisa)):
        if len(sys.argv) > 3 and sys.argv[3] != is_.__name__:
            continue
        is_(elf, w)
        print(f'USB_KLAVYE_TAKMA {ad}: yazdı', flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
