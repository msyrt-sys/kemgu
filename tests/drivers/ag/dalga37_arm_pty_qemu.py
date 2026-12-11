"""ARM64 üzerinde açık anahtarlı SSH, PTY ve window-change için OpenSSH kâhini."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from cryptography.hazmat.primitives import serialization

from dalga37_arm_qemu import arm_tasima, pin, qemu_argv
from dalga37_openssh_qemu import sshd


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    moduller = Path('runtime/kullanici/x86_64')
    kanal = (moduller/'kem_ssh_kanal.kem').read_text(encoding='utf-8')
    kanal = (kanal.split('işlev ssh_ekran_boyutu(', 1)[0] + 'işlev ssh_pty(' +
             kanal.split('işlev ssh_pty(', 1)[1].split('işlev ssh_ortam_gonder(', 1)[0])
    if sabotaj:
        once = 'ssh_dort(v,sut olarak tam32);'
        assert kanal.count(once) == 1
        kanal = kanal.replace(once, 'ssh_dort(v,(sut+1) olarak tam32);')
    kimlik = (moduller/'kem_ssh_kimlik.kem').read_text(encoding='utf-8')
    ithal = kimlik.split('yapı SshHedef', 1)[0]
    kimlik = ('işlev ssh_kimlik_istegi(' + kimlik.split('işlev ssh_kimlik_istegi(', 1)[1].split('işlev ssh_parola_dogrula(', 1)[0] +
              'işlev ssh_acik_istek(' + kimlik.split('işlev ssh_acik_istek(', 1)[1].split('yapı SshAnahtarBellek', 1)[0])
    ortak = Path(__file__).with_name('dalga37_arm_konuk.kem.in').read_text(encoding='utf-8')
    ortak = ortak.split('işlev ssh_arm_dene(',1)[0]
    tuslar = b'\x1b[A\x03' + 'Ağaç İş'.encode() + b'\r'
    konuk = Path(__file__).with_name('dalga37_arm_pty_konuk.kem.in').read_text(encoding='utf-8')
    with TemporaryDirectory(prefix='arm-pty-',dir=w) as gecici:
        dizin=Path(gecici)
        with sshd(dizin) as (port, kullanici, host, client, log):
            anahtar=serialization.load_ssh_private_key(client,password=None)
            tohum=anahtar.private_bytes(serialization.Encoding.Raw,serialization.PrivateFormat.Raw,serialization.NoEncryption())
            sabitler = {
                'PORT':str(port), 'PIN':pin(host), 'KULLANICI':kullanici,
                'TOHUM':','.join(f'sabitsüre_olustur({b} olarak dtam8)' for b in tohum),
                'TUSLAR':','.join(f'{b} olarak dtam8' for b in tuslar+b'q'),
            }
            for ad,deger in sabitler.items():
                konuk=konuk.replace(f'@{ad}@',deger)
            kaynak=dizin/'ssh_pty.kem'
            kaynak.write_text('\n'.join((arm_tasima(3),ithal,kimlik,kanal,ortak,konuk)),encoding='utf-8')
            surec=subprocess.run(qemu_argv(dizin,derleyici,kaynak),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                 check=True,timeout=65)
            (w/'seri.log').write_bytes(surec.stdout)
            assert b'ARM SSH PTY OK' in surec.stdout,(surec.stdout,log.read_bytes())
            assert (dizin/'pty').read_text(encoding='ascii')=="('xterm-256color', (50, 160, 1280, 800))"
            assert (dizin/'winch').read_text(encoding='ascii')=='(24, 80, 640, 384)'
            assert (dizin/'tuslar').read_bytes()==tuslar
    print('SSH ARM64 QEMU OK Ed25519 kullanıcı kimliği, PTY, terminal boyutu ve UTF-8 tuşları',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    a=p.parse_args()
    kos(a.dizin.resolve(),a.derleyici,a.sabotaj)
