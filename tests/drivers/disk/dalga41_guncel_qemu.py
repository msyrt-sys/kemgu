"""Yerel HTTPS üzerinden imzalı B imajı kurulumu ve disk kâhini."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import socketserver
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import zlib

sys.path.insert(0,'tests/drivers/ag')
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, ozet
from dalga12_kahin import boot
from dalga39_https_qemu import DNS, IP
from dalga39_tls_qemu import sert
from surec_elf import derle
from surec_imaj import usb_hazirla

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, rsa


class PaketSunucu(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'

    def do_GET(self):
        self.server.istekler.append(self.path)
        veri=self.server.paketler[self.path]
        self.send_response(200)
        self.send_header('Content-Length',str(len(veri)))
        self.send_header('Connection','close')
        self.end_headers()
        self.close_connection=True
        self.wfile.write(veri)

    def log_message(self,*args):
        pass


def tls_hazirla(w):
    kok=ed25519.Ed25519PrivateKey.generate()
    leaf=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    (w/'tls.pem').write_bytes(sert('web','kok',leaf,kok,1,False))
    (w/'tls.key').write_bytes(leaf.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,
                                               serialization.NoEncryption()))
    ayar=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ayar.minimum_version=ssl.TLSVersion.TLSv1_3
    ayar.maximum_version=ssl.TLSVersion.TLSv1_3
    ayar.set_alpn_protocols(['http/1.1'])
    ayar.load_cert_chain(w/'tls.pem',w/'tls.key')
    return ayar,sert('kok','kok',kok,kok,2,True)


def paketler(w):
    arac=[sys.executable,'tools/codex/dalga41_paket.py']
    subprocess.run([*arac,'anahtar',w/'test.key',w/'test.pub'],check=True)
    for ad,surum in (('iyi','2'),('eski','1')):
        subprocess.run([*arac,'imzala',w/'test.key','x86_64',surum,w/'k.elf',w/ad],check=True)
    iyi=(w/'iyi').read_bytes()
    imza=iyi[:64]+bytes([iyi[64]^1])+iyi[65:]
    ozet_hata=iyi[:128]+bytes([iyi[128]^1])+iyi[129:]
    return {'/iyi':iyi,'/eski':(w/'eski').read_bytes(),'/imza':imza,'/ozet':ozet_hata}


def kos(w,derleyici,kaynak):
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':kaynak})
    indir=w/'indir.elf'
    derle(derleyici,Path('test/kullanici/indir.kem'),indir)
    tls,kok=tls_hazirla(w)
    icerikler=paketler(w)
    usb,_=usb_hazirla(w,{},guven_pem=kok,yayinci_anahtari=(w/'test.pub').read_bytes(),guncel_indir=indir.read_bytes())
    nvme=imaj(w,'nvme.img',HEDEF_SEKTOR)
    sata=imaj(w,'sata.img',32*2048)
    with boot(w,usb,nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        assert b'KUR TAMAM' in komut(c,'kur nvme0')
    esp,a,b,veri=bolumler(nvme.disk)
    assert not any(b.read())
    ilk_a=a.read()
    with ThreadingHTTPServer(('127.0.0.1',0),PaketSunucu) as web,socketserver.TCPServer(('127.0.0.1',0),DNS) as dns:
        web.istekler=[];web.paketler=icerikler
        web.socket=tls.wrap_socket(web.socket,server_side=True)
        isler=[threading.Thread(target=s.serve_forever) for s in (web,dns)]
        for t in isler:
            t.start()
        try:
            fwd=','.join(f'guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {s}' for p,s in
                         ((443,web.server_port),(53,dns.server_address[1])))
            ag=('-netdev',f'user,id=n0,restrict=on,{fwd}','-device','e1000,netdev=n0')
            with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=ag,cpu_modeli='max,+rdrand') as (q,p,ser):
                c=acilis_konsolu(w,q,p,ser)
                assert b'AG AYAR OK' in komut(c,'ag ayarla 10.0.2.15/24 10.0.2.2')
                assert b'DNS TCP' in komut(c,f'ag dns tcp {IP}')
                ilk=ozet(nvme.disk)
                for yol,hata in (('guncelle https://dalga39.test/imza',b'Ed25519 imzasi gecersiz'),
                                 ('guncelle https://dalga39.test/ozet',b'SHA-256 ozeti gecersiz'),
                                 ('guncelle https://dalga39.test/eski',b'eski veya gecersiz surum')):
                    cikti=komut(c,yol)
                    assert hata in cikti,cikti
                    assert ozet(nvme.disk)==ilk,yol
                cikti=komut(c,'guncelle https://dalga39.test/iyi')
                assert b'GUNCELLE B HAZIR 2' in cikti,cikti
                assert web.istekler==['/imza','/ozet','/eski','/iyi'],web.istekler
        finally:
            for s,t in zip((web,dns),isler,strict=True):
                s.shutdown();t.join()
    imaj_b=b.read()
    assert a.read()==ilk_a
    assert struct.unpack_from('<8sQIII',imaj_b)==(b'KEMAB41\0',2,len(icerikler['/iyi'])-128,3,1)
    assert zlib.crc32(imaj_b[:508])==struct.unpack_from('<I',imaj_b,508)[0]
    assert imaj_b[4096:4096+len(icerikler['/iyi'])-128]==icerikler['/iyi'][128:]
    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,ser):
        acilis_konsolu(w,q,p,ser)
        assert b'KEMGU EFI B IMI' in ser.read_bytes()
    print(f'DALGA41 HTTPS B OK {derleyici}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('kaynak',nargs='?',default='test/ornekler/kem_os_x86_kabuk.kem')
    a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='d41g-',dir='build') as gecici:
        kos(Path(gecici).resolve(),a.derleyici,a.kaynak)


if __name__=='__main__':
    main()
