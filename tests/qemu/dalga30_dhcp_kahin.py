"""İki KEMGU konuğunda kiralama ve bağımsız Python istemcisi."""
from pathlib import Path
import json
import os
import shutil
import struct
import subprocess
import sys

from ag_es import EthernetEs, dhcp_secenekleri, ethernet, ipv4, udp
from ag_iki_konuk import hat, hazir, pc
from calisma_dizini import calisma_dizini
from dalga12_kahin import wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar

SUNUCU = bytes((192, 0, 2, 1))
KIRA = bytes((192, 0, 2, 40))
MAC = '52:54:00:30:01:01'
ES = bytes.fromhex('025159300102')
YAYIN = bytes([255]) * 4


def ayarla(c):
    c.run('ag ayarla 192.0.2.1/24 0.0.0.0', b'AG AYAR OK\n')
    c.run('ag dhcp sunucu 192.0.2.1 8', b'HATA ag dhcp sunucu <ilk-ip> <4-86400 saniye>\n')
    c.run('ag dhcp sunucu 192.0.2.40 8', b'DHCP SUNUCU HAZIR\n')


def tel(yol):
    with yol.open('rb') as f:
        return [(p, dhcp_secenekleri(p.yuk[8:])) for p in pcap_kayitlari(f)
                if p.kaynak_port in (67, 68) and p.hedef_port in (67, 68)]


def iki_konuk(kok):
    a, b = (hazir(kok, ad) for ad in ('a', 'b'))
    disk_a, disk_b = imajlar(a, {}), imajlar(b, {})
    with calisma_dizini(prefix='d30-dhcp-') as tmp:
        sok = Path(tmp) / 'ether'
        with pc(a, disk_a, hat(sok, True), MAC) as c:
            ayarla(c)
            with pc(b, disk_b, hat(sok, False), '52:54:00:30:01:02') as d:
                def kira_durumu():
                    return int.from_bytes(d.mem(d.sayi('ag_l5'), 4), 'little')

                wait_for(d.p, lambda: kira_durumu() == 3, seconds=20)
                d.run('ag durum', b'DHCP 3 ip 192.0.2.40 dns 0.0.0.0 ntp 0.0.0.0\nAG DURUM bagli\n')
                # QMP üzerinden durum 4 gözden kaçabilir. Tel, yenileme ve ACK'yi tutar.
                def yenileme_goruldu():
                    try:
                        return any(p.kaynak_port == 68 and p.ip_kaynak == KIRA and p.ip_hedef == SUNUCU
                                   for p, _ in tel(b / 'ag.pcap'))
                    except (struct.error, ValueError):
                        # Kâhin QEMU son kaydı yazarken pcap'i açmış olabilir.
                        return False

                wait_for(d.p, yenileme_goruldu, seconds=20)
                wait_for(d.p, lambda: kira_durumu() == 3, seconds=10)
    paket = tel(b / 'ag.pcap')
    cevap = [(p, o) for p, o in paket if p.kaynak_port == 67]
    turler = [o[53][0] for _, o in cevap[:3]]
    assert turler == [2, 5, 5], turler
    assert all(p.yuk[24:28] == KIRA and o[51] == struct.pack('!I', 8) for p, o in cevap)
    assert cevap[2][0].ip_hedef == KIRA


def python_es(kok):
    w = hazir(kok, 'python')
    disk = imajlar(w, {})
    with EthernetEs(dizin=w) as es, pc(w, disk, es.qemu_netdev(), MAC) as c:
        ayarla(c)
        def gonder(xid, secenek):
            bas = bytearray(240)
            bas[:3] = b'\x01\x01\x06'
            struct.pack_into('!I', bas, 4, xid)
            bas[28:34] = ES
            bas[236:240] = bytes.fromhex('63825363')
            datagram = udp(bytes(4), YAYIN, 68, 67, bas + secenek)
            es.gonder(ethernet(bytes([255]) * 6, ES, 0x0800, ipv4(bytes(4), YAYIN, 17, datagram)))

        def yanit(xid, tur):
            while True:
                p = cerceve_oku(es.al(5))
                if p.kaynak_port == 67 and p.yuk[12:16] == struct.pack('!I', xid):
                    sec = dhcp_secenekleri(p.yuk[8:])
                    assert sec[53] == bytes([tur]), sec
                    assert sec[54] == SUNUCU and p.ip_hedef == YAYIN
                    assert p.yuk[24:28] == (KIRA if tur != 6 else bytes(4))
                    return sec

        gonder(123, b'\x35\x01\x01\xff')
        assert yanit(123, 2)[1] == bytes((255, 255, 255, 0))
        gonder(124, b'\x35\x01\x03\x36\x04' + SUNUCU + b'\x32\x04' + bytes((192, 0, 2, 41)) + b'\xff')
        yanit(124, 6)
        gonder(125, b'\x35\x01\x03\x36\x04' + SUNUCU + b'\x32\x04' + KIRA + b'\xff')
        yanit(125, 5)


def dnsmasq_es(kok):
    # TAP ve dnsmasq yalnız çağıranın açtığı ağ ad alanında yaşar.
    if not shutil.which('dnsmasq') or not shutil.which('ip') or not Path('/dev/net/tun').exists():
        print('dnsmasq/TAP bulunamadı, Python eşi kullanıldı', flush=True)
        return
    arayuzler = json.loads(subprocess.check_output(['ip', '-j', 'link', 'show']))
    if [x['ifname'] for x in arayuzler] != ['lo']:
        print('dnsmasq için ayrı ağ ad alanı gerekli, Python eşi kullanıldı', flush=True)
        return
    tap = f'd30d{os.getpid()}'
    olustur = subprocess.run(['ip', 'tuntap', 'add', 'dev', tap, 'mode', 'tap'], capture_output=True)
    if olustur.returncode:
        print(f'TAP açılamadı, Python eşi kullanıldı: {olustur.stderr.decode().strip()}', flush=True)
        return
    try:
        w = hazir(kok, 'dnsmasq')
        disk = imajlar(w, {})
        subprocess.run(['ip', 'addr', 'add', '192.0.2.1/24', 'dev', tap], check=True)
        subprocess.run(['ip', 'link', 'set', tap, 'up'], check=True)
        lease = w / 'kiralar'
        with (w / 'dnsmasq.log').open('wb') as log, subprocess.Popen([
            'dnsmasq', '--no-daemon', '--conf-file=/dev/null', '--port=0', '--user=root', '--group=root',
            '--interface=' + tap, '--except-interface=lo', '--bind-interfaces',
            '--dhcp-range=192.0.2.40,192.0.2.55,255.255.255.0,2m', '--dhcp-host=' + MAC + ',192.0.2.40',
            '--dhcp-leasefile=' + str(lease), '--pid-file=' + str(w / 'dnsmasq.pid'),
        ], stdout=log, stderr=log) as sunucu:
            try:
                wait_for(sunucu, lease.exists, seconds=10)
                with pc(w, disk, f'tap,id=n0,ifname={tap},script=no,downscript=no', MAC) as c:
                    wait_for(c.p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=20)
                    wait_for(sunucu, lambda: '192.0.2.40' in lease.read_text(encoding='ascii'), seconds=5)
            finally:
                sunucu.terminate()
                sunucu.wait(timeout=10)
        paket = tel(w / 'ag.pcap')
        grup = [(o[53][0], p.yuk[24:28], o.get(1)) for p, o in paket if p.kaynak_port == 67]
        assert grup[:2] == [(2, KIRA, bytes((255, 255, 255, 0))), (5, KIRA, bytes((255, 255, 255, 0)))], grup
        print('Yerel dnsmasq ile OFFER ve ACK alanları eşleşti', flush=True)
    finally:
        subprocess.run(['ip', 'link', 'del', tap], check=True)


if __name__ == '__main__':
    kok = Path(sys.argv[1]).resolve()
    iki_konuk(kok)
    python_es(kok)
    if os.environ.get("DALGA30_DNSMASQ") == "1":
        dnsmasq_es(kok)
    print('DHCP DORA, yenileme ve bağımsız Python istemcisi doğrulandı')
