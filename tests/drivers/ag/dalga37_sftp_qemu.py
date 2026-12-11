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

import paramiko

from dalga37_kimlik_qemu import KULLANICI, PAROLA, Kimlik, SshConsole
from dalga37_olcum import aktarim, bildir, girdi
from dalga37_ssh_qemu import SayimliAktarim, boot, derle, imajlar, komut, wait_for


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


def sunucu(s, host, dizin, parcali=True, yenile=False):
    baglanti, adres=s.accept()
    assert adres[0]=='127.0.0.1'
    with baglanti, SayimliAktarim(baglanti,server_sig_algs=False) as t:
        ayar=t.get_security_options()
        ayar.kex=('curve25519-sha256@libssh.org',)
        ayar.key_types=('ssh-ed25519',)
        ayar.ciphers=('aes128-ctr',)
        ayar.digests=('hmac-sha2-256',)
        t.add_server_key(host)
        t.set_subsystem_handler('sftp',ParcaliSftp if parcali else paramiko.SFTPServer,Dosyalar,dizin=dizin)
        if yenile:
            t.packetizer.REKEY_BYTES=32768
        hazir=threading.Event()
        t.start_server(event=hazir,server=Oturum(''))
        assert hazir.wait(20) and t.initial_kex_done, t.get_exception()
        t.join(timeout=120 if parcali else 300)
        assert not t.is_alive()
        return t.yeni_anahtarlar


def aktar(c, p, havuz, s, host, dizin, cmd, beklenen, *, parcali=True, yenile=False):
    es=havuz.submit(sunucu,s,host,dizin,parcali,yenile)
    bas=c.ser.stat().st_size
    c.input(cmd)
    wait_for(p,lambda:'SSH parolası: '.encode() in c.ser.read_bytes()[bas:],seconds=30)
    c.input(PAROLA)
    sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),
                   seconds=120 if parcali else 300)
    anahtar_sayisi=es.result(timeout=10)
    assert beklenen.encode() in sonuc,(sonuc, (dizin/'gonder.bin').stat().st_size if (dizin/'gonder.bin').exists() else None)
    if yenile:
        assert anahtar_sayisi>=2, anahtar_sayisi
    return sonuc


def sftp_mutasyon(metin):
    once='ssh_dize_ekle(b,ssh_kopya(s.tampon,a olarak tam32));'
    assert metin.count(once)==1
    return metin.replace(once, '''değişken veri: Dizi<dtam8> =ssh_kopya(s.tampon,a olarak tam32);
        veri[0]=veri[0]^(1 olarak dtam8);
        ssh_dize_ekle(b,veri);''')


def kos(w,derleyici,olcum=False,sabotaj=False):
    w.mkdir(parents=True,exist_ok=True)
    elf=w/'ssh.elf'
    veri=girdi() if olcum else random.Random(37010).randbytes(49157)
    sftp=None
    if sabotaj:
        sftp=w/'kem_ssh_sftp_sabotaj.kem'
        metin=Path('runtime/kullanici/x86_64/kem_ssh_sftp.kem').read_text(encoding='utf-8')
        sftp.write_text(sftp_mutasyon(metin),encoding='utf-8')
    ulasim=None
    kaynak=Path('test/kullanici/ssh.kem')
    if olcum:
        ulasim=w/'kem_ssh_olcum_ulasim.kem'
        metin=Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
        ulasim.write_text(aktarim(metin),encoding='utf-8')
        komut_kodu=kaynak.read_text(encoding='utf-8')
        once='r=ssh_sftp_aktar(&değişken s,al,sis_argv(argv,i+2),sis_argv(argv,i+3));'
        assert komut_kodu.count(once)==1
        kaynak=w/kaynak.name
        kaynak.write_text(komut_kodu.replace(once,'ssh_olcum_baslat(); '+once+' ssh_olcum_goster();'),encoding='utf-8')
    derle(derleyici,kaynak,elf,ssh_ulasim=ulasim,ssh_sftp=sftp)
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
            komut(c,f'disa HEDEF={hedef}')
            on='ssh kopyala'
            yerel='/diskler/usb0p2'
            ozet=hashlib.sha256(veri).hexdigest()
            if olcum:
                seri_olcum=aktar(c,p,havuz,s,host,dizin,f'{on} gonder {hedef} {yerel}/veri/sftp.bin gonder.bin',
                           f'SFTP aktarılan bayt: {len(veri)}',parcali=False)
                gercek=hashlib.sha256((dizin/'gonder.bin').read_bytes()).hexdigest()
                assert gercek==ozet, ('SFTP SHA-256',gercek,ozet)
                bildir('x86_64',derleyici,seri_olcum,ozet)
                c.expected=c.output()
                c.shutdown()
                return
            aktar(c,p,havuz,s,host,dizin,'ssh kopyala al $HEDEF al.bin /diskler/usb0p2/aldi.bin',
                  'SFTP aktarılan bayt: 49157',yenile=True)
            assert ozet.encode() in komut(c,f'ozet sha256 {yerel}/aldi.bin')
            aktar(c,p,havuz,s,host,dizin,'ssh kopyala gonder $HEDEF /diskler/usb0p2/veri/sftp.bin gonder.bin',
                  'SFTP aktarılan bayt: 49157',yenile=True)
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
    p.add_argument('--olcum',action='store_true')
    p.add_argument('--sabotaj',action='store_true')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici,a.olcum,a.sabotaj)
