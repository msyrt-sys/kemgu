"""İki x86 konuğunun UDP sohbeti, QEMU soket ağı ve tel kâhini."""
from pathlib import Path
import re
import sys

from ag_iki_konuk import hazir, hat, isaret, pc
from ag_arac_kahin import komut
from calisma_dizini import calisma_dizini
from pcap_oku import pcap_kayitlari
from surec_imaj import imajlar


def degisim(a,b):
    i = a.ser.stat().st_size
    a.input('sohbet dinle 9171 192.0.2.2 9172 iki taraftan')
    isaret(a,i,b'SOHBET HAZIR\n')
    r = komut(b,'sohbet gonder 9172 192.0.2.1 9171 ilk mesaj')
    assert re.fullmatch(rb'SOHBET HAZIR\niki taraftan\n\[sohbet\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n',r), r
    isaret(a,i,b'KABUK_HAZIR\n')
    assert re.fullmatch(rb'SOHBET HAZIR\nilk mesaj\n\[sohbet\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n',
                        a.ser.read_bytes()[i:]), a.ser.read_bytes()[i:]


def main(kok):
    a = hazir(kok,'sohbet-a')
    b = hazir(kok,'sohbet-b')
    uygulama = {'sohbet.elf': (kok/'sohbet.elf').read_bytes()}
    ad = imajlar(a,uygulama)
    bd = imajlar(b,uygulama)
    with calisma_dizini(prefix='sohbet-hat-') as tmp:
        yol = Path(tmp)/'ether'
        with pc(a,ad,hat(yol,True),'52:54:00:27:09:01') as c, pc(b,bd,hat(yol,False),'52:54:00:27:09:02') as d:
            c.run('ag ayarla 192.0.2.1/24 192.0.2.2',b'AG AYAR OK\n')
            d.run('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
            yanlis = komut(c,'sohbet gonder 0 192.0.2.2 9172 veri')
            assert b'sohbet gecersiz kip veya adres' in yanlis and b'cikis=2]' in yanlis,yanlis
            degisim(c,d)
        with (a/'ag.pcap').open('rb') as f:
            veri = [(x.kaynak_port,x.hedef_port,x.yuk[8:]) for x in pcap_kayitlari(f)
                    if x.protokol==17 and x.kaynak_port in (9171,9172)]
        assert veri==[(9172,9171,b'ilk mesaj'),(9171,9172,b'iki taraftan')],veri
    print('QEMU iki konuk UDP sohbet: iki içerik, kaynak/hedef port, geçersiz yerel port')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
