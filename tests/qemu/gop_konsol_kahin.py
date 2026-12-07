"""Gerçek GOP ve QEMU ramfb karelerinde kabuk geçmişini ve renkleri sınar."""
import re
import socket
import struct
from pathlib import Path
import sys

from ag_iki_konuk import hazir
from dalga12_kahin import boot, wait_for
from fat_yazici import KAYDIR
from psf_kahin import kabuk_goruntu, karsilastir, screendump
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def gop_bilgisi(c):
    adres = int(re.search(rb'^BILGI_ADRES (\d+)', c.ser.read_bytes(), re.M)[1])
    return struct.unpack('<24Q', c.mem(adres, 192))[3:9]


def kare(c, gen, yuk, *, geriye=0, girdi=''):
    beklenen = kabuk_goruntu(c.akis,girdi,gen=gen,yuk=yuk,geriye=geriye)
    son_fark = []

    def dogru():
        w,h,piksel = screendump(c.q.f,c.w/'gop-konsol.ppm',c.q.response)
        assert (w,h)==(gen,yuk), (w,h,gen,yuk)
        son_fark[:] = karsilastir(piksel,beklenen,w)
        return son_fark[0]==0

    try:
        wait_for(c.p,dogru,seconds=8)
    except AssertionError as hata:
        raise AssertionError((geriye,girdi,son_fark)) from hata


def gecmis(kok, cozunurluk):
    gen,yuk = cozunurluk
    w = hazir(kok,f'gop{gen}')
    usb,nvme,sata = imajlar(w,{})
    with boot(w,usb[0],nvme,sata,gop_coz=cozunurluk,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c = SurecConsole(w,q,p,seri)
        assert gop_bilgisi(c)[2:]==(gen,yuk,gen*4,1), gop_bilgisi(c)
        c.run('cat /olmayan',b'HATA bulunamadi\n')
        kare(c,gen,yuk)
        c.run('cat /diskler/usb0p1/kaydir.txt',KAYDIR)
        kare(c,gen,yuk)
        once = c.output()
        c.vurus('pgup')
        kare(c,gen,yuk)
        sayfa = (yuk-16)//16
        c.vurus('pgup','shift')
        kare(c,gen,yuk,geriye=sayfa)
        c.vurus('pgdn','shift')
        kare(c,gen,yuk)
        c.vurus('pgup','shift')
        c.vurus('x')
        kare(c,gen,yuk,girdi='x')
        c.vurus('backspace')
        kare(c,gen,yuk)
        assert c.output()==once
        c.run('cat /diskler/usb0p1/kaydir.txt',KAYDIR)
        for _ in range(3):
            c.vurus('pgup','shift')
        kare(c,gen,yuk,geriye=64)
        for _ in range(3):
            c.vurus('pgdn','shift')
        kare(c,gen,yuk)
        c.shutdown()
    print(f'GOP KONSOL {gen}×{yuk} BGRX, kırmızı hata ve 64 satır geçmiş birebir',flush=True)


def rgb_kipi(c, qt, fb, gen, yuk, adim):
    """fw_cfg üzerinden QEMU ramfb yüzeyini XBGR8888 olarak ayarla."""
    def komut(metin):
        qt.write(metin.encode()+b'\n')
        yanit = qt.readline().rstrip().split(maxsplit=1)
        assert yanit[0]==b'OK', (metin,yanit)
        return yanit[1] if len(yanit)==2 else b''

    def oku(n):
        return bytes(int(komut('inb 0x511'),0) for _ in range(n))

    def yaz(adres, veri):
        komut(f'write {adres:#x} {len(veri):#x} 0x{veri.hex()}')

    # QEMU fw_cfg dosya dizini, DMA yazımı ve RAMFBCfg gerçek emülatör arayüzleridir.
    komut('outw 0x510 0x19')
    adet, = struct.unpack('>I',oku(4))
    for _ in range(adet):
        boy,secici,ad = struct.unpack('>IH2x56s',oku(64))
        if ad.split(b'\0',1)[0]==b'etc/ramfb':
            break
    else:
        raise AssertionError('etc/ramfb yok')
    gecer = c.sayi('EKRAN_AYNA_TABAN')+65536-128
    assert c.sayi('ekran_ayna_n')<65536-128 and 0<gecer<2**32
    fourcc = int.from_bytes(b'XB24','little')
    ayar = struct.pack('>Q5I',fb,fourcc,0,gen,yuk,adim)
    assert len(ayar)==boy
    yaz(gecer+16,ayar)
    yaz(gecer,struct.pack('>IIQ',(secici<<16)|24,boy,gecer+16))
    dma = int.from_bytes(gecer.to_bytes(4,'big'),'little')
    komut(f'outl 0x518 {dma:#x}')
    assert c.mem(gecer,4)==b'\0'*4
    # OVMF ramfb başlangıçta BGRX verir. Test aynı fiziksel kareyi RGBX'e geçirir.
    ekran = c.sayi('ksv_ekran_adr')
    assert struct.unpack('<B7xQQQiiii',c.mem(ekran,48))==(1,fb,0,adim,gen,yuk,0,1)
    yaz(ekran+44,b'\0'*4)


def ramfb(kok):
    w = hazir(kok,'ramfb')
    usb,nvme,sata = imajlar(w,{})
    qt = w/'qt'
    args = ('-nic','none','-vga','none','-device','ramfb,id=rfb','-qtest',f'unix:{qt},server=on,wait=off')
    with boot(w,usb[0],nvme,sata,ag_aygitlari=args) as (q,p,seri):
        c = SurecConsole(w,q,p,seri)
        fb,_,gen,yuk,adim,bicim = gop_bilgisi(c)
        assert bicim==1 and gen*4==adim
        kare(c,gen,yuk)
        q.call('stop')
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(5)
            sock.connect(str(qt))
            with sock.makefile('rwb',buffering=0) as f:
                rgb_kipi(c,f,fb,gen,yuk,adim)
        q.call('cont')
        c.run('temizle')
        c.akis = 'KABUK_HAZIR\n'
        c.run('cat /olmayan',b'HATA bulunamadi\n')
        arka = c.mem(fb,4)
        assert arka==bytes.fromhex('10204000'), arka.hex()
        kare(c,gen,yuk)
        c.shutdown()
    print(f'GOP RAMFB {gen}×{yuk} RGBX, fiziksel baytlar ve QMP renkleri birebir',flush=True)


def kos(kok):
    for cozunurluk in ((800,600),(1280,800)):
        gecmis(kok,cozunurluk)
    ramfb(kok)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
