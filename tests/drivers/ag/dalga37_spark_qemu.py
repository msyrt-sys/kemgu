"""Spark kılavuzundaki KEMGU açık anahtar kurulumunu yerel OpenSSH ile sına."""

import argparse
import base64
import hashlib
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from dalga37_kimlik_qemu import SshConsole
from dalga37_openssh_qemu import sshd
from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for
from dalga37_tani_qemu import bekle


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    programlar = {}
    for ad in ('ssh', 'ssh-anahtar'):
        kaynak = Path(f'test/kullanici/{ad}.kem')
        if sabotaj and ad == 'ssh-anahtar':
            kod = kaynak.read_text(encoding='utf-8')
            once = 'ssh_acik_anahtar_satiri(acik)'
            assert kod.count(once) == 1
            # Özel anahtar zaten yazıldı. .pub satırının anahtar baytını değiştir.
            kod = kod.replace('    eğer değil ssh_dosya_yeni(p,pub,',
                              '    acik[0]=acik[0]^(1 olarak dtam8);\n    eğer değil ssh_dosya_yeni(p,pub,')
            kaynak = w / kaynak.name
            kaynak.write_text(kod, encoding='utf-8')
        elf = w / f'{ad}.elf'
        derle(derleyici, kaynak, elf)
        programlar[elf.name] = elf.read_bytes()
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb, nvme, sata = imajlar(w, programlar)
    net = ('-netdev', 'user,id=n0', '-device', 'e1000,id=nic0,netdev=n0')
    with TemporaryDirectory(prefix='spark-', dir=w) as gecici:
        dizin = Path(gecici)
        with sshd(dizin) as (port, kullanici, host, _, log):
            yetki = dizin / 'authorized'
            with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, seri):
                c = SshConsole(w, q, p, seri)
                wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
                komut(c, 'disa HOME=/ram')
                sonuc = komut(c, 'ssh-anahtar uret')
                assert b'cikis=0' in sonuc, sonuc
                satir = komut(c, 'cat /ram/.ssh/id_ed25519.pub')
                acik = re.search(rb'^ssh-ed25519 [A-Za-z0-9+/=]+[^\r\n]*$', satir, re.M)
                assert acik is not None, satir
                hedef = f'{kullanici}@10.0.2.2:{port}'
                dogrula = f'ssh --dogrula -i /ram/.ssh/id_ed25519 {hedef}'
                parmak = base64.b64encode(hashlib.sha256(base64.b64decode(host)).digest()).rstrip(b'=')
                bas = c.ser.stat().st_size
                c.input(dogrula)
                istem = 'Anahtara güveniyorsanız evet yazın:'.encode()
                onay = wait_for(p, lambda: (b if istem in (b := c.ser.read_bytes()[bas:]) else None), seconds=25)
                assert b'SHA256:' + parmak in onay, onay
                c.input('evet')
                bekle(c, bas, 'SSH kimlik doğrulaması reddedildi', 1)

                with yetki.open('ab') as f:
                    f.write(acik[0] + b'\n')
                bas = c.ser.stat().st_size
                c.input(dogrula)
                sonuc = bekle(c, bas, 'SSH kimlik doğrulaması tamamlandı.', 0)
                assert istem not in sonuc
                assert b'Accepted publickey' in log.read_bytes()
                kayit = komut(c, 'cat /ram/.ssh/known_hosts')
                assert f'[10.0.2.2]:{port} ssh-ed25519 {host}'.encode() in kayit, kayit
                c.expected = c.output()
                c.shutdown()
    print('OpenSSH QEMU OK KEMGU .pub aktarımı, ilk güven ve tekrar doğrulama', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
