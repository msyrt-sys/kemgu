"""CSV sütun grafiğini QEMU GOP üzerinde bağımsız piksel koordinatlarıyla ölç."""
from pathlib import Path
import re
import sys

from dalga12_kahin import boot, wait_for
from psf_kahin import screendump
from surec_imaj import imajlar
from surec_kahin import SurecConsole

CSV=b'ad,deger\nkar,-5\nsatis,10\nyarisi,=B2+B3\n'


def kos(w):
    u,n,s=imajlar(w,{'tablo.elf':(w/'tablo.elf').read_bytes()},dosyalar={'grafik.csv':CSV})
    with boot(w,u[0],n,s,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=SurecConsole(w,q,p,seri)

        def gecersiz(gelen):
            assert b'tablo gecersiz sutun\n' in gelen and b'cikis=2]' in gelen,gelen

        c.run('tablo /ev/veri/grafik.csv --grafik 3',gecersiz)
        bas=len(c.output())
        c.input('tablo /ev/veri/grafik.csv --grafik 2')
        koyu=bytes.fromhex('102236')
        arti=bytes.fromhex('61cfb0')
        eksi=bytes.fromhex('f4a07e')
        sifir=bytes.fromhex('a8b6c6')

        def ekran():
            g,y,ham=screendump(q.f,w/'tablo.ppm',q.response)
            assert g>=640 and y>=360
            def piksel(x,y):
                i=3*(y*g+x)
                return ham[i:i+3]
            if piksel(320,210)!=sifir or piksel(64,303)!=bytes.fromhex('72839a'):
                return None
            assert [piksel(x,210) for x in (165,320,475)]==[sifir]*3
            alanlar = ([y for y in range(104,265) if piksel(165,y)==eksi],
                       [y for y in range(104,265) if piksel(320,y)==arti],
                       [y for y in range(104,265) if piksel(475,y)==arti])
            assert alanlar==([*range(211,265)],[*range(104,210)],[*range(157,210)]),alanlar
            assert [piksel(165,200),piksel(320,220),piksel(475,110)]==[koyu]*3
            return True

        wait_for(p,ekran,seconds=12)
        c.vurus('esc')
        wait_for(p,lambda: re.search(rb'\[tablo\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n',c.output()[bas:]))
        c.expected=c.output()
        c.shutdown()
    print('Tablo grafiği: negatif, pozitif, formül ve sıfır ekseni doğrulandı')


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
