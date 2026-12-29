"""UEFI kabuğu, aynı ELF ve üç ayrı QMP diski."""
from collections import Counter
from pathlib import Path
import sys
import re
from tempfile import TemporaryDirectory
from time import monotonic

from imaj import bagla

from dalga12_kahin import boot, Console
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from olc import girdi
from surec_imaj import imajlar
from surec_elf import derle

D = Path(__file__).parent


def say(q):
    sonuc = Counter()
    for r in q.call('query-blockstats'):
        if r.get('device') in ('dusb', 'dsata', 'dnvme'):
            for k in ('rd_operations', 'rd_bytes', 'wr_operations', 'flush_operations'):
                sonuc[r['device'][1:]+'_'+k] = r['stats'][k]
    assert len(sonuc)==12
    return sonuc


def hazirla(w):
    kaynak = (D.parent/'onbellek193/deney.kem.in').read_text(encoding='utf-8')
    i = kaynak.index('    kag_satir("HAZIR193");')
    j = kaynak.index('    eğer kag_esit(ad,"buyuk")', i)
    kaynak = kaynak[:i]+'''    değişken kok: metin=sis_argv(argv,2);
'''+kaynak[j:]
    kaynak = re.sub('"/ev(/[^"]*)"', r'metin_birlestir(kok,"\1")', kaynak.replace('argc!=2','argc!=3'))
    (w/'d.kem').write_text(kaynak, encoding='utf-8', newline='')
    derle('build/codegen', w/'d.kem', w/'d.elf')
    return {'d.elf': (w/'d.elf').read_bytes()}


def dene(w, acik):
    elf = hazirla(w)
    usb, nvme, sata = imajlar(w, elf, ek_dizinler=girdi())
    with boot(w, usb[0], nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic','none')) as (q, p, seri), seri.open('rb') as f:
        c = Console(w, q, p, seri)
        f.seek(0,2)
        uart = SeriAkis(p,f)
        def oku(adr):
            return int.from_bytes(c.mem(adr,8),'little')
        h = oku(c.symbols['xfd_havuz']) if acik else 0
        if acik:
            print('havuz', hex(h), 'öbek', hex(c.symbols['__heap_start']), hex(c.symbols['__heap_end']))
            assert h and h%4096==0 and oku(h)==320
            son = h+128+64*320+320*4112
            assert son<=0x54000000 and (h>=c.symbols['__heap_end'] or son<=c.symbols['__heap_start'])

        def kos(ad, disk):
            yol = '/diskler/'+disk+('0p2' if disk=='usb' else '0p1')
            once = say(q)
            def kontrol(veri):
                assert re.fullmatch(rb'\[d.elf pid=\d+ cikis=0\]\n', veri), (ad, veri)
            ham = seri_komut(uart, 'calistir /diskler/usb0p2/bin/d.elf '+ad+' '+yol)
            assert ham.startswith(b'\n') and ham.endswith(b'KABUK_HAZIR\n')
            kontrol(ham[1:-len(b'KABUK_HAZIR\n')])
            fark = say(q)-once
            print(disk, ad, dict(fark), flush=True)
            return fark
        kos('bos','usb')
        assert not kos('bos','usb')
        for disk in ('sata', 'nvme', 'usb'):
            for ad in ('kucuk', 'dizin', 'buyuk'):
                ilk = kos(ad,disk)
                son = kos(ad,disk)
                if ad!='dizin':
                    assert ilk[disk+'_rd_bytes'] >= (4096 if ad=='kucuk' else 1048576)
                if acik:
                    assert not son
                    # Gerçek bağ ve aygıt türü başlıkta ayrı durur.
                    assert oku(h+32)%4 == {'sata':1, 'nvme':2, 'usb':3}[disk]
                    assert oku(h+24) == oku(c.symbols['bd_usb_yazma' if disk=='usb' else 'bd_ic_yazma'])
        c.expected = c.output()
        c.shutdown()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    if len(sys.argv)>1:
        dene(Path(sys.argv[1]).resolve(), '--taban' not in sys.argv)
    else:
        with TemporaryDirectory(dir='build', prefix='pc197-') as td:
            w = Path(td).resolve()
            bagla(w)
            bas = monotonic()
            dene(w, True)
            print('PC197 OK', round(monotonic()-bas,2), 'sn')
