"""Konuk tıklarını, WFI dönüşlerini ve QEMU PL011 okumalarını ayrı say."""
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, tik_bekle
from smp_kahin import bellek, sayac, semboller


def olc(w, imaj, taban=False, ek=()):
    iz = w/'iz'
    sim = semboller(imaj.with_suffix('.elf'))
    with kabuk_ac(w/'q', imaj, ek=('-no-reboot', '-trace', f'enable=pl011_read,file={iz}', *ek)) as (c,q,_):
        def tik():
            return sayac(q, w, sim['kem_tik'])
        t = bekle('WFI tablosu', lambda: sayac(q,w,sim['kbk_tablo']), surec=c.surec)
        c.komut('pwd', b'/\n')
        bekle('WFI dönüşü', lambda: sayac(q,w,t+8), surec=c.surec)
        if 'arm_seri_irq' in sim:
            assert sayac(q,w,sim['arm_seri_irq'],4) == (0 if taban else 33)
        assert b'reg FR' in iz.read_bytes()
        ilk = iz.stat().st_size
        a = tik()
        uyku = sayac(q,w,t+8)
        bas = monotonic()
        tik_bekle(tik, 100, ilk=a, sure=15, aralik=.005, surec=c.surec)
        sure = monotonic()-bas
        n = sayac(q,w,t+8)-uyku
        okuma = iz.read_bytes()[ilk:].count(b'pl011_read')
        print(imaj, 'tık', tik()-a, 'WFI', n, 'saniyede', round(n/sure,2), 'PL011', okuma)
        assert 90 <= n <= 160 and (okuma >= n if taban else okuma == 0)
        once = sayac(q,w,t+8)
        for i in range(32):
            bekle('uyku',lambda: sayac(q,w,t+8),lambda v: v>once,surec=c.surec,aralik=.002)
            once = sayac(q,w,t+8)
            c.komut(f'echo {i}',f'{i}\n'.encode())
        if not taban:
            _, _, hat, _, aygit, irq, uyan = struct.unpack('<7Q', bellek(q,w,t,56))
            assert hat==1 and aygit==0 and irq==33 and uyan>0
            print('32 komut, seri uyanış', uyan)


if __name__=='__main__':
    for i,imaj in enumerate(sys.argv[1:]):
        with TemporaryDirectory(dir='build', prefix='bos203-') as td:
            olc(Path(td).resolve(), Path(imaj), i==0)
