"""Yerel HTTPS üzerinden imzalı B imajı kurulumu ve disk kâhini."""

import argparse
from contextlib import ExitStack
import socket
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

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "qemu"))
sys.path.insert(0,'tests/drivers/ag')
import gorunum139
from dalga41_kur_qemu import SISTEM, YEDEK, acilis_konsolu, bolumler, imaj, komut, ozet
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, wait_for
from dalga39_https_qemu import DNS, IP
from dalga39_tls_qemu import sert
from surec_elf import derle
from surec_imaj import kurulu_esp, usb_hazirla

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


def duracak_elf(elf):
    # Konuk girişini durdur, ELF biçimini ve ayrıca sınanan imzayı koru.
    veri=bytearray(elf.read_bytes())
    entry,ph=struct.unpack_from('<QQ',veri,24)
    adim,adet=struct.unpack_from('<HH',veri,54)
    for i in range(adet):
        tur,bayrak,ofset,sanal,_,boy=struct.unpack_from('<IIQQQQ',veri,ph+i*adim)
        if tur==1 and bayrak&1 and sanal<=entry and entry+4<=sanal+boy:
            konum=ofset+entry-sanal
            veri[konum:konum+4]=bytes.fromhex('fa f4 eb fd')
            return veri
    raise AssertionError('ELF girişinin dosya aralığı yok')


def paketler(w,geri_donus):
    arac=[sys.executable,'tools/codex/dalga41_paket.py']
    subprocess.run([*arac,'anahtar',w/'test.key',w/'test.pub'],check=True)
    aday=w/'k.elf'
    if geri_donus:
        aday=w/'dur.elf'
        aday.write_bytes(duracak_elf(w/'k.elf'))
    for ad,surum in (('iyi','2'),('eski','1')):
        subprocess.run([*arac,'imzala',w/'test.key','x86_64',surum,aday,w/ad],check=True)
    iyi=(w/'iyi').read_bytes()
    imza=iyi[:64]+bytes([iyi[64]^1])+iyi[65:]
    ozet_hata=iyi[:128]+bytes([iyi[128]^1])+iyi[129:]
    return {'/iyi':iyi,'/eski':(w/'eski').read_bytes(),'/imza':imza,'/ozet':ozet_hata}


def kanallar(w):
    arac=[sys.executable,'tools/codex/dalga41_paket.py','bildirim',w/'test.key','x86_64']
    cevaplar={}
    for ad,surum,kanal in (('kararli','2','kararli'),('ayni','1','deneme')):
        subprocess.run([*arac,surum,w/'k.elf',w/ad,kanal],check=True)
        cevaplar['/'+ad]=(w/ad).read_bytes()
        assert len(cevaplar['/'+ad])==128
    cevaplar['/bozuk']=cevaplar['/kararli'][:-1]+bytes([cevaplar['/kararli'][-1]^1])
    cevaplar['/paket-basligi']=(w/'iyi').read_bytes()[:128]
    return cevaplar


def kanal_sinama(c,web,disk):
    ilk=ozet(disk)
    sonuc=komut(c,'guncelle --denetle https://dalga39.test/kararli')
    assert b'GUNCELLE KANAL kararli' in sonuc and b'GUNCELLE KURULU ADAY 1 2' in sonuc,sonuc
    assert b'GUNCELLE YENI SURUM\n' in sonuc,sonuc
    sonuc=komut(c,'guncelle --denetle https://dalga39.test/ayni')
    assert b'GUNCELLE KANAL deneme' in sonuc and b'GUNCELLE KURULU ADAY 1 1' in sonuc,sonuc
    assert b'GUNCELLE YENI SURUM YOK' in sonuc,sonuc
    sonuc=komut(c,'guncelle --denetle https://dalga39.test/bozuk')
    assert b'Ed25519 imzasi gecersiz' in sonuc,sonuc
    sonuc=komut(c,'guncelle --denetle https://dalga39.test/paket-basligi')
    assert b'paket basligi gecersiz' in sonuc,sonuc
    assert web.istekler==['/kararli','/ayni','/bozuk','/paket-basligi'],web.istekler
    assert ozet(disk)==ilk


def yuva(b,boy,kalan,durum):
    okunan=struct.unpack_from('<8sQIII',b)
    beklenen=(b'KEMAB41\0',2,boy,kalan,durum)
    assert okunan==beklenen,(okunan,beklenen)
    assert zlib.crc32(b[:508])==struct.unpack_from('<I',b,508)[0]


def kos(w,derleyici,kaynak,geri_donus,efi,kanal,bildirim=False):
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':kaynak})
    indir=w/'indir.elf'
    derle(derleyici,Path('test/kullanici/indir.kem'),indir)
    masa=None
    if bildirim:
        from dalga42_masaustu_kahin import bildirim_goster, seri_komut, uygulama_hucre

        masa=w/'masaustu.elf'
        derle(derleyici,Path('test/kullanici/masaustu.kem'),masa)
    tls,kok=tls_hazirla(w)
    icerikler=paketler(w,geri_donus)
    if efi:
        (w/'esp/EFI/BOOT/BOOTX64.EFI').write_bytes(efi.read_bytes())
    usb,ev=usb_hazirla(w,{},guven_pem=kok,yayinci_anahtari=(w/'test.pub').read_bytes(),
                      guncel_indir=indir.read_bytes(),masaustu=masa.read_bytes() if masa else None)
    # A/B güncellemesi yazılabilir iki ham sistem bölümü gerektirir.
    # Korumalı iç diske kurmak yerine kurulu USB imajını çevrimdışı hazırla.
    nvme=imaj(w,'nvme.img',32*2048)
    sata=imaj(w,'sata.img',32*2048)
    sistem=imaj(w,'sistem.img',32768)
    with sistem.disk.open('r+b') as f:
        f.write((w/'k.elf').read_bytes())
    disk=w/'kurulu-usb.img'
    gpt(disk, [(usb.disk,usb.start,ESP),(sistem.disk,0,SISTEM),
               (sata.disk,0,YEDEK),(ev.disk,ev.start,DATA)],
        kurulu_gpt=True, bolum_boylari={SISTEM:32768,YEDEK:32768})
    esp,a,b,veri=bolumler(disk)
    kurulu_esp(esp)
    assert not any(b.read())
    ilk_a=a.read()
    with ThreadingHTTPServer(('127.0.0.1',0),PaketSunucu) as web,socketserver.TCPServer(('127.0.0.1',0),DNS) as dns:
        web.istekler=[];web.paketler=kanallar(w) if kanal else icerikler
        web.socket=tls.wrap_socket(web.socket,server_side=True)
        isler=[threading.Thread(target=s.serve_forever) for s in (web,dns)]
        for t in isler:
            t.start()
        try:
            fwd=','.join(f'guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {s}' for p,s in
                         ((443,web.server_port),(53,dns.server_address[1])))
            ag=('-netdev',f'user,id=n0,restrict=on,{fwd}','-device','e1000,netdev=n0')
            with boot(w,esp,nvme,sata,acilis='usb',klavye='ps2',ag_aygitlari=ag,
                      cpu_modeli='max,+rdrand',seri_baglanti=bildirim,
                      gop_coz=(1280,800) if bildirim else None) as (q,p,ser), ExitStack() as yigin:
                c=acilis_konsolu(w,q,p,ser)

                def emir(metin, deger):
                    if bildirim:
                        return seri_komut(c,kanal_seri,metin,deger,sure=55)
                    return komut(c,metin)

                if bildirim:
                    from dalga53_ilk_acilis import sihirbazi_gec

                    sihirbazi_gec(c)
                    uygulama_hucre(c, *gorunum139.hucre(), '> ')
                    kanal_seri=yigin.enter_context(socket.socket(socket.AF_UNIX))
                    kanal_seri.connect(str(w/'dalga12-uart.sock'))
                assert b'AG AYAR OK' in emir('ag ayarla 10.0.2.15/24 10.0.2.2',b'AG AYAR OK')
                assert b'DNS TCP' in emir(f'ag dns tcp {IP}',b'DNS TCP')
                if kanal:
                    kanal_sinama(c,web,disk)
                    print(f'DALGA41 KANAL OK {derleyici}',flush=True)
                    return
                ilk=ozet(disk)
                for yol,hata in (('guncelle https://dalga39.test/imza',b'Ed25519 imzasi gecersiz'),
                                 ('guncelle https://dalga39.test/ozet',b'SHA-256 ozeti gecersiz'),
                                 ('guncelle https://dalga39.test/eski',b'eski veya gecersiz surum')):
                    cikti=emir(yol,hata)
                    assert hata in cikti,cikti
                    assert ozet(disk)==ilk,yol
                if bildirim:
                    uygulama_hucre(c,1032,744,' ' * 30,arka=0x103d4f)
                cikti=emir('guncelle https://dalga39.test/iyi',b'GUNCELLE B HAZIR 2')
                assert b'GUNCELLE B HAZIR 2' in cikti,cikti
                if bildirim:
                    bildirim_goster(c,'Güncelleme hazır')
                    print('DALGA42 GÜNCELLEME BİLDİRİMİ OK',flush=True)
                assert web.istekler==['/imza','/ozet','/eski','/iyi'],web.istekler
        finally:
            for s,t in zip((web,dns),isler,strict=True):
                s.shutdown();t.join()
    imaj_b=b.read()
    assert a.read()==ilk_a
    boy=len(icerikler['/iyi'])-128
    yuva(imaj_b,boy,3,1)
    assert imaj_b[4096:4096+boy]==icerikler['/iyi'][128:]
    opts=dict(acilis='usb',klavye='ps2',ag_aygitlari=('-nic','none'))
    if geri_donus:
        for kalan in (2,1,0):
            with boot(w,esp,nvme,sata,**opts) as (q,p,ser):
                wait_for(p,lambda: ser.exists() and b'KEMGU EFI SONRASI' in ser.read_bytes(),seconds=70)
                cikti=ser.read_bytes()
                assert b'KEMGU EFI B IMI' in cikti and b'KABUK_HAZIR' not in cikti,cikti
                yuva(b.read(),boy,kalan,1)
        with boot(w,esp,nvme,sata,**opts) as (q,p,ser):
            acilis_konsolu(w,q,p,ser)
            cikti=ser.read_bytes()
            assert b'KEMGU EFI A GERI DONUS' in cikti and b'KEMGU EFI A IMI' in cikti,cikti
            assert b'KEMGU EFI B IMI' not in cikti
        yuva(b.read(),boy,0,3)
        print(f'DALGA41 A/B OK {derleyici} deneme=2,1,0 yuva=A',flush=True)
    else:
        for i in range(2):
            with boot(w,esp,nvme,sata,**opts) as (q,p,ser):
                acilis_konsolu(w,q,p,ser)
                cikti=ser.read_bytes()
                assert b'KEMGU EFI B IMI' in cikti,cikti
                assert (b'GUNCELLE B SAGLIKLI 2' in cikti)==(i==0),cikti
            yuva(b.read(),boy,0,2)
        print(f'DALGA41 HTTPS B OK {derleyici} saglik=2',flush=True)
    assert a.read()==ilk_a


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('kaynak',nargs='?',default='test/ornekler/kem_os_x86_kabuk.kem')
    p.add_argument('--geri-donus',action='store_true')
    p.add_argument('--kanal',action='store_true')
    p.add_argument('--bildirim',action='store_true')
    p.add_argument('--efi',type=Path)
    a=p.parse_args()
    dizin=Path('build/dalga42' if a.bildirim else 'build')
    dizin.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='d41g-',dir=dizin) as gecici:
        kos(Path(gecici).resolve(),a.derleyici,a.kaynak,a.geri_donus,a.efi,a.kanal,a.bildirim)


if __name__=='__main__':
    main()
