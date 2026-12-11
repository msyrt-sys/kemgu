"""Yankısız parola ve OpenSSH biçimli Ed25519 kullanıcı anahtarını gerçek QEMU'da sına."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import re
import socket
import subprocess
from tempfile import TemporaryDirectory
import threading

import paramiko

from dalga37_konak_qemu import BoruConsole
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for


class SshConsole(BoruConsole):
    def input(self, text):
        if '@' not in text and '$' not in text:
            return super().input(text)
        from uefi_kabuk_kahin import keys
        for harf in text+'\n':
            if harf=='@':
                self.vurus('q','alt_r')
            elif harf=='-':
                self.vurus('equal')
            elif harf=='>':
                self.vurus('less','shift')
            elif harf=='&':
                self.vurus('6','shift')
            elif harf=='$':
                self.vurus('4','alt_r')
            elif harf=='?':
                self.vurus('minus','shift')
            elif harf=='=':
                self.vurus('0','shift')
            elif harf=='_':
                self.vurus('equal','shift')
            else:
                ad, shift = keys(harf)
                self.vurus(ad,'shift' if shift else None)


PAROLA = 'kisa8'
KULLANICI = 'deney'


class Kimlik(paramiko.ServerInterface):
    def __init__(self, acik):
        self.acik = acik
        self.denemeler = []

    def get_allowed_auths(self, username):
        return 'publickey,password'

    def check_auth_password(self, username, password):
        kabul = username == KULLANICI and password == PAROLA
        self.denemeler.append(('password', kabul))
        return paramiko.AUTH_SUCCESSFUL if kabul else paramiko.AUTH_FAILED

    def check_auth_publickey(self, username, key):
        kabul = username == KULLANICI and key.get_name() == 'ssh-ed25519' and key.get_base64() == self.acik
        self.denemeler.append(('publickey', kabul))
        return paramiko.AUTH_SUCCESSFUL if kabul else paramiko.AUTH_FAILED


def sunucu(s, host, kimlik):
    baglanti, adres = s.accept()
    assert adres[0]=='127.0.0.1'
    with baglanti, paramiko.Transport(baglanti, server_sig_algs=False) as t:
        ayar=t.get_security_options()
        ayar.kex=('curve25519-sha256@libssh.org',)
        ayar.key_types=('ssh-ed25519',)
        ayar.ciphers=('aes128-ctr',)
        ayar.digests=('hmac-sha2-256',)
        t.add_server_key(host)
        hazir=threading.Event()
        t.start_server(event=hazir, server=kimlik)
        assert hazir.wait(20) and t.initial_kex_done, t.get_exception()
        t.join(timeout=22)
        assert not t.is_alive()


def kos(w, derleyici):
    w.mkdir(parents=True,exist_ok=True)
    araclar={}
    for ad in ('ssh','ssh-anahtar'):
        elf=w/f'{ad}.elf'
        derle(derleyici,Path(f'test/kullanici/{ad}.kem'),elf)
        araclar[elf.name]=elf.read_bytes()
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb,nvme,sata=imajlar(w,araclar)
    with TemporaryDirectory(prefix='kimlik-',dir=w) as gecici, ThreadPoolExecutor(max_workers=1) as havuz, socket.socket() as s:
        anahtar=Path(gecici)/'host_ed25519'
        subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',anahtar],check=True)
        host=paramiko.Ed25519Key(filename=str(anahtar))
        s.bind(('127.0.0.1',0)); s.listen(1); s.settimeout(35)
        port=s.getsockname()[1]
        net=('-netdev','user,id=n0','-device','e1000,id=nic0,netdev=n0')
        with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli='max,+rdrand') as (q,p,seri):
            c=SshConsole(w,q,p,seri)
            wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
            komut(c,'disa HOME=/ram')
            komut(c,'mkdir /ram/.ssh')
            for istek in ('ssh-anahtar uret','ssh-anahtar uret /ram/.ssh/yanlis'):
                sonuc=komut(c,istek)
                assert 'anahtar çifti oluşturuldu'.encode() in sonuc, sonuc
            tekrar=komut(c,'ssh-anahtar uret')
            assert b'cikis=1' in tekrar, tekrar
            satir=komut(c,'cat /ram/.ssh/id_ed25519.pub')
            acik=re.search(rb'ssh-ed25519 ([A-Za-z0-9+/=]+)',satir)
            assert acik and len(base64.b64decode(acik[1]))==51, satir
            kayit=f'[10.0.2.2]:{port} ssh-ed25519 {host.get_base64()}'
            # Kâhinin bilinen host anahtarını yüzeyden yükle.
            komut(c,f'yaz /ram/.ssh/known_hosts {kayit}')
            hedef=f'{KULLANICI}@10.0.2.2:{port}'
            for komut_adi, parola, kabul in (
                (f'ssh --dogrula {hedef}',PAROLA,True),(f'ssh --dogrula {hedef}','bozuk',False),
                (f'ssh --dogrula -i /ram/.ssh/id_ed25519 {hedef}',None,True),
                (f'ssh --dogrula -i /ram/.ssh/yanlis {hedef}',None,False),
            ):
                kimlik=Kimlik(acik[1].decode('ascii'))
                es=havuz.submit(sunucu,s,host,kimlik)
                bas=c.ser.stat().st_size
                c.input(komut_adi)
                if parola is not None:
                    istem='SSH parolası: '.encode()
                    wait_for(p,lambda:istem in c.ser.read_bytes()[bas:],seconds=25)
                    c.input(parola)
                sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),seconds=35)
                es.result(timeout=25)
                beklenen=0 if kabul else 1
                assert re.search(rb'\[ssh\.elf pid=\d+ cikis='+str(beklenen).encode()+rb'\]',sonuc),sonuc
                assert kimlik.denemeler==[('password' if parola is not None else 'publickey', kabul)],kimlik.denemeler
                if parola is not None:
                    assert parola.encode() not in sonuc, sonuc
            c.expected=c.output(); c.shutdown()
    print('SSH QEMU OK yankısız parola ve Ed25519 açık anahtar kabul/ret')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici)
