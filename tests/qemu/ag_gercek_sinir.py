"""IPv4 yeniden birleştirme sınırları ve tohumlu olumsuz Ethernet korpusu."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import random
import struct
import time

from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs, ethernet, ipv4, parcalara_ayir, saglama, udp
from ag_parca_kahin import birlestir
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku
from surec_imaj import imajlar
from surec_kahin import SurecConsole

MAC = bytes.fromhex('525400170002')
SINIR = 12288
TOHUM = 23014


def kova():
    rng = random.Random(TOHUM)
    for i in range(128):
        veri = bytearray(udp(ES_IP, KONUK_IP, 17777, 9000, rng.randbytes(36 + rng.randrange(30))))
        tur = i % 8
        if tur == 4:
            struct.pack_into('!H', veri, 4, len(veri) + 1)
        if tur == 5:
            veri[6] ^= 128
            if veri[6:8] == b'\0\0':
                veri[6] = 1
        alan = 0x6000 if tur == 6 else 0x8000 if tur == 7 else 0
        paket = bytearray(ipv4(ES_IP, KONUK_IP, 17, veri, kimlik=500+i, parca=alan))
        if tur == 0:
            paket[0] = 0x65
        if tur == 1:
            paket[0] = 0x40 + rng.randrange(5)
        if tur == 2:
            struct.pack_into('!H', paket, 2, len(paket)+1)
        if tur in (0, 1, 2):
            paket[10:12] = b'\0\0'
            struct.pack_into('!H', paket, 10, saglama(paket[:20]))
        if tur == 3:
            paket[10] ^= 1
        yield ethernet(MAC, ES_MAC, 2048, paket)


def ham_kayitlar(pcap):
    with pcap.open('rb') as f:
        bas = f.read(24)
        sira = {b'\xd4\xc3\xb2\xa1': '<', b'\xa1\xb2\xc3\xd4': '>',
                b'\x4d\x3c\xb2\xa1': '<', b'\xa1\xb2\x3c\x4d': '>'}[bas[:4]]
        while baslik := f.read(16):
            _, _, boy, asil = struct.unpack(sira+'4I', baslik)
            assert 14 <= boy == asil <= 1518, (boy, asil)
            b = f.read(boy)
            assert len(b) == boy
            yield b


def kos(w):
    disk, nvme, sata = imajlar(w, {})
    pcap = w / 'parca-sinir.pcap'
    yuk = bytes((i*73+i//251)&255 for i in range(SINIR-8))
    korpus = list(kova())
    with EthernetEs() as es:
        aygit = ('-netdev', es.qemu_netdev(), '-device', f'e1000,id=ag0,netdev=n0,mac={MAC.hex(":")}',
                 '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with boot(w, disk[0], nvme, sata, ag_aygitlari=aygit) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            c.run('ag ayarla 192.0.2.2/24 192.0.2.1', b'AG AYAR OK\n')
            c.run('ag yanki', b'UDP yanki 9000\n')
            bitis = time.monotonic()+5
            while True:
                kalan = bitis-time.monotonic()
                assert kalan>0, 'Konuk ARP duyurusu eksik'
                duyuru = cerceve_oku(es.al(kalan))
                if duyuru.tur == 2054 and duyuru.kaynak == MAC and duyuru.yuk[24:28] == KONUK_IP:
                    break
            alinan = c.sayi('ag_rx_sayi')

            def al(ham):
                nonlocal alinan
                es.gonder(ham)
                alinan += 1
                wait_for(p, lambda: c.sayi('ag_rx_sayi') >= alinan, seconds=3)

            def parcala(kim, veri):
                return parcalara_ayir(ES_IP, KONUK_IP, 17, udp(ES_IP, KONUK_IP, 17777, 9000, veri), 1500, kim)

            def sinir_yankisi(kim):
                parcalar = parcala(kim, yuk)
                assert len(parcalar) == 9
                for i in (8, 2, 0, 4, 1, 5, 7, 3, 6):
                    al(ethernet(MAC, ES_MAC, 2048, parcalar[i]))
                cevap = []
                son = time.monotonic()+4
                while len(cevap) < 9:
                    kalan = son-time.monotonic()
                    assert kalan>0, '12 KiB UDP yanıtsız'
                    f = cerceve_oku(es.al(kalan))
                    if f.kaynak == MAC and f.protokol == 17 and f.ip_hedef == ES_IP:
                        assert f.devami or f.parca_ofseti>0, ('bozuk datagram yanıtlandı', f.kimlik)
                        cevap.append(f)
                assert birlestir(cevap, KONUK_IP, ES_IP) == udp(KONUK_IP, ES_IP, 9000, 17777, yuk)

            sinir_yankisi(401)
            bos, heap = c.bos_cerceve(), c.heap()
            def aktif():
                return struct.unpack('<i', c.mem(c.symbols['ag_parca_aktif'], 4))[0]

            sayac = c.sayi('ag_parca_atilan')
            al(ethernet(MAC, ES_MAC, 2048, parcala(402, yuk+b'X')[-1]))
            al(ethernet(MAC, ES_MAC, 2048, ipv4(ES_IP, KONUK_IP, 17, bytes(15), kimlik=403, parca=8192)))
            assert c.sayi('ag_parca_atilan') == sayac+2 and aktif() == 0
            for kim in range(404, 409):
                al(ethernet(MAC, ES_MAC, 2048, parcala(kim, yuk)[0]))
            assert aktif() == 4 and c.sayi('ag_parca_atilan') == sayac+3
            wait_for(p, lambda: aktif() == 0, seconds=6)
            assert c.sayi('ag_parca_atilan') == sayac+7 and c.sayi('ag_parca_birlesen') == 1
            for ham in korpus:
                al(ham)
            sinir_yankisi(409)
            assert (c.bos_cerceve(), c.heap()) == (bos, heap)
            assert c.sayi('ag_parca_birlesen') == 2
            c.shutdown()
        ham = list(ham_kayitlar(pcap))
        tel = Counter(ham)
        assert all(tel[v] == 1 for v in korpus)
        udp_teli = [cerceve_oku(b) for b in ham if b[6:12] == MAC and b[12:14] == b'\x08\x00'
                   and b[23] == 17 and b[30:34] == ES_IP]
        assert len(udp_teli) == 18, ('bozuk datagram yanıtlandı', len(udp_teli))
        for kim in {v.kimlik for v in udp_teli}:
            akis = birlestir([v for v in udp_teli if v.kimlik == kim], KONUK_IP, ES_IP)
            assert hashlib.sha256(akis[8:]).digest() == hashlib.sha256(yuk).digest()
        print(f'AG23 SINIR OK 12288 B, dört yuva, 128 bozuk çerçeve, tohum={TOHUM}, SHA256={hashlib.sha256(yuk).hexdigest()}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    kos(parser.parse_args().dizin.resolve())
