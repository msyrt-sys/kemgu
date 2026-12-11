"""ARM virtio-net konuğundan yerel Paramiko SFTP sunucusuna 8 MiB gönder."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import socket
import subprocess
from tempfile import TemporaryDirectory

import paramiko

from dalga37_arm_qemu import arm_tasima, pin, qemu_argv, uret
from dalga37_kimlik_qemu import KULLANICI, PAROLA
from dalga37_olcum import BOY, aktarim, bildir, girdi
from dalga37_sftp_qemu import sftp_mutasyon, sunucu


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='arm-olcum-', dir=w) as gecici, socket.socket() as s, ThreadPoolExecutor(max_workers=1) as havuz:
        dizin = Path(gecici)
        anahtar = dizin / 'host'
        parmak = pin(uret(anahtar).split()[1])
        host = paramiko.Ed25519Key(filename=str(anahtar))
        s.bind(('127.0.0.1', 0))
        s.listen(1)
        s.settimeout(30)
        moduller = Path('runtime/kullanici/x86_64')
        kanal = (moduller / 'kem_ssh_kanal.kem').read_text(encoding='utf-8').split('işlev ssh_terminal_boy(', 1)[0]
        kimlik = (moduller / 'kem_ssh_kimlik.kem').read_text(encoding='utf-8')
        kimlik = 'işlev ssh_kimlik_istegi(' + kimlik.split('işlev ssh_kimlik_istegi(', 1)[1].split('işlev ssh_parola_dogrula(', 1)[0]
        sftp = (moduller / 'kem_ssh_sftp.kem').read_text(encoding='utf-8')
        if sabotaj:
            sftp = sftp_mutasyon(sftp)
        ortak = Path(__file__).with_name('dalga37_arm_konuk.kem.in').read_text(encoding='utf-8')
        ortak = ortak.split('işlev ssh_arm_dene(', 1)[0]
        konuk = Path(__file__).with_name('dalga37_arm_olcum_konuk.kem.in').read_text(encoding='utf-8')
        for yer, deger in (('PORT', s.getsockname()[1]), ('PIN', parmak), ('KULLANICI', KULLANICI), ('PAROLA', PAROLA)):
            konuk = konuk.replace(f'@{yer}@', str(deger))
        kaynak = dizin / 'ssh_arm.kem'
        kaynak.write_text('\n'.join((aktarim(arm_tasima(3)), kanal, kimlik, sftp, ortak, konuk)), encoding='utf-8')
        argv = qemu_argv(dizin, derleyici, kaynak)
        es = havuz.submit(sunucu, s, host, dizin, False)
        surec = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True, timeout=300)
        (w / 'seri.log').write_bytes(surec.stdout)
        es.result(timeout=10)
        assert b'ARM SFTP OK' in surec.stdout, surec.stdout
        assert f'SFTP aktarılan bayt: {BOY}'.encode() in surec.stdout, surec.stdout
        ozet = sha256(girdi()).hexdigest()
        gercek = sha256((dizin / 'gonder.bin').read_bytes()).hexdigest()
        assert gercek == ozet, ('SFTP SHA-256', gercek, ozet)
        bildir('arm64', derleyici, surec.stdout, ozet)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
