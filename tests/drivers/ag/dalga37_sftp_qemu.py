"""SFTP v3'ü yalnız loopback'teki Paramiko sunucusu ve x86 QEMU ile sına."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import errno
import hashlib
import os
from pathlib import Path
import random
import socket
import subprocess
from tempfile import TemporaryDirectory
import threading
import time

import paramiko

from dalga37_kimlik_qemu import KULLANICI, PAROLA, Kimlik, SshConsole
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for


class Oturum(Kimlik):
    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED if kind=='session' else paramiko.OPEN_FAILED_UNKNOWN_CHANNEL_TYPE


class Dosyalar(paramiko.SFTPServerInterface):
    izinli={'al.bin','gonder.bin','bos.bin','bosgonder.bin'}

    def __init__(self, server, *, dizin):
        super().__init__(server)
        self.dizin=dizin

    def yol(self, path):
        if path not in self.izinli:
            raise FileNotFoundError(errno.ENOENT, path)
        return self.dizin/path

    def stat(self, path):
        try:
            return paramiko.SFTPAttributes.from_stat(self.yol(path).stat())
        except OSError as exc:
            return paramiko.SFTPServer.convert_errno(exc.errno)

    def open(self, path, flags, attr):
        try:
            hedef=self.yol(path)
            if flags not in (os.O_RDONLY,os.O_WRONLY|os.O_CREAT|os.O_EXCL):
                return paramiko.SFTP_PERMISSION_DENIED
            fd=os.open(hedef,flags|os.O_NOFOLLOW,0o600)
        except OSError as exc:
            return paramiko.SFTPServer.convert_errno(exc.errno)
        handle=paramiko.SFTPHandle(flags)
        if flags==os.O_RDONLY:
            handle.readfile=os.fdopen(fd,'rb')
        else:
            handle.writefile=os.fdopen(fd,'wb')
        return handle

    def remove(self, path):
        try:
            self.yol(path).unlink()
            return paramiko.SFTP_OK
        except OSError as exc:
            return paramiko.SFTPServer.convert_errno(exc.errno)


class ParcaliSftp(paramiko.SFTPServer):
    def _write_all(self, veri):
        if len(veri)>3:
            # KEMGU'nun SFTP önekini birden çok SSH DATA ile toplaması gerekir.
            super()._write_all(veri[:3])
            super()._write_all(veri[3:])
        else:
            super()._write_all(veri)


def sunucu(s, host, dizin):
    baglanti, adres=s.accept()
    assert adres[0]=='127.0.0.1'
    with baglanti, paramiko.Transport(baglanti,server_sig_algs=False) as t:
        ayar=t.get_security_options()
        ayar.kex=('curve25519-sha256@libssh.org',)
        ayar.key_types=('ssh-ed25519',)
        ayar.ciphers=('aes128-ctr',)
        ayar.digests=('hmac-sha2-256',)
        t.add_server_key(host)
        t.set_subsystem_handler('sftp',ParcaliSftp,Dosyalar,dizin=dizin)
        hazir=threading.Event()
        t.start_server(event=hazir,server=Oturum(''))
        assert hazir.wait(20) and t.initial_kex_done, t.get_exception()
        t.join(timeout=120)
        assert not t.is_alive()


def aktar(c, p, havuz, s, host, dizin, cmd, beklenen):
    es=havuz.submit(sunucu,s,host,dizin)
    bas=c.ser.stat().st_size
    c.input(cmd)
    wait_for(p,lambda:'SSH parolası: '.encode() in c.ser.read_bytes()[bas:],seconds=30)
    once=time.monotonic()
    c.input(PAROLA)
    sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),seconds=120)
    sure=time.monotonic()-once
    es.result(timeout=10)
    assert beklenen.encode() in sonuc,sonuc
    return sure


def kos(w,derleyici):
    w.mkdir(parents=True,exist_ok=True)
    elf=w/'ssh.elf'
    veri=random.Random(37010).randbytes(49157)
    derle(derleyici,Path('test/kullanici/ssh.kem'),elf)
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb,nvme,sata=imajlar(w,{'ssh.elf':elf.read_bytes()},dosyalar={'sftp.bin':veri,'bos.bin':b''})
    with TemporaryDirectory(prefix='sftp-',dir=w) as gecici, ThreadPoolExecutor(max_workers=1) as havuz, socket.socket() as s:
        dizin=Path(gecici)
        anahtar=dizin/'host'
        subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',anahtar],check=True)
        host=paramiko.Ed25519Key(filename=str(anahtar))
        (dizin/'al.bin').write_bytes(veri)
        (dizin/'bos.bin').touch()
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
            on='ssh kopyala'
            yerel='/diskler/usb0p2'
            ozet=hashlib.sha256(veri).hexdigest()
            aktar(c,p,havuz,s,host,dizin,f'{on} al {hedef} al.bin {yerel}/aldi.bin','SFTP aktarılan bayt: 49157')
            assert ozet.encode() in komut(c,f'ozet sha256 {yerel}/aldi.bin')
            aktar(c,p,havuz,s,host,dizin,f'{on} gonder {hedef} {yerel}/veri/sftp.bin gonder.bin','SFTP aktarılan bayt: 49157')
            assert hashlib.sha256((dizin/'gonder.bin').read_bytes()).hexdigest()==ozet
            aktar(c,p,havuz,s,host,dizin,f'{on} al {hedef} bos.bin {yerel}/bosaldi.bin','SFTP aktarılan bayt: 0')
            assert hashlib.sha256(b'').hexdigest().encode() in komut(c,f'ozet sha256 {yerel}/bosaldi.bin')
            aktar(c,p,havuz,s,host,dizin,f'{on} gonder {hedef} {yerel}/veri/bos.bin bosgonder.bin','SFTP aktarılan bayt: 0')
            assert (dizin/'bosgonder.bin').read_bytes()==b''
            aktar(c,p,havuz,s,host,dizin,f'{on} al {hedef} yok.bin {yerel}/yokaldi.bin','SFTP uzak dosya bulunamadı')
            assert b'1\n' in komut(c,'echo $?')
            aktar(c,p,havuz,s,host,dizin,f'{on} al {hedef} bos.bin {yerel}/aldi.bin','SFTP yerel hedef dosya zaten var')
            assert ozet.encode() in komut(c,f'ozet sha256 {yerel}/aldi.bin')
            c.expected=c.output(); c.shutdown()
    print(f'SFTP QEMU OK parçalı çerçeve, al/gonder, boş dosya, hatalar, SHA-256 {ozet}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici)
