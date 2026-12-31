"""USB klavyeli PC. Konuğun tık sayacı ve QEMU aygıt izleri."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from bekle import tik_bekle
from dalga12_kahin import boot, Console
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from surec_imaj import imajlar


def olc(w, pc, taban=False):
    for ad in ('k.elf', 'esp'):
        (w/ad).symlink_to((pc/ad).resolve())
    usb, nvme, sata = imajlar(w, {})
    iz = w/'iz'
    olay = w/'olay'
    olay.write_text('serial_read\nusb_xhci_*_read\n', encoding='utf-8', newline='')
    with boot(w, usb[0], nvme, sata, klavye='usb', seri_stdio=True, smp=1,
              ag_aygitlari=('-nic','user,model=e1000,restrict=on,ipv6=off'),
              qemu_ek=['-trace', f'events={olay},file={iz}']) as (q,p,seri), seri.open('rb') as f:
        c = Console(w, q, p, seri)
        def oku(adr):
            return int.from_bytes(c.mem(adr, 8), 'little')
        def tik():
            return oku(c.symbols['kdl_cekirdek_bsp']+16)
        f.seek(0, 2)
        s = SeriAkis(p, f)
        assert len(q.call('query-cpus-fast')) == 1
        assert seri_komut(s, 'echo ilk') == b'\nilk\nKABUK_HAZIR\n'
        ilk = iz.read_bytes()
        assert b'serial_read' in ilk and b'usb_xhci' in ilk
        kayit = oku(c.symbols['kesme_tablo'])+78*32
        once = oku(kayit+8)
        if not taban:
            assert oku(kayit) == 10 and once > 0
        bas = iz.stat().st_size
        a = tik()
        tik_bekle(tik, 100, ilk=a, sure=30, aralik=.02, surec=p)
        veri = iz.read_bytes()[bas:]
        n = veri.count(b'serial_read')
        print('tık', tik()-a, 'seri', n, 'xHCI', veri.count(b'usb_xhci'))
        assert b'usb_xhci' not in veri and (n > 0 if taban else n == 0)
        assert seri_komut(s, 'echo son') == b'\nson\nKABUK_HAZIR\n'
        if not taban:
            assert oku(kayit+8) > once
        c.expected = c.output()
        c.run('echo tus', b'tus\n')
        c.expected = c.output()
        c.shutdown()


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='pc203-') as td:
        if not __debug__:
            raise RuntimeError('Denetimler açık olmalı')
        w = Path(td).resolve()
        if len(sys.argv) == 1:
            from imaj197 import bagla
            pc = w/'imaj'
            bagla(pc)
        else:
            pc = Path(sys.argv[1])
        olc(w, pc, '--taban' in sys.argv)
        print('KESME203 PC OK')
