"""ARM PL011 kabuğundaki ping ve indir için yerel ICMP, HTTP ve FAT kâhini."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import subprocess
import threading

from ag_arm_derle import derle
from ag_es import ES_IP, ES_MAC, EthernetEs, dns_a_yanit, ethernet, ipv4, udp
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_kabuk_parite import ArmKabuk, ISTEM
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from pcap_oku import cerceve_oku, pcap_kayitlari
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat

SABIT = bytes((i*11+i//23)&255 for i in range(8193))
PARCALI = bytes(range(255,-1,-1))*8


def dene(w, imaj):
    disk = w/'disk.img'
    bolum = w/'test.fat'
    dosyali_fat(bolum, {})
    gpt(disk, [(bolum,0,DATA)])
    lba = host_liste(disk)[0][1]
    seri = w/'seri'
    pcap = w/'tel.pcap'
    istekler = []

    class HTTP(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *args):
            pass

        def do_GET(self):
            istekler.append((self.path,self.headers['Host']))
            self.close_connection = True
            if self.path == '/yon':
                self.send_response(302)
                self.send_header('Location','/parcali')
                self.send_header('Content-Length','0')
            elif self.path == '/parcali':
                self.send_response(200)
                self.send_header('Transfer-Encoding','chunked')
            elif self.path == '/sabit':
                self.send_response(200)
                self.send_header('Content-Length',str(len(SABIT)))
            else:
                self.send_response(404)
                self.send_header('Content-Length','0')
            self.send_header('Connection','close')
            self.end_headers()
            if self.path == '/parcali':
                for parca in (PARCALI[:311], PARCALI[311:]):
                    self.wfile.write(f'{len(parca):x}\r\n'.encode()+parca+b'\r\n')
                self.wfile.write(b'0\r\nX-Kemgu: tamam\r\n\r\n')
            elif self.path == '/sabit':
                self.wfile.write(SABIT)

    with ThreadingHTTPServer(('127.0.0.1',0),HTTP) as s, seri.open('wb') as f:
        t = threading.Thread(target=s.serve_forever)
        t.start()
        try:
            hedef = f'10.0.2.2:{s.server_port}'
            url = f'http://{hedef}'
            argv = komut(['-display','none','-monitor','none','-kernel',str(imaj),'-serial','stdio',
                          '-global','virtio-mmio.force-legacy=false',
                          '-drive',f'file={disk},format=raw,if=none,id=d0',
                          '-device','virtio-blk-device,drive=d0','-netdev','user,id=n0',
                          '-device','virtio-net-device,netdev=n0',
                          '-object',f'filter-dump,id=tel,netdev=n0,file={pcap}'])
            with qemu_ac(argv,stdin=subprocess.PIPE,stdout=f) as p:
                c = ArmKabuk(seri,p)
                c.bekle(ISTEM)
                for ad in ('127.0.0.1','10.0.2.2'):
                    ham = c.komut(f'ping {ad} 2 5 1000')
                    assert re.fullmatch(rb'PING 0 us \d+\nPING 1 us \d+\nPING alinan 2 / 2\n'
                                        rb'RTT us min ort max \d+ \d+ \d+\n',ham),ham
                c.komut('ping 10.0.2.2 0',b'HATA ping argumanlari\n')
                c.komut('echo $?',b'2\n')
                c.komut(f'indir {url}/sabit SABIT.BIN {url}/yon PARCALI.BIN',
                        b'indir tamam 8193\nindir tamam 2048\n')
                c.komut(f'indir {url}/yok KAYIP.BIN',b'HATA indir HTTP 404\n')
                c.komut('echo $?',b'1\n')
                assert b'HATA ' in c.komut('cat KAYIP.BIN')
        finally:
            s.shutdown()
            t.join()
    assert istekler==[(x,hedef) for x in ('/sabit','/yon','/parcali','/yok')],istekler
    fat = host_fat(disk,lba)
    assert fat.get('/SABIT.BIN')==SABIT and fat.get('/PARCALI.BIN')==PARCALI
    with pcap.open('rb') as f:
        icmp = [x.icmp_tur for x in pcap_kayitlari(f) if x.protokol==1 and x.icmp_tur in (0,8)]
    assert icmp == [8,0,8,0],icmp
    print('ARM ping telde 2 yankı. HTTP sabit/parçalı/yönlendirme/404 ve disk baytları OK',flush=True)


def dns_dene(w, imaj):
    disk = w/'disk.img'
    bolum = w/'test.fat'
    dosyali_fat(bolum, {})
    gpt(disk, [(bolum,0,DATA)])
    seri = w/'seri'
    sorgular = []
    hatalar = []
    dur = threading.Event()
    with EthernetEs(dizin=w) as es, seri.open('wb') as f:
        def tel():
            try:
                while not dur.is_set():
                    try:
                        ham = es.al(.05)
                    except TimeoutError:
                        continue
                    paket = cerceve_oku(ham)
                    if paket.protokol==17 and paket.hedef_port==53:
                        soru = paket.yuk[8:]
                        sorgular.append((paket.ip_hedef,soru[12:-4]))
                        yuk = dns_a_yanit(soru,ES_IP,30)
                        cevap = ethernet(paket.kaynak,ES_MAC,2048,ipv4(
                            ES_IP,paket.ip_kaynak,17,udp(ES_IP,paket.ip_kaynak,53,paket.kaynak_port,yuk)))
                    else:
                        cevap = es.yanit(ham)
                    if cevap:
                        es.gonder(cevap)
            except Exception as e:
                hatalar.append(e)

        argv = komut(['-display','none','-monitor','none','-kernel',str(imaj),'-serial','stdio',
                      '-global','virtio-mmio.force-legacy=false',
                      '-drive',f'file={disk},format=raw,if=none,id=d0',
                      '-device','virtio-blk-device,drive=d0','-netdev',es.qemu_netdev(),
                      '-device','virtio-net-device,netdev=n0'])
        with qemu_ac(argv,stdin=subprocess.PIPE,stdout=f) as p:
            t = threading.Thread(target=tel)
            t.start()
            try:
                c = ArmKabuk(seri,p)
                c.bekle(ISTEM)
                ham = c.komut('ping dalga.test 1 0 1000')
                assert re.fullmatch(rb'PING 0 us \d+\nPING alinan 1 / 1\n'
                                    rb'RTT us min ort max \d+ \d+ \d+\n',ham),ham
            finally:
                dur.set()
                t.join()
    assert not hatalar,hatalar
    assert sorgular==[(ES_IP,b'\x05dalga\x04test\x00')],sorgular
    print('ARM DHCP ve DNS adı gerçek yerel telde doğrulandı',flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='d27-arm-ag-') as td:
        for ad in ('kemgu','codegen'):
            w = Path(td)/ad
            w.mkdir()
            img = derle(w,Path('build')/ad,Path('build/kem_os_comb.kem'))
            dene(w,img)
            (w/'dns').mkdir()
            dns_dene(w/'dns',img)
