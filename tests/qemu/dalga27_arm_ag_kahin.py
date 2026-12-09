"""ARM PL011 kabuğundaki ping ve indir için yerel ICMP, HTTP ve FAT kâhini."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import subprocess
import threading

from ag_arm_derle import derle
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_kabuk_parite import ArmKabuk, ISTEM
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from pcap_oku import pcap_kayitlari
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


if __name__ == '__main__':
    with calisma_dizini(prefix='d27-arm-ag-') as td:
        for ad in ('kemgu','codegen'):
            w = Path(td)/ad
            w.mkdir()
            img = derle(w,Path('build')/ad,Path('build/kem_os_comb.kem'))
            dene(w,img)
