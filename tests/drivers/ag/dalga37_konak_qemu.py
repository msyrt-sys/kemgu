"""İki farklı yerel anahtarla SSH known_hosts onayını QEMU'da doğrula."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import socket
import subprocess
from tempfile import TemporaryDirectory

from dalga37_ssh_qemu import boot, wait_for, komut, derle, imajlar, sunucu
from boru_kahin import BoruConsole


def kos(w, derleyici):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = w/'ssh_kex.kem'
    kaynak.write_bytes(Path('examples/drivers/ssh_kex.kem.in').read_bytes())
    elf = w/'ssh_kex.elf'
    derle(derleyici,kaynak,elf)
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb,nvme,sata = imajlar(w,{'ssh_kex.elf':elf.read_bytes()})
    with TemporaryDirectory(prefix='konak-',dir=w) as gecici, ThreadPoolExecutor(max_workers=1) as havuz, socket.socket() as s:
        anahtarlar = [Path(gecici)/ad for ad in ('ilk','ikinci')]
        for yol in anahtarlar:
            subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',yol],check=True)
        b64 = anahtarlar[0].with_suffix('.pub').read_text(encoding='ascii').split()[1]
        parmak = base64.b64encode(hashlib.sha256(base64.b64decode(b64)).digest()).rstrip(b'=')
        s.bind(('127.0.0.1',0))
        s.listen(1)
        s.settimeout(35)
        port=s.getsockname()[1]
        net=('-netdev','user,id=n0','-device','e1000,id=nic0,netdev=n0')
        with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli='max,+rdrand') as (q,p,seri):
            c=BoruConsole(w,q,p,seri)
            wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
            komut(c,'disa HOME=/ram')
            for onay, anahtar, rc in [('hayir',0,1),('evet',0,0),(None,0,0),(None,1,1)]:
                es=havuz.submit(sunucu,s,anahtarlar[anahtar],False,False)
                ilk=c.ser.stat().st_size
                c.input(f'ssh_kex 10.0.2.2 {port}')
                if onay:
                    istem='Anahtara güveniyorsanız evet yazın:'.encode()
                    wait_for(p,lambda:istem in c.ser.read_bytes()[ilk:],seconds=20)
                    c.input(onay)
                sonuc=wait_for(p,lambda:(data if (data:=c.ser.read_bytes()[ilk:]).endswith(b'KABUK_HAZIR\n') else None),
                               seconds=30)
                es.result(timeout=25)
                assert re.search(rb'\[ssh_kex\.elf pid=\d+ cikis='+str(rc).encode()+rb'\]',sonuc), sonuc
                assert (b'SHA256:'+parmak in sonuc) == bool(onay), sonuc
                if anahtar==1:
                    assert 'SUNUCU ANAHTARI DEĞİŞTİ'.encode() in sonuc, sonuc
            kayit=komut(c,'cat /ram/.ssh/known_hosts')
            assert f'[10.0.2.2]:{port} ssh-ed25519 {b64}'.encode() in kayit, kayit
            c.expected=c.output()
            c.shutdown()
    print('SSH QEMU OK known_hosts ret, onay, tekrar ve değişen anahtar')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici)
