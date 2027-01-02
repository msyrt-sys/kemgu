"""Gerçek x86 çekirdeği: çoklu yayın süzgeçleri ve USB Ethernet'in aktarım hatasından dönmesi."""
import argparse
from pathlib import Path
import sys
from threading import Thread
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ag_es import ES_IP, ES_MAC, EthernetEs, ethernet, ipv4, yankilama
from bekle import bekle
from dalga12_kahin import boot
from dalga29_ipv6_kahin import icmp6_frame, komsu_grubu, yerel
from pcap_oku import cerceve_oku
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from usbredir310 import BILDIRIM, CIKIS, GIRIS, IOERROR, KONUK, MAC, STALL, EcmAygit

ES6 = yerel(ES_MAC)


def sorgu(mac, coklu):
    """RFC 4861 komşu sorgusu. Bilinmeyen komşu yalnız çoklu yayınla aranır."""
    hedef = yerel(mac)
    govde = bytes((135, 0, 0, 0, 0, 0, 0, 0))+hedef+bytes((1, 1))+ES_MAC
    if not coklu:
        return icmp6_frame(mac, ES_MAC, ES6, hedef, 255, govde)
    grup = komsu_grubu(hedef)
    return icmp6_frame(b'\x33\x33'+grup[-4:], ES_MAC, ES6, grup, 255, govde)


def duyuru_mu(ham, mac):
    p = cerceve_oku(ham)
    return p.kaynak == mac and p.icmp_tur == 136 and p.yuk[8:24] == yerel(mac)


def komsu_sina(ad, gonder, say, surec):
    for coklu in (False, True):
        bas = say()

        def dene():
            gonder(coklu)
            time.sleep(.2)
            return say()-bas
        # Konuk ilk sorguda IPv6'yı yeni açıyor olabilir; her yoklama bir sorgu daha yollar.
        bekle(f'{ad} {"çoklu" if coklu else "tekil"} yayın komşu yanıtı', dene, lambda n: n > 0, sure=15, surec=surec)
    print(f'NIC310 {ad}: tekil ve çoklu yayın komşu sorgusu yanıtlandı', flush=True)


def kira(c, p):
    bekle('DHCP kiralı', lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') if c.sayi('ag_l5') else 0,
          lambda d: d == 3, sure=30, surec=p)


class Hat:
    """dgram ucunu dinler, DHCP/ARP/ping yanıtlar, gelen çerçeveleri saklar."""
    def __init__(self, w):
        self.es = EthernetEs(dizin=w)
        self.gelen = []
        self.dur = False
        self.is_ = Thread(target=self.don, daemon=True)

    def don(self):
        while not self.dur:
            try:
                ham = self.es.al(.05)
            except TimeoutError:
                continue
            self.gelen.append(ham)
            cevap = self.es.yanit(ham)
            if cevap:
                self.es.gonder(cevap)

    def __enter__(self):
        self.is_.start()
        return self

    def __exit__(self, *_):
        self.dur = True
        self.is_.join(3)
        self.es.__exit__()


def kart(w, model):
    mac = bytes.fromhex('525400170310')
    usb, nvme, sata = imajlar(w, {})
    with Hat(w) as hat:
        ag = ('-netdev', hat.es.qemu_netdev(), '-device', f'{model},netdev=n0,mac={mac.hex(":")}')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            kira(c, p)
            komsu_sina(model, lambda coklu: hat.es.gonder(sorgu(mac, coklu)),
                       lambda: sum(duyuru_mu(h, mac) for h in list(hat.gelen)), p)


def arm(w, imaj):
    from arm_ramfb_kahin import kabuk_ac
    mac = bytes.fromhex('525400170311')
    with Hat(w) as hat:
        ag = ('-netdev', hat.es.qemu_netdev(), '-device', f'e1000e,netdev=n0,mac={mac.hex(":")}')
        with kabuk_ac(w/'vm', imaj, ag=ag, ek=('-machine', 'highmem=off')) as (c, _, _):
            assert b'e1000e MAC '+mac.hex(':').encode() in c.komut('ag arayuzler')
            c.komut('ag ayarla 192.0.2.2/24 192.0.2.1')

            def gonder(coklu):
                # 82574L yolu yoklamalıdır: ağ komutu kuyruğu işler.
                hat.es.gonder(sorgu(mac, coklu))
                c.komut('ag adres')
            komsu_sina('ARM 82574L', gonder,
                       lambda: sum(duyuru_mu(h, mac) for h in list(hat.gelen)), c.surec)


def ping_mi(ham):
    p = cerceve_oku(ham)
    return p.kaynak == MAC and p.icmp_tur == 0 and p.tur == 2048


def usb(w, hub=False, ariza=True):
    usb_, nvme, sata = imajlar(w, {}, ic_acilis=hub)
    yol = w/'ur.sock'
    yol.unlink(missing_ok=True)
    a = EcmAygit(yol)
    a.start()
    port = '1.4' if hub else '4'
    ag = ('-nic', 'none', '-chardev', f'socket,id=ur,path={yol}', '-device', f'usb-redir,chardev=ur,id=ecm,bus=x.0,port={port}')
    with boot(w, usb_[0], nvme, sata, hub_derinligi=int(hub), acilis='nvme' if hub else 'usb', ag_aygitlari=ag) as (q, p, seri):
        c = SurecConsole(w, q, p, seri, disk='NVMe' if hub else 'USB')

        def saglam():
            assert a.hata is None and not a.bitti, a.hata
        kira(c, p)
        saglam()

        def ping():
            saglam()
            a.gonder(ethernet(MAC, ES_MAC, 2048, ipv4(ES_IP, KONUK, 1, yankilama(8, 310, 1, bytes(32)))))
            time.sleep(.1)
            return a.sayi(ping_mi)

        def yasiyor(ad):
            bas = a.sayi(ping_mi)
            bekle(ad, ping, lambda n: n > bas, sure=15, surec=p)
        yasiyor('arızasız yanıt')
        komsu_sina('CDC ECM', lambda coklu: a.gonder(sorgu(MAC, coklu)), lambda: a.sayi(lambda h: duyuru_mu(h, MAC)), p)
        if not ariza:
            return
        kesif = a.sayi(lambda h: cerceve_oku(h).hedef_port == 67)
        for durum, ad in ((STALL, 'STALL'), (IOERROR, 'aktarım hatası')):
            for uc, uc_adi in ((GIRIS, 'alma'), (CIKIS, 'gönderme'), (BILDIRIM, 'bildirim')):
                once = a.ariza_sayisi
                a.boz(uc, durum)
                bekle(f'{uc_adi} {ad} üretildi', lambda: (ping(), a.ariza_sayisi)[1], lambda n: n > once, sure=15, surec=p)
                yasiyor(f'{uc_adi} ucunda {ad} sonrası yanıt')
        # Kısa arıza adresi ve kirayı silmez: yeni DHCP alışverişi olmaz.
        assert a.sayi(lambda h: cerceve_oku(h).hedef_port == 67) == kesif
        # Kalıcı arıza: sınırlı deneme, sonra bağlantı düşer; kabuk yaşar.
        once = a.kurulum
        a.boz(GIRIS, STALL, 10**9)
        bekle('kalıcı arızada bağlantı düştü', lambda: (saglam(), c.sayi('be_bagli'))[1], lambda n: n == 0, sure=60, surec=p)
        time.sleep(3)
        assert a.kurulum-once <= 8, a.kurulum-once
        c.expected = c.output()
        c.run('ag durum', lambda s: None)
    saglam_son = a.hata
    assert saglam_son is None, saglam_son
    print('NIC310 CDC ECM', 'hub' if hub else 'kök', 'süzgeç', sorted(set(a.suzgecler)), 'kurulum', a.kurulum,
          'arıza', a.ariza_sayisi, flush=True)


if __name__ == '__main__':
    s = argparse.ArgumentParser()
    s.add_argument('dizin', type=Path)
    s.add_argument('is_', nargs='+', choices=('rtl8139', 'e1000', 'igb', 'ecm', 'usb', 'hub', 'arm'))
    o = s.parse_args()
    for i in o.is_:
        w = o.dizin.resolve()
        if i == 'arm':
            (w/'arm').mkdir(exist_ok=True)
            arm(w/'arm', Path('build/kem_os.img').resolve())
        elif i in ('ecm', 'usb', 'hub'):
            usb(w, i == 'hub', i != 'ecm')
        else:
            kart(w, i)
