"""OpenSSH'nin P-256 anahtar değişimi ve ECDSA sunucu anahtarı kâhini."""

import argparse
import base64
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from dalga37_kimlik_qemu import SshConsole
from dalga37_openssh_qemu import sshd
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for
from dalga37_tani_qemu import bekle


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    ulasim = None
    if sabotaj:
        ulasim = w/'kem_ssh_p256_sabotaj.kem'
        kod = Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
        once = 'eğer y.konum==dizi_boyut(gercek_imza) { gecerli=p256_dogrula('
        assert kod.count(once) == 1
        ulasim.write_text(kod.replace(once, '''o[0]=o[0]^sabitsüre_olustur(1 olarak dtam8);
        '''+once),encoding='utf-8')
    elf = w/'ssh.elf'
    derle(derleyici, Path('test/kullanici/ssh.kem'), elf, ssh_ulasim=ulasim)
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem',
    })
    net = ('-netdev','user,id=n0','-device','e1000,id=nic0,netdev=n0')
    with TemporaryDirectory(prefix='p256-',dir=w) as gecici:
        ilk=Path(gecici)/'ilk'
        ilk.mkdir()
        with sshd(ilk,p256=True) as (port,user,host,client,log):
            usb,nvme,sata=imajlar(w,{elf.name:elf.read_bytes()},dosyalar={'client':client})
            with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli='max,+rdrand') as (q,p,seri):
                c=SshConsole(w,q,p,seri)
                wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
                komut(c,'disa HOME=/ram')
                hedef=f'{user}@10.0.2.2:{port}'
                komut(c,f'disa HEDEF={hedef}')
                istek='ssh --dogrula -i /diskler/usb0p2/veri/client $HEDEF'
                bas=c.ser.stat().st_size
                c.input(istek)
                istem='Anahtara güveniyorsanız evet yazın:'.encode()
                def onay():
                    veri=c.ser.read_bytes()[bas:]
                    assert not veri.endswith(b'KABUK_HAZIR\n'),veri
                    return veri if istem in veri else None
                sonuc=wait_for(p,onay,seconds=35)
                parmak=base64.b64encode(sha256(base64.b64decode(host)).digest()).rstrip(b'=')
                assert b'SHA256:'+parmak in sonuc,sonuc
                c.input('evet')
                bekle(c,bas,'SSH kimlik doğrulaması tamamlandı.',0)
                kayit=komut(c,'cat /ram/.ssh/known_hosts')
                assert f'[10.0.2.2]:{port} ecdsa-sha2-nistp256 {host}'.encode() in kayit
                bas=c.ser.stat().st_size
                c.input(istek)
                assert istem not in bekle(c,bas,'SSH kimlik doğrulaması tamamlandı.',0)
                gunluk=log.read_bytes()
                assert b'kex: algorithm: ecdh-sha2-nistp256' in gunluk,gunluk
                assert b'kex: host key algorithm: ecdsa-sha2-nistp256' in gunluk,gunluk
                assert b'Accepted publickey' in gunluk,gunluk
                c.expected=c.output()
                c.shutdown()
    print('OpenSSH QEMU OK ecdh-sha2-nistp256, ecdsa-sha2-nistp256, SHA256 ve known_hosts',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici,a.sabotaj)
