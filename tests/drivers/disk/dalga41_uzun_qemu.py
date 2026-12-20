"""Kurulu NVMe üzerinde seri kabuk, döngüsel SSH/HTTPS ve FAT akışı."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time

import paramiko

from dalga41_guncel_qemu import DNS, IP, PaketSunucu, tls_hazirla
from dalga41_kur_qemu import acilis_konsolu, bolumler, imaj, veri_yukle
from dalga12_kahin import boot
from bekle import qmp_baglan
from surec_elf import derle
from surec_imaj import usb_hazirla


HAZIR=b'KABUK_HAZIR\n'
HEDEF=192*2048
OKUMA_YOLU=Path('tests/drivers/fs/buyuk_disk_konuk.kem')
PARCA=16*1024
OKUMA_BOYU=64*1024**2
HTTPS_VERI=b'KEMGU TLS olcum\n'*32


class SeriKabuk:
    def __init__(self,baglanti):
        self.baglanti=baglanti
        self.kalan=b''
        self.bekle(HAZIR,70)

    def bekle(self,isaret,sure):
        son=time.monotonic()+sure
        while isaret not in self.kalan:
            self.baglanti.settimeout(max(.001,son-time.monotonic()))
            try:
                veri=self.baglanti.recv(8192)
            except TimeoutError as e:
                raise AssertionError((isaret,self.kalan[-1000:])) from e
            assert veri and len(self.kalan)<1024**2,self.kalan[-1000:]
            self.kalan+=veri
        cikti,self.kalan=self.kalan.split(isaret,1)
        return cikti.replace(b'\r',b'')

    def komut(self,satir,sure=60):
        self.baglanti.sendall(satir.encode('ascii')+b'\r')
        cikti=self.bekle(HAZIR,sure)
        assert b'HATA ' not in cikti and b'PANIK' not in cikti,(satir,cikti[-1000:])
        return cikti


class SshOturum(paramiko.ServerInterface):
    def __init__(self,acik):
        self.acik=acik
        self.hazir=threading.Event()
        self.kimlik=False

    def get_allowed_auths(self,username):
        return 'publickey'

    def check_auth_publickey(self,username,key):
        self.kimlik=username=='deney' and key.get_name()=='ssh-ed25519' and key.get_base64()==self.acik
        return paramiko.AUTH_SUCCESSFUL if self.kimlik else paramiko.AUTH_FAILED

    def check_channel_request(self,kind,chanid):
        return paramiko.OPEN_SUCCEEDED if kind=='session' else paramiko.OPEN_FAILED_UNKNOWN_CHANNEL_TYPE

    def check_channel_exec_request(self,channel,command):
        if command!=b'cikti':
            return False
        self.hazir.set()
        return True


def ssh_sunucu(dinleyici,anahtar,acik,adet):
    for i in range(adet):
        istemci,adres=dinleyici.accept()
        assert adres[0]=='127.0.0.1'
        with istemci,paramiko.Transport(istemci,server_sig_algs=False) as tasima:
            ayar=tasima.get_security_options()
            ayar.kex=('curve25519-sha256@libssh.org',)
            ayar.key_types=('ssh-ed25519',)
            ayar.ciphers=('aes128-ctr',)
            ayar.digests=('hmac-sha2-256',)
            tasima.add_server_key(anahtar)
            durum=SshOturum(acik)
            tasima.start_server(server=durum, event=threading.Event())
            kanal=tasima.accept(timeout=30)
            assert kanal is not None and durum.hazir.wait(20) and durum.kimlik,i
            kanal.sendall(b'DALGA41 SSH OK\n')
            kanal.send_exit_status(0)
            kanal.shutdown_write()
            kanal.close()
            tasima.join(timeout=20)
            assert not tasima.is_alive(),i
    return adet


def cekirdek_derle(w,derleyici):
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),'UEFI_YALNIZ_DERLE':'1',
        'UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem'})


def kurulum_yap(w,kok=None):
    usb,_=usb_hazirla(w,{},guven_pem=kok)
    nvme=imaj(w,'nvme.img',HEDEF)
    sata=imaj(w,'sata.img',32*2048)
    with boot(w,usb,nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none'),seri_baglanti=True) as (q,p,ser):
        with qmp_baglan(w/'dalga12-uart.sock',p,okuma_suresi=70) as bag:
            kabuk=SeriKabuk(bag)
            assert b'KUR TAMAM' in kabuk.komut('kur nvme0 --evet',180)
    _,_,_,veri=bolumler(nvme.disk)
    return nvme,sata,veri


def imaj_hazirla(w,derleyici,kok,okuma_kaynak):
    cekirdek_derle(w,derleyici)
    programlar={}
    for ad,kaynak in [('ssh',Path('test/kullanici/ssh.kem')),
                      ('ssh-anahtar',Path('test/kullanici/ssh-anahtar.kem')),
                      ('indir',Path('test/kullanici/indir.kem')),('buyuk',okuma_kaynak)]:
        elf=w/f'{ad}.elf'
        derle(derleyici,kaynak,elf)
        programlar[elf.name]=elf.read_bytes()
    nvme,sata,veri=kurulum_yap(w,kok)
    desen=bytearray((i*31+i//251)&255 for i in range(PARCA))
    dosya=bytearray(OKUMA_BOYU)
    for i in range(0,OKUMA_BOYU,PARCA):
        struct.pack_into('<QQ',desen,0,i,1)
        dosya[i:i+PARCA]=desen
    veri_yukle(w,veri,{'bin':programlar,'':{'BUYUK.BIN':dosya}})
    return nvme,sata


def olc(c,kayit,asama,sira,bas):
    veri=dict(asama=asama,sira=sira,sure_sn=round(time.monotonic()-bas,3),
              heap=c.heap(),bos_cerceve=c.bos_cerceve(),surec=c.sayi('kxs_havuz_dolu'))
    assert veri['surec']==0,veri
    print(json.dumps(veri,ensure_ascii=False),file=kayit,flush=True)
    return veri


def kos(w,derleyici,kayit,args):
    tls,kok=tls_hazirla(w)
    nvme,sata=imaj_hazirla(w,derleyici,kok,args.okuma_kaynak)
    anahtar=w/'ssh-host'
    subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',anahtar],check=True)
    host=paramiko.Ed25519Key(filename=str(anahtar))
    with ThreadingHTTPServer(('127.0.0.1',0),PaketSunucu) as web,socketserver.TCPServer(('127.0.0.1',0),DNS) as dns, socket.socket() as ssh:
        web.istekler=[];web.paketler={'/olcum':HTTPS_VERI}
        web.socket=tls.wrap_socket(web.socket,server_side=True)
        ssh.bind(('127.0.0.1',0));ssh.listen();ssh.settimeout(25)
        isler=[threading.Thread(target=s.serve_forever,daemon=True) for s in (web,dns)]
        for t in isler:
            t.start()
        try:
            fwd=','.join(f'guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {s}' for p,s in
                         ((443,web.server_port),(53,dns.server_address[1]),(2222,ssh.getsockname()[1])))
            ag=('-netdev',f'user,id=n0,restrict=on,{fwd}','-device','e1000,netdev=n0')
            with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=ag,
                      cpu_modeli='max,+rdrand',seri_baglanti=True) as (q,p,ser):
                with qmp_baglan(w/'dalga12-uart.sock',p,okuma_suresi=70) as bag:
                    kabuk=SeriKabuk(bag)
                    c=acilis_konsolu(w,q,p,ser)
                    kabuk.komut('ag ayarla 10.0.2.15/24 10.0.2.2')
                    kabuk.komut(f'ag dns tcp {IP}')
                    bas=time.monotonic()
                    olc(c,kayit,'kabuk',0,bas)
                    for i in range(1,args.komut+1):
                        metin=f'dalga41-{i}'
                        assert metin.encode() in kabuk.komut(f'echo {metin}').splitlines(),i
                        if i%250==0 or i==args.komut:
                            olc(c,kayit,'kabuk',i,bas)
                    kabuk.komut('mkdir /ram/.ssh')
                    kabuk.komut('mkdir /ev/.ssh')
                    anahtar_cikti=kabuk.komut('baslat /ev/bin/ssh-anahtar.elf uret /ram/.ssh/id_ed25519')
                    assert b'cikis=0' in anahtar_cikti,anahtar_cikti[-1000:]
                    acik=re.search(rb'ssh-ed25519 ([A-Za-z0-9+/=]+)',kabuk.komut('cat /ram/.ssh/id_ed25519.pub'))
                    assert acik is not None
                    kabuk.komut(f'yaz /ev/.ssh/known_hosts [{IP}]:2222 ssh-ed25519 {host.get_base64()}')
                    olc(c,kayit,'ssh',0,bas)
                    with ThreadPoolExecutor(max_workers=1) as havuz:
                        sunucu=havuz.submit(ssh_sunucu,ssh,host,acik[1].decode(),args.ssh)
                        for i in range(1,args.ssh+1):
                            y=kabuk.komut(f'baslat /ev/bin/ssh.elf -i /ram/.ssh/id_ed25519 deney@{IP}:2222 cikti')
                            assert b'DALGA41 SSH OK' in y and b'cikis=0' in y,(i,y)
                            if i%10==0 or i==args.ssh:
                                olc(c,kayit,'ssh',i,bas)
                        assert sunucu.result(timeout=25)==args.ssh
                    olc(c,kayit,'https',0,bas)
                    for i in range(1,args.https+1):
                        y=kabuk.komut('baslat /ev/bin/indir.elf https://dalga39.test/olcum /ram/indir.bin')
                        assert f'indir tamam {len(HTTPS_VERI)}'.encode() in y and b'cikis=0' in y,(i,y)
                        if i%25==0 or i==args.https:
                            olc(c,kayit,'https',i,bas)
                    assert web.istekler==['/olcum']*args.https,web.istekler
                    assert HTTPS_VERI in kabuk.komut('cat /ram/indir.bin')
                    olc(c,kayit,'okuma',0,bas)
                    def okunan():
                        return next(v['stats']['rd_bytes'] for v in q.call('query-blockstats') if v.get('device')=='dnvme')
                    ilk=okunan()
                    for i in range(1,args.okuma+1):
                        y=kabuk.komut('baslat /ev/bin/buyuk.elf oku /ev/BUYUK.BIN',180)
                        assert b'BUYUK VERI OK' in y and b'cikis=0' in y,(i,y)
                        olc(c,kayit,'okuma',i*OKUMA_BOYU,bas)
                    assert okunan()-ilk>=args.okuma*OKUMA_BOYU
                    bag.sendall(b'kapat\r')
                    assert p.wait(timeout=20)==0
        finally:
            for s,t in zip((web,dns),isler,strict=True):
                s.shutdown();t.join()
    print(f'DALGA41 UZUN OK {derleyici} kabuk={args.komut} ssh={args.ssh} https={args.https} okuma={args.okuma*OKUMA_BOYU}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('kayit',type=Path)
    p.add_argument('--komut',type=int,default=10_000)
    p.add_argument('--ssh',type=int,default=200)
    p.add_argument('--https',type=int,default=500)
    p.add_argument('--okuma',type=int,default=16)
    p.add_argument('--okuma-kaynak',type=Path,default=OKUMA_YOLU)
    a=p.parse_args()
    if min(a.komut,a.ssh,a.https,a.okuma)<1:
        p.error('adetler pozitif olmalıdır')
    a.kayit.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='d41u-',dir='build') as gecici,a.kayit.open('w',encoding='utf-8') as f:
        kos(Path(gecici).resolve(),a.derleyici,f,a)


if __name__=='__main__':
    main()
