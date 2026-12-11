"""ARM64 QEMU üzerinde ortak SSH aktarımını iki yerel sunucuyla sına."""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import secrets
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

from dalga37_openssh_qemu import sshd, uret
from dalga37_ssh_qemu import sunucu

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kripto'))
from dalga36_kripto_kahin import arm_komutu


def pin(acik):
    return base64.b64decode(acik)[-32:].hex()


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='arm-ssh-', dir=w) as gecici, socket.socket() as s, ThreadPoolExecutor(max_workers=1) as havuz:
        dizin = Path(gecici)
        host = dizin / 'paramiko'
        paramiko_pin = pin(uret(host).split()[1])
        s.bind(('127.0.0.1', 0))
        s.listen(1)
        s.settimeout(25)
        with sshd(dizin) as (port, _, acik, _, _):
            sabitler = {
                'PARAMIKO_PORT': str(s.getsockname()[1]), 'PARAMIKO_PIN': paramiko_pin,
                'OPENSSH_PORT': str(port), 'OPENSSH_PIN': pin(acik), 'YANLIS_PIN': paramiko_pin,
            }
            tasima = Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
            ithal = 'kullan drivers::kripto::rastgele_x86::{ rastgele_x86_tohum, rastgele_x86_kaynak };'
            assert tasima.count(ithal) == 1
            # Tohumlar yalnız bu geçici QEMU imajında kullanılır.
            uretec = '''
işlev rastgele_x86_kaynak() -> tam32 { ver 1; }
işlev rastgele_x86_tohum() -> sonuç<Dizi<dtam8>,metin> {
    değişken g: Dizi<dtam8> = [@TOHUM@];
    ver tamam(g);
}
'''
            # Ayrı bağlantılarda dahi aynı test tohumu kullanılmasın.
            tohumlar = [','.join(f'{b} olarak dtam8' for b in secrets.token_bytes(32)) for _ in range(3)]
            uretec = ('küresel değişken arm_ssh_tohum_sira: tam32=0;\n' +
                       uretec.replace('    değişken g:', '''    değişken sira: tam32=0;
    güvensiz { arm_ssh_tohum_sira=arm_ssh_tohum_sira+1; sira=arm_ssh_tohum_sira; }
    eğer sira==1 { ver tamam([''' + tohumlar[0] + ''']); }
    eğer sira==2 { ver tamam([''' + tohumlar[1] + ''']); }
    değişken g:''').replace('@TOHUM@', tohumlar[2]))
            tasima = tasima.replace(ithal, uretec)
            if sabotaj:
                once = 'ssh_metin("ssh-userauth")'
                assert tasima.count(once) == 1
                tasima = tasima.replace(once, 'ssh_metin("ssh-uyumsuz")')
            konuk = Path(__file__).with_name('dalga37_arm_konuk.kem.in').read_text(encoding='utf-8')
            for ad, deger in sabitler.items():
                konuk = konuk.replace(f'@{ad}@', deger)
            kaynak = dizin / 'ssh_arm.kem'
            kaynak.write_text(tasima + '\n' + konuk, encoding='utf-8')
            argv = arm_komutu(dizin, derleyici, kaynak)
            argv[argv.index('-cpu') + 1] = 'max'
            es = havuz.submit(sunucu, s, host, False, False)
            try:
                surec = subprocess.run([*argv, '-display', 'none', '-monitor', 'none', '-serial', 'stdio',
                                        '-netdev', 'user,id=n0', '-device', 'virtio-net-device,netdev=n0',
                                        '-global', 'virtio-mmio.force-legacy=false'],
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True, timeout=65)
                (w / 'seri.log').write_bytes(surec.stdout)
            except subprocess.TimeoutExpired as exc:
                (w / 'seri.log').write_bytes(exc.stdout or b'')
                raise
            es.result(timeout=8)
    for imza in ('ARM SSH PARAMIKO OK', 'ARM SSH OPENSSH OK', 'ARM SSH KONAK RED', 'SUNUCU ANAHTARI DEĞİŞTİ'):
        assert imza.encode() in surec.stdout, (imza, surec.stdout)
    print('SSH ARM64 QEMU OK Paramiko AES-CTR, OpenSSH ChaCha20 ve değişen anahtar reddi', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
