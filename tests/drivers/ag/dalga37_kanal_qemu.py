"""Yerel Paramiko sahte kabuğuna PTY/exec/env/veri/EOF ile bağlan."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import socket
import subprocess
from tempfile import TemporaryDirectory
import threading

import paramiko

from dalga37_kimlik_qemu import KULLANICI, PAROLA, Kimlik, SshConsole
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for

VERI=bytes(range(256))*192


class Oturum(Kimlik):
    def __init__(self,kip=None):
        super().__init__('')
        self.kip=kip
        self.canli=threading.Event()
        self.canli_sayi=0
        self.istek=[]
        self.hazir=threading.Event()

    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED if kind=='session' else paramiko.OPEN_FAILED_UNKNOWN_CHANNEL_TYPE

    def check_channel_env_request(self, channel, name, value):
        self.istek.append(('env',name,value))
        return name==b'LANG' and value==b'deney'

    def check_channel_pty_request(self, channel, term, width, height, pixelwidth, pixelheight, modes):
        self.istek.append(('pty',term,width,height,pixelwidth,pixelheight,modes))
        return True

    def check_channel_shell_request(self, channel):
        self.istek.append(('shell',))
        self.hazir.set()
        return True

    def check_channel_exec_request(self, channel, command):
        self.istek.append(('exec',command))
        self.hazir.set()
        return command==b'cikti'

class KanalAktarim(paramiko.Transport):
    def _parse_global_request(self, m):
        ad=m.get_text()
        yanit=m.get_boolean()
        if ad=='keepalive@openssh.com':
            assert yanit
            self.server_object.canli_sayi+=1
            self.server_object.canli.set()
            if self.server_object.kip=='sessiz':
                return
        m.rewind()
        super()._parse_global_request(m)

def sunucu(s, host, durum, kabuk):
    baglanti, adres=s.accept()
    assert adres[0]=='127.0.0.1'
    with baglanti, KanalAktarim(baglanti,server_sig_algs=False) as t:
        ayar=t.get_security_options()
        ayar.kex=('curve25519-sha256@libssh.org',)
        ayar.key_types=('ssh-ed25519',)
        ayar.ciphers=('aes128-ctr',)
        ayar.digests=('hmac-sha2-256',)
        t.add_server_key(host)
        hazir=threading.Event()
        t.start_server(event=hazir,server=durum)
        assert hazir.wait(20) and t.initial_kex_done, t.get_exception()
        ch=t.accept(timeout=25)
        assert ch is not None and durum.hazir.wait(25), durum.istek
        ch.settimeout(20)
        if durum.kip=='kop':
            baglanti.shutdown(socket.SHUT_RDWR)
            return
        if durum.kip in ('yanit','sessiz'):
            assert durum.canli.wait(10), 'İstemci canlılık isteği göndermedi'
            if durum.kip=='yanit':
                ch.sendall(b'SSH-CANLI\n')
                ch.send_exit_status(0)
                ch.shutdown_write()
                ch.close()
            t.join(timeout=10)
            assert not t.is_alive()
            return
        if kabuk:
            ch.sendall(b'SSH-SAHte-KABUK\n')
            giris=bytearray()
            while not giris.endswith(b'\r'):
                parca=ch.recv(32)
                assert parca
                giris.extend(parca)
            assert giris==b'abc\r',giris
            ch.sendall(b'SSH-KABUK-BITTI\n')
            ch.send_exit_status(7)
        else:
            assert ch.recv(1)==b'', 'Konuk stdin EOF göndermedi'
            ch.sendall(VERI)
            ch.sendall_stderr(b'SSH-STDERR\n')
            ch.send_exit_status(23)
        ch.shutdown_write()
        ch.close()
        t.join(timeout=20)
        assert not t.is_alive()

def kos(w,derleyici,canli):
    w.mkdir(parents=True,exist_ok=True)
    elf=w/'ssh.elf'
    kanal=None
    if canli:
        kanal=w/'kem_ssh_kisa_kanal.kem'
        s=Path('runtime/kullanici/x86_64/kem_ssh_kanal.kem').read_text(encoding='utf-8')
        once='SSH_CANLI_TIK: tam64=1000;'
        assert s.count(once)==1
        kanal.write_text(s.replace(once,'SSH_CANLI_TIK: tam64=50;'),encoding='utf-8')
    derle(derleyici,Path('test/kullanici/ssh.kem'),elf,ssh_kanal=kanal)
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb,nvme,sata=imajlar(w,{'ssh.elf':elf.read_bytes()})
    with TemporaryDirectory(prefix='kanal-',dir=w) as gecici, ThreadPoolExecutor(max_workers=1) as havuz, socket.socket() as s:
        anahtar=Path(gecici)/'host'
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
            komut(c,'bagla yaz usb0p2')
            komut(c,f'yaz /ram/.ssh/known_hosts [10.0.2.2]:{port} ssh-ed25519 {host.get_base64()}')
            hedef=f'{KULLANICI}@10.0.2.2:{port}'
            if canli:
                for kip in ('yanit','sessiz','kop'):
                    durum=Oturum(kip)
                    es=havuz.submit(sunucu,s,host,durum,False)
                    bas=c.ser.stat().st_size
                    c.input(f'ssh {hedef} cikti')
                    wait_for(p,lambda:'SSH parolası: '.encode() in c.ser.read_bytes()[bas:],seconds=30)
                    c.input(PAROLA)
                    sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),seconds=35)
                    es.result(timeout=15)
                    if kip=='yanit':
                        assert b'SSH-CANLI' in sonuc and b'cikis=0' in sonuc and durum.canli_sayi>=1,sonuc
                    elif kip=='sessiz':
                        assert 'SSH sunucusu canlılık isteğine yanıt vermedi'.encode() in sonuc and durum.canli_sayi==3,sonuc
                    else:
                        assert 'SSH bağlantısı kapandı'.encode() in sonuc and b'cikis=1' in sonuc,sonuc
                c.expected=c.output(); c.shutdown()
                print('SSH QEMU OK keepalive yanıtı, yanıtsız sunucu ve kopma')
                return
            for kabuk in (True,False):
                durum=Oturum()
                es=havuz.submit(sunucu,s,host,durum,kabuk)
                bas=c.ser.stat().st_size
                cmd=f'ssh -e LANG=deney {hedef}' if kabuk else f'ssh {hedef} cikti > /diskler/usb0p2/ssh.bin'
                c.input(cmd)
                wait_for(p,lambda:'SSH parolası: '.encode() in c.ser.read_bytes()[bas:],seconds=30)
                c.input(PAROLA)
                if kabuk:
                    wait_for(p,lambda:b'SSH-SAHte-KABUK' in c.ser.read_bytes()[bas:],seconds=30)
                    c.input('abc')
                sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),seconds=45)
                es.result(timeout=25)
                kod=7 if kabuk else 23
                if kabuk:
                    assert re.search(rb'\[ssh\.elf pid=\d+ cikis='+str(kod).encode()+rb'\]',sonuc),sonuc
                    assert durum.istek==[('env',b'LANG',b'deney'),('pty',b'xterm-256color',160,50,1280,800,b'\0'),('shell',)],durum.istek
                    assert b'SSH-KABUK-BITTI' in sonuc
                else:
                    assert durum.istek==[('exec',b'cikti')],durum.istek
                    assert b'SSH-STDERR' in sonuc
                    assert b'23\n' in komut(c,'echo $?')
            ozet=komut(c,'ozet sha256 /diskler/usb0p2/ssh.bin')
            assert hashlib.sha256(VERI).hexdigest().encode() in ozet,ozet
            c.expected=c.output(); c.shutdown()
    print('SSH QEMU OK PTY/env/shell/exec/EOF/exit-status ve 48 KiB pencere akışı')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    p.add_argument('--canli',action='store_true')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici,a.canli)
