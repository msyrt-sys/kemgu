"""DHCP ile verilen yerel DNS uçlarında TTL, yeniden deneme ve bozuk yanıt."""
import argparse
from pathlib import Path
import re
import socket
import struct
import threading
import time

from ag_es import (ES_IP, ES_MAC, KONUK_IP, EthernetEs, arp, dhcp_yanit,
                   dns_a_yanit, ethernet, ipv4, udp)
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar
from surec_kahin import SurecConsole

MAC = bytes.fromhex('525400170023')
BIRINCIL = bytes((192, 0, 2, 10))
ILK = bytes((198, 51, 100, 17))
SON = bytes((198, 51, 100, 19))
YANLIS = bytes((198, 51, 100, 253))
ONBELLEK = b'\x05cache\x04test\x00'
BOZUK = b'\x05bozuk\x04test\x00'
SESSIZ = b'\x06sessiz\x04test\x00'


def bozuk_dns(soru):
    iyi = dns_a_yanit(soru, YANLIS, 30)
    cevap = len(soru)
    yield iyi[:1] + bytes((iyi[1] ^ 1,)) + iyi[2:], 53
    yield iyi[:2] + b'\x83\x80' + iyi[4:], 53
    yield iyi[:13] + b'X' + iyi[14:], 53
    yield iyi[:cevap] + struct.pack('!H', 0xc000 | cevap) + iyi[cevap+2:], 53
    yield iyi[:6] + b'\x00\x81' + iyi[8:], 53
    yield iyi[:-1], 53
    yield iyi, 54


def kos(w):
    disk, nvme, sata = imajlar(w, {})
    pcap = w / 'dns23.pcap'
    with (EthernetEs() as es, socket.socket(type=socket.SOCK_DGRAM) as birincil,
          socket.socket(type=socket.SOCK_DGRAM) as ikincil, socket.socket(type=socket.SOCK_DGRAM) as aktar):
        for soket in (birincil, ikincil, aktar):
            soket.bind(('127.0.0.1', 0))
            soket.settimeout(2)
        sunucular = {BIRINCIL: birincil, ES_IP: ikincil}
        aygit = ('-netdev', es.qemu_netdev(), '-device', f'e1000,id=ag0,netdev=n0,mac={MAC.hex(":")}',
                 '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        dur = threading.Event()
        sorgular = []
        hatalar = []

        def yanit(kaynak, sp, dp, yuk, istemci):
            sunucu = sunucular[kaynak]
            sunucu.sendto(yuk, istemci)
            yuk, adres = aktar.recvfrom(4096)
            assert adres == sunucu.getsockname()
            es.gonder(ethernet(MAC, ES_MAC, 2048, ipv4(kaynak, KONUK_IP, 17,
                               udp(kaynak, KONUK_IP, sp, dp, yuk))))

        def tel():
            try:
                while not dur.is_set():
                    try:
                        c = cerceve_oku(es.al(.1))
                    except TimeoutError:
                        continue
                    if c.kaynak != MAC:
                        continue
                    if (c.kaynak_port, c.hedef_port) == (68, 67):
                        ham = dhcp_yanit(c, ES_IP, ES_MAC, KONUK_IP, 120, (BIRINCIL, ES_IP))
                        if ham:
                            es.gonder(ham)
                    elif c.tur == 2054 and c.yuk[6:8] == b'\x00\x01' and c.yuk[24:28] in (BIRINCIL, ES_IP):
                        ip = c.yuk[24:28]
                        es.gonder(ethernet(MAC, ES_MAC, 2054, arp(2, ES_MAC, ip, MAC, KONUK_IP)))
                    elif c.hedef_port == 53:
                        sunucu = sunucular[c.ip_hedef]
                        aktar.sendto(c.yuk[8:], sunucu.getsockname())
                        soru, istemci = sunucu.recvfrom(4096)
                        assert istemci == aktar.getsockname() and soru == c.yuk[8:]
                        ad = soru[12:-4]
                        sorgular.append((ad, c.ip_hedef, time.monotonic()))
                        if ad == ONBELLEK:
                            ilk = sum(v[0] == ad for v in sorgular) == 1
                            yanit(c.ip_hedef, 53, c.kaynak_port, dns_a_yanit(soru, ILK if ilk else SON, 4 if ilk else 0), istemci)
                        elif ad == BOZUK and c.ip_hedef == BIRINCIL:
                            for yuk, port in bozuk_dns(soru):
                                yanit(c.ip_hedef, port, c.kaynak_port, yuk, istemci)
                        elif ad == BOZUK:
                            yanit(c.ip_hedef, 53, c.kaynak_port, dns_a_yanit(soru, SON, 5), istemci)
                        else:
                            assert ad == SESSIZ, (ad, c.ip_hedef)
            except Exception as exc:
                hatalar.append(exc)

        isci = threading.Thread(target=tel)
        isci.start()
        try:
            with boot(w, disk[0], nvme, sata, ag_aygitlari=aygit) as (q, p, seri):
                c = SurecConsole(w, q, p, seri)
                wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=12)
                c.run('cozumle Cache.TEST.', b'198.51.100.17\n')
                bitis = c.sayi('ag_dns_on_son')
                assert 0 < bitis and c.sayi('ag_dns_ttl') == 4
                c.run('cozumle cache.test', b'198.51.100.17\n')
                assert [(a, ip) for a, ip, _ in sorgular] == [(ONBELLEK, BIRINCIL)], sorgular

                def konuk_saati():
                    deger = []
                    def oku(b):
                        assert b.startswith(b'AG SAAT ms '), b
                        deger.append(int(b.split()[-1]))
                    c.run('ag saat', oku)
                    return deger[0]

                wait_for(p, lambda: konuk_saati() >= bitis, seconds=8)
                c.run('cozumle cache.test', b'198.51.100.19\n')
                c.run('cozumle cache.test', b'198.51.100.19\n')
                assert len(sorgular) == 3 and c.sayi('ag_dns_ttl') == 0, sorgular
                c.run('cozumle bozuk.test', b'198.51.100.19\n')
                def onbellek_oku(yanit):
                    assert re.fullmatch(rb'DNS ONBELLEK 198\.51\.100\.19 [1-5]\n', yanit), yanit
                c.run('ag dns', onbellek_oku)
                c.run('ag dns temizle', b'DNS ONBELLEK BOS\n')
                c.run('ag dns', b'DNS ONBELLEK BOS\n')
                assert c.sayi('ag_dns_on_son') == 0
                c.run('ag dns bozuk.test', b'198.51.100.19\n')
                bas = time.monotonic()
                c.run('cozumle sessiz.test', b'HATA DNS zaman asimi\n')
                gecen = time.monotonic() - bas
                assert .9 <= gecen <= 12, gecen
                assert struct.unpack('<i',c.mem(c.symbols['ag_dns_port'],4))[0] == 0 and not hatalar, hatalar
                c.shutdown()
        finally:
            dur.set()
            isci.join()
        beklenen = [(ONBELLEK, BIRINCIL)] * 3 + [(BOZUK, BIRINCIL), (BOZUK, ES_IP)] * 2 + [
            (SESSIZ, BIRINCIL), (SESSIZ, ES_IP), (SESSIZ, ES_IP)]
        assert [(a, ip) for a, ip, _ in sorgular] == beklenen, sorgular
        with pcap.open('rb') as f:
            paketler = list(pcap_kayitlari(f))
        assert [(v.yuk[20:-4], v.ip_hedef) for v in paketler if v.hedef_port == 53] == beklenen
        assert sum(v.kaynak == ES_MAC and v.kaynak_port in (53, 54) for v in paketler) == 19
        print(f'DNS23 OK TTL 4→0, 7 bozuk yanıt, sessiz eşte 3 sorgu {gecen:.3f}s, pcap={len(paketler)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    kos(parser.parse_args().dizin.resolve())
