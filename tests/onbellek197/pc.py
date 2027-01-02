"""UEFI kabuğu, aynı ELF ve üç ayrı QMP diski."""
from collections import Counter
from pathlib import Path
import sys
import re
from tempfile import TemporaryDirectory
from time import monotonic

from imaj197 import bagla

from dalga12_kahin import boot, Console
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from ortak import anlik, hazirla, tutarli, veriler
from surec_imaj import imajlar
from yas115 import Sayac


def say(q):
    sonuc = Counter()
    for r in q.call('query-blockstats'):
        if r.get('device') in ('dusb', 'dsata', 'dnvme'):
            for k in ('rd_operations', 'rd_bytes', 'wr_operations', 'flush_operations'):
                sonuc[r['device'][1:]+'_'+k] = r['stats'][k]
    assert len(sonuc)==12
    return sonuc


def dene(w, acik):
    elf = hazirla(w)
    usb, nvme, sata = imajlar(w, elf, ek_dizinler=veriler(), yazilacak=('sata','nvme'))
    iz = Sayac(w,w/'k.elf') if acik else None
    with boot(w, usb[0], nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic','none'),qemu_ek=iz.ek if iz else ()) as (q, p, seri), seri.open('rb') as f:
        c = Console(w, q, p, seri)
        f.seek(0,2)
        uart = SeriAkis(p,f)
        def oku(adr):
            return int.from_bytes(c.mem(adr,8),'little')
        h = oku(c.symbols['xfd_havuz']) if acik else 0
        if acik:
            print('havuz', hex(h), 'öbek', hex(c.symbols['__heap_start']), hex(c.symbols['__heap_end']))
            assert h and h%4096==0 and oku(h)==320
            son = h+128+64*320+320*4112+16400+48
            assert son<=0x54000000 and (h>=c.symbols['__heap_end'] or son<=c.symbols['__heap_start'])

        def kos(ad, disk):
            yol = '/diskler/'+disk+('0p2' if disk=='usb' else '0p1')
            once = say(q)
            if iz:
                bas = iz.oku()
            def kontrol(veri):
                assert re.fullmatch(rb'\[d.elf pid=\d+ cikis=0\]\n', veri), (ad, veri)
            ham = seri_komut(uart, 'calistir /diskler/usb0p2/bin/d.elf '+ad+' '+yol)
            assert ham.startswith(b'\n') and ham.endswith(b'KABUK_HAZIR\n')
            kontrol(ham[1:-len(b'KABUK_HAZIR\n')])
            fark = say(q)-once
            # UART yankısı ve GOP çizimi yükten bağımsız. Yalnız dosya
            # vekili, FAT planı ve ortak önbellek simgelerini say.
            komut = 0
            if iz:
                alan = ('k/xfd_', 'k/kv_aralik', 'k/kd_doldur',
                        'k/drivers.fs.fat32_sektor.', 'k/runtime.kem_dosya_onbellek.')
                farklar = iz.fark(bas)
                komut = sum(v for k,v in farklar.items() if k.startswith(alan))
                if ad in ('kucuk','buyuk','dizin') and not fark:
                    assert farklar.get('k/runtime.kem_dosya_onbellek.do_oku',0)>0
            print(disk, ad, dict(fark), komut, flush=True)
            if iz and ad in ('kucuk','buyuk','dizin'):
                tavan = (15000000 if fark else 2000000) if ad=='buyuk' else (500000 if fark else 30000)
                assert 0<komut<tavan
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
                    assert 0<ilk[disk+'_rd_operations']<={'kucuk':6,'dizin':1,'buyuk':65}[ad]
                    assert ilk[disk+'_rd_bytes']<={'kucuk':6656,'dizin':1536,'buyuk':1064960}[ad]
                    # Gerçek bağ ve aygıt türü başlıkta ayrı durur.
                    assert oku(h+32)%4 == {'sata':1, 'nvme':2, 'usb':3}[disk]
                    assert oku(h+24) == oku(c.symbols['bd_usb_yazma' if disk=='usb' else 'bd_ic_yazma'])
        def sayaclar():
            return [oku(c.symbols[s]) for s in ('bd_ic_yazma','bd_usb_yazma')]

        for disk in ('sata', 'nvme', 'usb'):
            bolum = disk+('0p2' if disk=='usb' else '0p1')
            assert seri_komut(uart, 'bagla --yazilabilir '+bolum) == b'\nKABUK_HAZIR\n'
            if not acik:
                for ad in ('hazir','degistir','dogrula'):
                    kos(ad,disk)
                continue
            eski = sayaclar()
            tutarli(lambda ad: kos(ad,disk), lambda: anlik(c.mem, h), disk)
            yeni = sayaclar()
            i = int(disk=='usb')
            assert eski[i]<yeni[i]==oku(h+24) and eski[1-i]==yeni[1-i]
        if acik:
            for ad in ('ilk','yaz','kes','tasi','sil','bayat'):
                kos(ad,'usb')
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
