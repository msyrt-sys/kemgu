"""QEMU kullanıcı ELF'ini yalnız loopback'teki SSH anahtar değişimiyle karşılaştır."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import re
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from ag_arac_kahin import komut
from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def sshd_hazirla(w, sifre):
    sshd = shutil.which('sshd')
    assert sshd, 'Konakta sshd yok'
    key = w / 'kahin_ed25519'
    if not key.exists():
        subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',key], check=True)
    ayar = w / 'sshd_config'
    ayar.write_text(f'ListenAddress 127.0.0.1\nHostKey {key}\nLogLevel DEBUG3\n'
        'KexAlgorithms curve25519-sha256\nHostKeyAlgorithms ssh-ed25519\n'
        f'Ciphers {sifre}\nMACs hmac-sha2-256\nPasswordAuthentication no\n'
        'KbdInteractiveAuthentication no\nAllowAgentForwarding no\n'
        'AllowTcpForwarding no\nPermitTunnel no\n')
    subprocess.run([sshd,'-t','-f',ayar], check=True)
    anahtar = base64.b64decode(key.with_suffix('.pub').read_text().split()[1])[-32:]
    return sshd, ayar, anahtar.hex()


def es(dinleyici, sshd, ayar, w, adet, sabotaj):
    for i in range(adet):
        conn, adres = dinleyici.accept()
        assert adres[0]=='127.0.0.1'
        with conn, (w / f'sshd-{i}.log').open('w') as log:
            subprocess.run([sshd,'-i','-e','-f',ayar], stdin=conn, stdout=conn, stderr=log, timeout=25)
        metin = (w / f'sshd-{i}.log').read_text()
        assert 'Remote protocol version 2.0, remote software version KEMGU_36' in metin, metin
        assert 'SSH2_MSG_KEXINIT received' in metin, metin
        assert 'kex: algorithm: curve25519-sha256' in metin, metin
        assert 'send packet: type 31' in metin or 'SSH2_MSG_KEX_ECDH_REPLY sent' in metin, metin
        if i==0 and not sabotaj:
            assert 'receive packet: type 5' in metin and 'send packet: type 6' in metin, metin


def kos(w, derleyici, sabotaj, sifre):
    w.mkdir(parents=True,exist_ok=True)
    kaynak = Path('examples/drivers/ssh_kex.kem.in').read_text(encoding='utf-8')
    ulasim_kopya = None
    if sabotaj:
        ulasim_kopya = w/'kem_ssh_ulasim.kem'
        ulasim = Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
        once = 'ssh_dize_ekle(h,acik); ssh_dize_ekle(h,q);'
        sonra = 'ssh_dize_ekle(h,q); ssh_dize_ekle(h,acik);'
        assert ulasim.count(once)==1
        ulasim_kopya.write_text(ulasim.replace(once,sonra),encoding='utf-8')
    kopya = w/'ssh_kex.kem'
    kopya.write_text(kaynak)
    elf = w/'ssh_kex.elf'
    derle(derleyici,kopya,elf,ssh_ulasim=ulasim_kopya)
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={**os.environ,
        'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),'UEFI_YALNIZ_DERLE':'1',
        'UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem'})
    usb,nvme,sata = imajlar(w,{'ssh_kex.elf':elf.read_bytes()})
    with TemporaryDirectory(prefix='sshd-',dir=w) as sshd_dizin, socket.socket() as s, \
            ThreadPoolExecutor(max_workers=1) as havuz:
        sshd, ayar, pin = sshd_hazirla(Path(sshd_dizin),sifre)
        s.bind(('127.0.0.1',0)); s.listen(2); s.settimeout(40)
        port = s.getsockname()[1]
        es_is = havuz.submit(es,s,sshd,ayar,w,1 if sabotaj else 2,sabotaj)
        net = ('-netdev','user,id=n0','-device','e1000,id=nic0,netdev=n0')
        with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli='max,+rdrand') as (q,p,seri):
            c = SurecConsole(w,q,p,seri)
            wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
            yardim = komut(c,'ssh_kex --yardim')
            assert b'ssh_kex <ipv4> <port> [ed25519-acik-anahtar-hex]' in yardim, yardim
            # Klavyeyle girilen komutun noktalama ve sayılarını gerçek kabuk ayrıştırır.
            sonuc = komut(c,f'ssh_kex 10.0.2.2 {port} {pin}',sure=40)
            assert b'SSH curve25519-sha256 ed25519 dogrulandi' in sonuc, sonuc
            assert re.search(rb'\[ssh_kex\.elf pid=\d+ cikis=0\]',sonuc), sonuc
            yanlis = ('0' if pin[0]!='0' else '1')+pin[1:]
            red = komut(c,f'ssh_kex 10.0.2.2 {port} {yanlis}',sure=40)
            assert 'SSH SUNUCU ANAHTARI DEĞİŞTİ'.encode() in red, red
            assert re.search(rb'\[ssh_kex\.elf pid=\d+ cikis=1\]',red), red
            c.expected = c.output()
            c.shutdown()
        es_is.result(timeout=25)
    print('SSH QEMU OK OpenSSH sürüm/KEXINIT/X25519, Ed25519 imzası ve yanlış anahtar reddi')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    p.add_argument('--sifre', choices=('aes128-ctr','chacha20-poly1305@openssh.com'), default='aes128-ctr')
    a = p.parse_args()
    kos(a.dizin.resolve(),a.derleyici,a.sabotaj,a.sifre)
