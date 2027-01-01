#!/usr/bin/env python3
"""Açılamayan USB depo yalnız kendisini dışarıda bırakır (D-1820, U8/U14/U16).

Her açılışta sağlam NVMe vardır. Açılamayan aygıt sağlam USB bellekten önce numaralanır; kabuk
gelmeli, neden yazılmalı ve sağlam bellekten dosya okunmalıdır. Son tur aygıtları çalışırken takar.
"""
from pathlib import Path
import json
import shutil
import socket
import subprocess
import sys
import time

from fat_yazici import MERHABA, hazirla

KARTSIZ = ['-device', 'usb-bot,bus=x.0,port=2,id=b', '-device', 'scsi-cd,bus=b.0']
CD = ['-drive', 'if=none,id=kotu,format=raw,readonly=on,media=cdrom,file={bos}',
      '-device', 'usb-storage,bus=x.0,port=2,drive=kotu']
SEKTOR4K = ['-drive', 'if=none,id=kotu,format=raw,file={bos}', '-device', 'usb-bot,bus=x.0,port=2,id=b', '-device',
            'scsi-hd,bus=b.0,drive=kotu,logical_block_size=4096,physical_block_size=4096']
ACILIS = [('kartsız okuyucu', KARTSIZ, 'usb ortam yok'), ('USB CD-ROM', CD, 'scsi disk degil'),
          ('4096 baytlık sektör', SEKTOR4K, 'blok sektor boyu desteklenmiyor'), ('sorunsuz', [], None)]
TUS = {'/': ('7', True), '.': ('slash', False), ' ': ('spc', False), 'i': ('apostrophe', False)}


class Konuk:
    def __init__(self, elf, w, ek, klavye=('-device', 'usb-kbd,bus=x.0,port=1')):
        self.seri, qmp = w/'depo-seri.txt', w/'depo-qmp.sock'
        for p in (self.seri, qmp):
            p.unlink(missing_ok=True)
        self.p = subprocess.Popen(
            ['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-display', 'none', '-no-reboot',
             '-serial', f'file:{self.seri}', '-kernel', str(elf), '-qmp', f'unix:{qmp},server=on,wait=off',
             '-device', 'isa-debug-exit,iobase=0xf4,iosize=0x04', '-device', 'qemu-xhci,id=x',
             *klavye, '-drive', f'if=none,id=d0,format=raw,file={w/"nvme.img"}',
             '-device', 'nvme,drive=d0,serial=kemgu8', *ek], stderr=(w/'depo-qemu.log').open('w'))
        try:
            self.bekle('QMP', qmp.exists)
            s = socket.socket(socket.AF_UNIX)
            s.settimeout(20)
            s.connect(str(qmp))
            self.f = s.makefile('rwb', buffering=0)
            self.f.readline()
            self.komut('qmp_capabilities')
            self.bekle('kabuk', lambda: b'KABUK_HAZIR\n' in self.cikti())
        except BaseException:
            self.kapat()
            raise

    def cikti(self):
        return self.seri.read_bytes() if self.seri.exists() else b''

    def bekle(self, ad, kosul, sure=60):
        son = time.monotonic()+sure
        while not kosul():
            if self.p.poll() is not None or time.monotonic() > son:
                raise AssertionError((ad, self.p.poll(), self.cikti()[-900:].decode('utf-8', 'replace')))
            time.sleep(.05)

    def komut(self, ad, **a):
        self.f.write(json.dumps({'execute': ad, 'arguments': a}).encode()+b'\n')
        while True:
            d = json.loads(self.f.readline())
            if 'error' in d:
                raise RuntimeError(d['error'])
            if 'return' in d:
                return d['return']

    def tus(self, kod, bas):
        self.komut('input-send-event', events=[{'type': 'key', 'data': {
            'down': bas, 'key': {'type': 'qcode', 'data': kod}}}])
        time.sleep(.04)

    def yaz(self, satir):
        """Komutu yaz, yeni KABUK_HAZIR'a kadarki çıktıyı ver."""
        bas = len(self.cikti())
        for c in satir:
            kod, shift = TUS.get(c, (c, False))
            if shift:
                self.tus('shift', True)
            self.tus(kod, True)
            self.tus(kod, False)
            if shift:
                self.tus('shift', False)
        self.tus('ret', True)
        self.tus('ret', False)
        self.bekle(satir, lambda: b'KABUK_HAZIR\n' in self.cikti()[bas:])
        return self.cikti()[bas:]

    def saglam_bellek(self):
        c = self.yaz('cat /diskler/usb0p1/merhaba.txt')
        assert MERHABA in c, c[-400:].decode('utf-8', 'replace')

    def kapat(self):
        self.p.kill()
        self.p.wait()


def iyi(w, ek=('-device', 'usb-storage,bus=x.0,port=3,drive=iyi')):
    return ['-drive', f'if=none,id=iyi,format=raw,file={w/"iyi.img"}', *ek]


def main(elf, w):
    hazirla(w/'nvme.img', True, True)
    shutil.copyfile(w/'nvme.img', w/'iyi.img')
    (w/'bos.img').write_bytes(bytes(8 << 20))
    for ad, kotu, neden in ACILIS:
        k = Konuk(elf, w, [a.format(bos=w/'bos.img') for a in kotu]+iyi(w))
        try:
            # Kök port numarası QEMU'nun USB 2/3 kapı dizilişine bağlıdır, denetlenen nedendir.
            uyari = [s.split(': ')[-1] for s in k.cikti().decode().split('\n') if 'USB depo atlandi' in s]
            assert uyari == ([neden] if neden else []), uyari
            assert b'KABUK HATA' not in k.cikti(), k.cikti()[-600:]
            k.saglam_bellek()
            print(f'USB_DEPO_ACILIS {ad}: kabuk ve sağlam bellek geldi', flush=True)
        finally:
            k.kapat()
    k = Konuk(elf, w, [a.format(bos=w/'bos.img') for a in CD[:2]]+iyi(w, ()))
    try:
        k.komut('device_add', driver='usb-storage', bus='x.0', port='2', drive='kotu', id='akotu')
        k.bekle('USB CD uyarısı', lambda: b'scsi disk degil' in k.cikti())
        k.komut('device_add', driver='usb-storage', bus='x.0', port='3', drive='iyi', id='aiyi')
        k.bekle('sağlam bellek', lambda: b'usb0p1' in k.yaz('df'))
        k.saglam_bellek()
        assert k.cikti().count(b'USB depo atlandi') == 1, k.cikti()[-900:]
        print('USB_DEPO_ACILIS çalışırken: açılamayan aygıttan sonra takılan bellek geldi', flush=True)
    finally:
        k.kapat()


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
