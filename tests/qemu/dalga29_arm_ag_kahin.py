"""ARM bağlantı tablosunu yerel Ethernet eşi ve pcap ile doğrular."""
from pathlib import Path
from queue import Empty, Queue
import subprocess
from threading import Event, Thread

from ag_arm_derle import derle
from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs, ethernet, ipv4, tcp_paket, udp
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from dalga28_arm_izleme_kahin import MAC, kos as izleme
from pcap_oku import cerceve_oku, pcap_kayitlari
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat

UDP = b'UDP 0.0.0.0:9000 0.0.0.0:0 durum 1\nTX RX kuyruk 0 0\n'
TCP = b'TCP 0.0.0.0:9001 0.0.0.0:0 durum 1\nTX RX kuyruk 0 0\n'
YUK = 'merhaba ARM\n'.encode()


def yolla(es, protokol, yuk):
    es.gonder(ethernet(MAC, ES_MAC, 2048, ipv4(ES_IP, KONUK_IP, protokol, yuk)))


def tcp(es, seq, ack, bayrak, yuk=b''):
    yolla(es, 6, tcp_paket(ES_IP, KONUK_IP, 40001, 9001, seq, ack, bayrak, yuk=yuk))


def paket(kuyruk, kosul):
    for _ in range(10):
        try:
            p = kuyruk.get(timeout=2)
        except Empty as e:
            raise AssertionError('ARM TCP/UDP eşinden beklenen çerçeve gelmedi') from e
        if kosul(p):
            return p
    raise AssertionError('ARM TCP/UDP eşinden beklenen çerçeve gelmedi')


def baglantilar(w, cekirdek):
    w.mkdir()
    fat, disk, seri, pcap = (w / ad for ad in ('fat.img', 'disk.img', 'seri', 'tel.pcap'))
    dosyali_fat(fat, {})
    gpt(disk, [(fat, 0, DATA)])
    dur = Event()
    kuyruk = Queue()
    hatalar = []
    with EthernetEs(dizin=w) as es, seri.open('wb') as f:
        def tel():
            try:
                while not dur.is_set():
                    try:
                        ham = es.al(.05)
                    except TimeoutError:
                        continue
                    p = cerceve_oku(ham)
                    if p.kaynak_port in (9000, 9001):
                        kuyruk.put(p)
                    elif cevap := es.yanit(ham):
                        es.gonder(cevap)
            except Exception as e:
                hatalar.append(e)

        argv = komut(['-display', 'none', '-monitor', 'none', '-kernel', str(cekirdek), '-serial', 'stdio',
                      '-global', 'virtio-mmio.force-legacy=false',
                      '-drive', f'file={disk},format=raw,if=none,id=d0',
                      '-device', 'virtio-blk-device,drive=d0', '-netdev', es.qemu_netdev(),
                      '-device', 'virtio-net-device,netdev=n0,mac=52:54:00:12:34:56',
                      '-object', f'filter-dump,id=tel,netdev=n0,file={pcap}'])
        with qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
            t = Thread(target=tel)
            t.start()
            try:
                c = ArmKabuk(seri, p)
                c.bekle(ISTEM)
                c.komut('ag baglantilar', b'')
                c.komut('ag yanki', b'UDP yanki 9000\n')
                c.komut('ag tcp dinle', b'TCP dinle 9001\n')
                c.komut('ag baglantilar', UDP + TCP)
                yolla(es, 17, udp(ES_IP, KONUK_IP, 40002, 9002, YUK))
                yolla(es, 17, udp(ES_IP, KONUK_IP, 40000, 9000, YUK))
                u = paket(kuyruk, lambda x: x.protokol == 17)
                assert (u.hedef_port, u.yuk[8:]) == (40000, YUK), u
                tcp(es, 1000, 0, 2)
                syn = paket(kuyruk, lambda x: x.protokol == 6 and x.bayrak == 18)
                ack = (syn.sira + 1) & 0xffffffff
                tcp(es, 1001, ack, 16)
                tcp(es, 1001, ack, 24, YUK)
                yanit = paket(kuyruk, lambda x: x.protokol == 6 and len(x.yuk) > (x.yuk[12] >> 4) * 4)
                assert yanit.yuk[(yanit.yuk[12] >> 4) * 4:] == YUK, yanit
                tcp(es, 1001 + len(YUK), (yanit.sira + len(YUK)) & 0xffffffff, 16)
                aktif = c.komut('ag baglantilar')
                assert aktif.startswith(b'TCP 192.0.2.2:9001 192.0.2.1:40001 durum 4\n'), aktif
                assert aktif.endswith(UDP + TCP), aktif
                tcp(es, 1001 + len(YUK), (yanit.sira + len(YUK)) & 0xffffffff, 20)
                # Seri komut, sanal ağ kartı RST çerçevesini işlemeden tamamlanabilir.
                bekle('ARM TCP RST sonrası dinleyiciler', lambda: c.komut('ag baglantilar'),
                      lambda cikti: cikti == UDP + TCP, sure=2, surec=p)
            finally:
                dur.set()
                t.join()
    assert not hatalar, hatalar
    with pcap.open('rb') as f:
        paketler = list(pcap_kayitlari(f))
    udp_cikis = [x.hedef_port for x in paketler if x.protokol == 17 and x.kaynak_port == 9000]
    assert udp_cikis == [40000], udp_cikis
    print('ARM ag baglantilar: TCP durum geçişleri, UDP dinleme, kapalı port ve pcap eşit', flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='d29-arm-ag-') as td:
        w = Path(td)
        hatalar = []
        for ad in ('kemgu', 'codegen'):
            try:
                elf = derle(w / ad, Path('build') / ad, Path('build/kem_os_comb.kem'))
                baglantilar(w / (ad + '-bag'), elf)
                izleme(w / (ad + '-izleme'), elf)
            except AssertionError as e:
                print(f'{ad} AssertionError: {e}', flush=True)
                hatalar.append(e)
        assert not hatalar, hatalar
