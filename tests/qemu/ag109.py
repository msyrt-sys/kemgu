"""QMP bağlantı kaybını, konuğun gönderdiği gerçek paketlerle eşzamanla."""
import argparse
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event

from ag_es import ES_IP, ES_MAC, KONUK_IP, dhcp_yanit, dhcp_secenekleri
from ag_http_ham_es import ham_depo
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, tik_bekle
from dalga12_kahin import boot
from dalga12_fat import Fat
from dalga35_arm_omur_kahin import canli
from dalga42_saglam_kahin import bolge_kullanimi
from dalga43_arm import veri_fat
from dalga43_surec import cekirdek_derle, CEKIRDEK
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from smp_kahin import bellek, sayac, semboller
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole

MAC = '52:54:00:17:01:09'
IMG = Path('build/kem_os.img').resolve()
PING = 'ping 192.0.2.1 1 0 1000'


def bag(q, acik):
    q.call('set_link', {'name': 'nic', 'up': acik})


class Tel:
    def __init__(self):
        self.evre = 'ilk'
        self.dur = Event()
        self.devam = Event()
        self.kira = self.ping = 0

    def tut(self, evre):
        if self.evre == evre:
            self.devam.clear()
            self.dur.set()
            assert self.devam.wait(20), evre
            return True
        return False

    def paket(self, hat, p, oturum):
        if p.protokol == 17 and p.hedef_port == 67:
            tur = dhcp_secenekleri(p.yuk[8:])[53]
            if tur == b'\x03':
                if self.tut('yenile' if p.ip_kaynak == KONUK_IP else 'ilk'):
                    return True
                self.kira += 1
            yanit = dhcp_yanit(p, ES_IP, ES_MAC, KONUK_IP, kira=6 if self.kira < 3 else 120)
            assert yanit
            hat.gonder(yanit)
            return True
        if p.protokol == 1 and p.icmp_tur == 8:
            self.ping += 1
        if p.protokol == 6 and p.hedef_port == 8016 and oturum:
            if p.yuk[4*(p.yuk[12] >> 4):].startswith(b'GET '):
                self.tut('tcp')
            if oturum.yanit and 16384 < p.onay-oturum.bas < len(oturum.yanit):
                self.tut('govde')
        return False

    def kes(self, q, kayip_bekle, gorev=None):
        def hazir():
            if gorev is not None and gorev.done():
                raise AssertionError(('Kesinti noktasına ulaşılmadı', gorev.result()))
            return self.dur.is_set()
        try:
            bekle('Tel '+self.evre, hazir, sure=18)
            self.evre = None
            self.dur.clear()
            bag(q, False)
        finally:
            self.devam.set()
        kayip_bekle()
        bag(q, True)


def dene(t, q, komut, kaynak, arm, boy, adet, kayip_bekle):
    def hazir():
        bekle('Otomatik DHCP', lambda: komut('ag durum'),
              lambda v: b'DHCP 3 ip 192.0.2.2 dns 192.0.2.1' in v, sure=20)

    def ping():
        once = t.ping
        veri = komut(PING)
        assert b'PING alinan 1 / 1' in veri and t.ping > once, veri

    with ThreadPoolExecutor(1) as havuz:
        # ARM seri kabuğunda istemciyi yalnız bir kez, hat hâlâ kapalıyken aç.
        konum = arm.konum if arm else None
        ilk = havuz.submit(komut, 'ag dhcp istemci') if arm else None
        if arm:
            # Hat kapalıyken kira OLMAMALI. Komutun UART yankısını gör.
            bekle('DHCP komut yankısı', arm.seri.read_bytes,
                  lambda b: b'ag dhcp istemci' in b[konum:], surec=arm.surec, bildirim=arm.seri)
        assert t.kira == 0
        bag(q, True)
        t.kes(q, kayip_bekle, ilk)
        if arm:
            assert b'DHCP IP 192.0.2.2' in ilk.result()
        hazir()
        ping()
        t.evre = 'yenile'
        t.kes(q, kayip_bekle)
        hazir()
        ping()
        print('Açılış, DHCP isteği ve kira yenileme geçti', flush=True)
        for evre in ('tcp', 'govde'):
            t.evre = evre
            sonuc = havuz.submit(komut, f'indir http://192.0.2.1:8016/veri.bin /ev/{evre}.bin')
            t.kes(q, kayip_bekle, sonuc)
            v = sonuc.result()
            assert any(k in v for k in (b'indir tamam', b'indir hata', b'indir:', b'HATA indir')), v
            if b'indir tamam' in v:
                assert f'indir tamam {boy}\n'.encode() in v
            print(evre, v[-220:], flush=True)
            hazir()
            ping()
    # Kesintilerden sonra yeni TCP akımıyla tamamını aktar, diski kapanınca oku.
    v = komut('indir http://192.0.2.1:8016/veri.bin /ev/son.bin')
    assert f'indir tamam {boy}\n'.encode() in v, v
    once = kaynak()
    for tur in range(1, adet+1):
        n = t.kira
        bag(q, False)
        bekle('Eski kira bırakıldı', lambda: komut('ag durum'),
              lambda v: b'DHCP 0 ip 0.0.0.0' in v, sure=6)
        bag(q, True)
        hazir()
        assert t.kira > n, tur
        ping()
        if tur % 10 == 0 or tur == adet:
            son = kaynak()
            print('Tur', tur, 'kira', t.kira, 'ping', t.ping, 'kaynak', son, flush=True)
            if tur == 10 < adet and once[0] == son[0] and 0 < son[1]-once[1] <= 64:
                once = son   # Zamanlamaya bağlı tek küçük ayrım. Kalan turlarda büyüme olamaz.
            assert once == son, (once, son)


def sanal(w, model, arm, adet, img=IMG):
    mac = bytes.fromhex(MAC.replace(':', ''))
    depo = w/'depo'
    depo.mkdir()
    # ARM kabuk indir komutunun başlık dahil akış sınırı 65536 bayt.
    veri = bytes(range(256))*(240 if arm else 4096)
    for ad in ('paketler.txt', 'hesapla.elf', 'veri.bin'):
        (depo/ad).write_bytes(veri if ad == 'veri.bin' else b'')
    t = Tel()
    with ham_depo(depo, mac, gozle=t.paket) as (hat, istek):
        ag = ('-netdev', hat.qemu_netdev(), '-device', model+',id=nic,netdev=n0,mac='+MAC)
        if arm:
            sim = semboller(img.with_suffix('.elf'))
            elf = w/'merhaba.elf'
            derle('build/codegen', Path('test/kullanici/merhaba.kem'), elf, arm=True)
            ek = ('-machine', 'highmem=off') if model == 'e1000e' else ()
            with kabuk_ac(w/'vm', img, ag=ag, ek=ek, dosyalar={'bin': {elf.name: elf.read_bytes()}},
                          acilista=lambda q: bag(q, False)) as (c, q, _):
                ad = 'e1000e' if model == 'e1000e' else 'virtio-net-mmio'
                c.komut('ag arayuzler', (ad+' MAC '+MAC+'\n').encode())
                c.komut('baslat merhaba')
                c.komut('sonuc', b'1\n')

                def kaynak():
                    sk = sayac(q, w, sim['sk_alan'])
                    assert sk and not any(bellek(q, w, sk, 32*1024)[::1024])
                    bos = sayac(q, w, sim['ael_bos'])
                    assert bos == 3584 and not sayac(q, w, sim['ael_dolu'])
                    # Geçici bölge 64 KiB adımlarla büyür. Yalnız kabuğun
                    # doğal tahliyesinden hemen sonraki iş dağıtımını ölç.
                    alan = sim['kem_tah_aktif_R']

                    def oku(a, n):
                        return bellek(q, w, a, n)

                    # Boşta AP bekleme aralığı çok kısadır. İki ardışık
                    # istemde aynı yeni bölgeyi görmeden örnek alma.
                    ilk = sayac(q, w, alan)
                    assert ilk
                    for _ in range(32):
                        for _ in range(20):
                            c.komut('ag durum')
                        yeni = sayac(q, w, alan)
                        if not yeni or yeni == ilk:
                            continue
                        c.komut('ag durum')
                        q.call('stop')
                        try:
                            if sayac(q, w, alan) == yeni:
                                return (bos, canli(q, w, sim),
                                        bolge_kullanimi(oku, sim['kem_global_bolge']))
                        finally:
                            q.call('cont')
                    raise AssertionError('ARM kabuk bölgesi tahliye edilmedi')

                def kayip_bekle():
                    # ARM kayıp aralığını 100 Hz konuk saatinde ölç.
                    def tik():
                        return sayac(q, w, sim['kem_tik'])
                    tik_bekle(tik, 35, ad='ARM hat kesintisi', sure=15, aralik=.01, surec=c.surec)

                dene(t, q, lambda cmd: c.komut(cmd, sure=60), kaynak, c, len(veri), adet, kayip_bekle)
            fat = veri_fat(w/'vm/disk.img')
        else:
            cekirdek_derle(w, 'build/codegen', CEKIRDEK)
            program = {}
            for ad in ('ping', 'indir'):
                elf = w/(ad+'.elf')
                derle('build/codegen', Path('test/kullanici')/(ad+'.kem'), elf)
                program[elf.name] = elf.read_bytes()
            usb, nvme, sata = imajlar(w, program)
            with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                      ag_aygitlari=ag, smp=1, qemu_ek=('-S',)) as (q, p, ser):
                bag(q, False)
                q.call('cont')
                c = SurecConsole(w, q, p, ser)
                with ser.open('rb') as f:
                    f.seek(0, 2)
                    s = SeriAkis(p, f)

                    def kaynak():
                        v = seri_komut(s, 'sistem durum')
                        assert b'KAYNAK surec fd soket 0 0 0' in v, v
                        # kem_bump serbest havuzu da içerir. Canlı baytlardan
                        # durum komutunun geçici bölgesini çıkar.
                        satir, = re.findall(rb'^CANLI heap tur (\d+) (\d+)$', v, re.M)
                        heap, gecici = map(int, satir)
                        assert 0 < gecici < heap
                        return c.bos_cerceve(), heap-gecici

                    def kayip_bekle():
                        # ag_son_link = link + 1. Sıfır henüz okunmadı demektir.
                        bekle('PCI taşıyıcı kaybı', lambda: sayac(q, w, c.symbols['ag_son_link'], 4),
                              lambda n: n == 1, surec=p)

                    dene(t, q, lambda cmd: seri_komut(s, cmd), kaynak, None, len(veri), adet, kayip_bekle)
                    seri_komut(s, 'sync')
            fat = Fat(usb[1].read())
        assert istek.count('/veri.bin') >= 2, istek
        fat.verify_info()
        assert fat.get('/son.bin') == veri
    print(model, 'dosya birebir', len(veri), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mimari', choices=('aarch64', 'x86_64'))
    p.add_argument('--adet', type=int, default=100)
    p.add_argument('--model')
    a = p.parse_args()
    arm = a.mimari == 'aarch64'
    for model in [a.model] if a.model else ['e1000e', 'virtio-net-device' if arm else 'virtio-net-pci']:
        with TemporaryDirectory(dir='build', prefix='a109-') as td:
            print(a.mimari, model, flush=True)
            sanal(Path(td).resolve(), model, arm, a.adet)
