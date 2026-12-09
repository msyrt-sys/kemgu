"""Arayüz sayaçlarının QMP okuması ve bağımsız Ethernet tel karşılaştırması."""
from pathlib import Path
import struct
import sys

from ag_es import EthernetEs, ES_IP, ES_MAC, KONUK_IP, arp, ethernet, ipv4, udp
from ag_http_kahin import HttpKonsol
from ag_arac_kahin import komut
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku
from surec_imaj import imajlar

MAC = bytes.fromhex('525400271001')
BASLIK = b'AG ISTATISTIK arayuz rx tx rx_bayt tx_bayt rx_hata'


def ham_kayitlar(yol):
    with yol.open('rb') as f:
        bas = f.read(24)
        bicim = {b'\xd4\xc3\xb2\xa1': '<', b'\xa1\xb2\xc3\xd4': '>'}[bas[:4]]
        assert struct.unpack(bicim + 'I', bas[20:24]) == (1,)
        while baslik := f.read(16):
            _, _, n, asil = struct.unpack(bicim + 'IIII', baslik)
            veri = f.read(n)
            assert n == asil == len(veri)
            yield veri


def sayac(c):
    lines = komut(c,'ag istatistik').splitlines()
    assert lines[0]==BASLIK, lines
    return {x[2].decode(): tuple(map(int,x[3:])) for x in [l.split() for l in lines[1:-1]]}


def fark(a,b):
    return tuple(y-x for x,y in zip(a,b))


def main(w):
    usb, nvme, sata = imajlar(w,{'ping.elf': (w/'ping.elf').read_bytes()})
    tel = w/'istatistik.pcap'
    es = EthernetEs(dizin=w)
    args = ('-netdev',es.qemu_netdev(),'-device',f'e1000,netdev=n0,mac={MAC.hex(":")}',
            '-object',f'filter-dump,id=tel,netdev=n0,file={tel}')
    with es, boot(w,usb[0],nvme,sata,ag_aygitlari=args) as (q,p,s):
        c = HttpKonsol(w,q,p,s)
        c.run('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
        once = sayac(c)
        assert set(once)=={'lo','eth0'}
        tel_bas = len(list(ham_kayitlar(tel)))
        es.gonder(ethernet(MAC,ES_MAC,2054,arp(1,ES_MAC,ES_IP,bytes(6),KONUK_IP)))
        for i in range(3):
            pdu = udp(ES_IP,KONUK_IP,9102,9103,b'dalga27'+bytes([i])*100)
            ip = ipv4(ES_IP,KONUK_IP,17,pdu,kimlik=i+5)
            if i==2:
                ip = ip[:10] + bytes([ip[10]^1]) + ip[11:]
            es.gonder(ethernet(MAC, ES_MAC, 2048, ip))
        wait_for(p,lambda:int.from_bytes(c.mem(c.symbols['ag_rx_sayi'],8),'little') >= once['eth0'][0]+4)
        assert b'PING alinan 1 / 1' in komut(c,'ping 127.0.0.1 1 0 200')
        son = sayac(c)
        for ar in ('lo','eth0'):
            assert all(n>=0 for n in fark(once[ar],son[ar]))
        rx,tx,rb,tb,err = son['eth0']
        assert (rx,tx,rb,tb) == tuple(int.from_bytes(c.mem(c.symbols['ag_'+a],8),'little') for a in ('rx_sayi','tx_sayi','rx_bayt','tx_bayt'))
        lo_rx,lo_tx,lo_rb,lo_tb,lo_err = fark(once['lo'],son['lo'])
        assert lo_rx==lo_tx==2 and lo_rb==lo_tb==148 and lo_err==0
        teller = list(ham_kayitlar(tel))[tel_bas:]
        gelen = [x for x in teller if x[:6]==MAC]
        giden = [x for x in teller if x[6:12]==MAC]
        bozuk = 0
        for ham in gelen:
            try:
                cerceve_oku(ham)
            except ValueError:
                bozuk += 1
        assert bozuk==1
        assert fark(once['eth0'],son['eth0']) == (len(gelen),len(giden),sum(map(len,gelen)),sum(map(len,giden)),bozuk)
        c.expected = c.output()
        c.shutdown()
    print('QMP ve pcap eth0 sayaçları eşit, lo iki çerçeve, bozuk IPv4 +1')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
