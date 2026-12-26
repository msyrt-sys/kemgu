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


def pin(acik, boy=32):
    return base64.b64decode(acik)[-boy:].hex()


def arm_tasima(adet):
    tasima = Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
    assert 'kul_rastgele_tohum()' in tasima
    # Tohumlar yalnız bu geçici QEMU imajında kullanılır.
    uretec = ["""küresel değişken arm_ssh_tohum_sira: tam32=0;
işlev kul_rastgele_kaynak() -> tam32 { ver 1; }
işlev kul_rastgele_tohum() -> sonuç<Dizi<dtam8>,metin> {
    değişken sira: tam32=0;
    güvensiz { arm_ssh_tohum_sira=arm_ssh_tohum_sira+1; sira=arm_ssh_tohum_sira; }
"""]
    for i in range(1, adet + 1):
        tohum = ','.join(f'{b} olarak dtam8' for b in secrets.token_bytes(32))
        uretec.append(f'    eğer sira=={i} {{ ver tamam([{tohum}]); }}')
    uretec.append('    ver hata("ARM SSH kâhin tohum sınırı");\n}')
    # Bağlama adımı `kul_` önekli işlevleri EL0 sayfasına (.user) taşır. Bu deney SSH'yi çekirdek kipinde
    # koşar: adı aynı bırakılırsa ilk tohum çağrısı EL1'de yürütülemeyen sayfaya dallanıp istisnayla ölür.
    metin = tasima + '\n' + '\n'.join(uretec)
    return metin.replace('kul_rastgele_', 'k37_rastgele_')


def qemu_argv(dizin, derleyici, kaynak):
    argv = arm_komutu(dizin, derleyici, kaynak)
    return [*argv, '-display', 'none', '-monitor', 'none', '-serial', 'stdio',
            '-netdev', 'user,id=n0', '-device', 'virtio-net-device,netdev=n0',
            '-global', 'virtio-mmio.force-legacy=false']


def kos(w, derleyici, sabotaj, p256=False):
    w.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='arm-ssh-', dir=w) as gecici, socket.socket() as s, ThreadPoolExecutor(max_workers=1) as havuz:
        dizin = Path(gecici)
        host = dizin / 'paramiko'
        paramiko_pin = pin(uret(host).split()[1])
        s.bind(('127.0.0.1', 0))
        s.listen(1)
        s.settimeout(25)
        with sshd(dizin, p256=p256) as (port, _, acik, _, log):
            openssh_pin = pin(acik, 65 if p256 else 32)
            yanlis_pin = f'{int(openssh_pin[-2:], 16) ^ 1:02x}'
            yanlis_pin = openssh_pin[:-2] + yanlis_pin
            sabitler = {
                'PARAMIKO_PORT': str(s.getsockname()[1]), 'PARAMIKO_PIN': paramiko_pin,
                'OPENSSH_PORT': str(port), 'OPENSSH_PIN': openssh_pin, 'YANLIS_PIN': yanlis_pin,
            }
            tasima = arm_tasima(3)
            if sabotaj:
                if p256:
                    once = "eğer y.konum==dizi_boyut(gercek_imza) { gecerli=p256_dogrula("
                    sonra = "o[0]=o[0]^sabitsüre_olustur(1 olarak dtam8);\n        " + once
                else:
                    once = 'ssh_metin("ssh-userauth")'
                    sonra = 'ssh_metin("ssh-uyumsuz")'
                assert tasima.count(once) == 1
                tasima = tasima.replace(once, sonra)
            konuk = Path(__file__).with_name('dalga37_arm_konuk.kem.in').read_text(encoding='utf-8')
            for ad, deger in sabitler.items():
                konuk = konuk.replace(f'@{ad}@', deger)
            kaynak = dizin / 'ssh_arm.kem'
            if p256:
                konuk = konuk.replace('"10.0.2.2"', '"10.0.2.100"')
            kaynak.write_text(tasima + '\n' + konuk, encoding='utf-8')
            argv = qemu_argv(dizin, derleyici, kaynak)
            if p256:
                ag = "user,id=n0,restrict=on," + ",".join(
                    f"guestfwd=tcp:10.0.2.100:{p}-cmd:nc -N 127.0.0.1 {p}"
                    for p in (s.getsockname()[1], port))
                argv[argv.index("user,id=n0")] = ag
            es = havuz.submit(sunucu, s, host, False, False)
            try:
                surec = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       check=True, timeout=65)
                (w / 'seri.log').write_bytes(surec.stdout)
            except subprocess.TimeoutExpired as exc:
                (w / 'seri.log').write_bytes(exc.stdout or b'')
                raise
            es.result(timeout=8)
            if p256:
                gunluk = log.read_bytes()
                assert b'kex: algorithm: ecdh-sha2-nistp256' in gunluk, gunluk
                assert b'kex: host key algorithm: ecdsa-sha2-nistp256' in gunluk, gunluk
    for imza in ('ARM SSH PARAMIKO OK', 'ARM SSH OPENSSH OK', 'ARM SSH KONAK RED', 'SUNUCU ANAHTARI DEĞİŞTİ'):
        assert imza.encode() in surec.stdout, (imza, surec.stdout)
    print('SSH ARM64 QEMU OK Paramiko AES-CTR, OpenSSH ChaCha20 ve değişen anahtar reddi', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    p.add_argument('--p256', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj, a.p256)
