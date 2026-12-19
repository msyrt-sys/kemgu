"""Seri çıktıyı kullanmadan ham HDMI piksellerini üret ve QMP ile karşılaştır."""
import os
from pathlib import Path
from psf_kahin import font_yukle, glif_ciz, karsilastir


def ekran(q, w, dtb, ram, saat):
    font = font_yukle()
    beklenen = [0] * (640*480)
    satirlar = [f'KEMGU EL2 -> EL1 DTB {dtb}', 'PLATFORM Pi 3', 'CPU 4',
                f'VC RAM {ram} KART 10494082 UART {saat} ARM 700000000',
                f'BELLEK 0 {ram}', 'FAT32 /diskler/sd0p1 4bit HS=1 RO',
                'USB 1 VID 1033 PID 21930', 'USB SINIF 9', 'USB 2 VID 1575 PID 1',
                'USB SINIF 3', 'HID KLAVYE', 'DWC2 OK', 'pi> ']
    for y, satir in enumerate(satirlar):
        for x, harf in enumerate(satir):
            glif_ciz(beklenen, 640, 480, font, x*8, y*16, ord(harf), 0xffffff, 0)
    yol = w/'hdmi.ppm'
    q.call('screendump', {'filename': str(yol)})
    bas, boy, renk, px = yol.read_bytes().split(b'\n', 3)
    assert (bas, boy, renk) == (b'P6', b'640 480', b'255'), (bas, boy, renk)
    fark, ilk = karsilastir(px, beklenen, 640)
    assert not fark, (fark, ilk)
    print('HDMI 307200 piksel eşit')
    if os.getenv('PI_ORNEK') == '1':
        from PIL import Image
        Image.open(yol).save(Path('build')/'pi.png')
