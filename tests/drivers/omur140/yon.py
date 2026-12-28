"""x86_64'te gerçek ssh -L ve aynı konukta tek baytlık gidiş dönüşler."""
import os
from pathlib import Path
import socket
from struct import unpack_from
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch

import paramiko

from ag104 import CEKIRDEK, IP, boot, cekirdek_derle, imajlar
from dalga37_yon_qemu import KULLANICI, Oturum, SshConsole, komut, uret, wait_for
from hazirla import ASIL, ISINMA, KOK, UYG, surec_elf, zamanla
from olc import anlik, semboller
from sinir import sinirla


def aktar(w, q, c, t, kip):
    ilk = c.ser.stat().st_size
    wait_for(c.p, lambda: 'yönlendirme portu hazır'.encode() in c.ser.read_bytes(), seconds=40)
    # İkinci süreç açılmadan tek SSH kaydını belirle.
    tablo = c.mem(c.symbols['kdl_dilim_tablo'], 8*272)
    kayit = [unpack_from('<2Q', tablo, i*272+160) for i in range(8)]
    pid, = (y[1] for y in kayit if y[0] in (1, 2, 5, 7, 8))
    sim = semboller(w/'ssh.elf')
    c.input('baslat yanki')
    ch = t.accept(timeout=30)
    assert ch, c.ser.read_bytes()[ilk:]
    veriler = []
    with ch:
        ch.settimeout(30)
        for i in range(ISINMA+1001):
            veri = ch.recv(1)
            assert veri == bytes([i % 256]), (i, veri, c.ser.read_bytes()[ilk:])
            if i >= ISINMA and (i-ISINMA) % 100 == 0:
                # İstek geldi, yanıt bekliyor. İstemcinin yığını hesaba girmez.
                v = anlik(w, q, c.symbols, sim, c, pid)
                veriler.append((i-ISINMA, *v))
                print('ORNEK140 ssh-L', kip, i, *v, flush=True)
            ch.sendall(bytes([255-veri[0]]))
        assert ch.recv(1) == b''
        ch.shutdown_write()
    wait_for(c.p, lambda: b'YANKI140 OK' in c.ser.read_bytes()[ilk:], seconds=15)
    sinirla('ssh-L', kip, veriler)


def dene(w, tah):
    kip = 'tahliye' if tah else 'yalin'
    with patch.object(surec_elf, 'TAHLIYELI', {'ssh'} if tah else set()), \
         patch.object(surec_elf, 'ir_nesne', zamanla if tah else ASIL), \
         patch.dict(os.environ, KEMGU_ELF_ONBELLEK='0'):
        surec_elf.derle('build/codegen', UYG/'ssh.kem', w/'ssh.elf')
    (w/'yanki.kem').write_bytes((KOK/'yanki.kem.in').read_bytes()+
                                f'\nsabit SON140: tam64={ISINMA+1001};\n'.encode())
    surec_elf.derle('build/codegen', w/'yanki.kem', w/'yanki.elf')
    cekirdek_derle(w, 'build/codegen', CEKIRDEK)
    h = uret(w/'host').split()[1]
    acik = uret(w/'client').split()[1]
    dosya = {f.name: f.read_bytes() for f in (w/'ssh.elf', w/'yanki.elf')}
    usb, nvme, sata = imajlar(w, dosya, dosyalar={'client': (w/'client').read_bytes()})
    with socket.socket() as sun:
        sun.bind(('127.0.0.1', 0))
        sun.listen(1)
        sun.settimeout(40)
        yon = f'user,id=n0,restrict=on,guestfwd=tcp:{IP}:2022-cmd:nc -N 127.0.0.1 {sun.getsockname()[1]}'
        net = ('-netdev', yon, '-device', 'e1000,id=nic0,netdev=n0')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, ser):
            c = SshConsole(w, q, p, ser)
            wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3)
            komut(c, 'disa HOME=/ram')
            komut(c, 'mkdir /ram/.ssh')
            komut(c, 'bagla yaz usb0p2')
            komut(c, f'yaz /ram/.ssh/known_hosts [{IP}]:2022 ssh-ed25519 {h}')
            komut(c, f'disa HEDEF={KULLANICI}@{IP}:2022')
            komut(c, 'disa YON=27931:127.0.0.1:9001')
            c.input('ssh -L $YON -i /diskler/usb0p2/veri/client $HEDEF &')
            bag, adres = sun.accept()
            assert adres[0] == '127.0.0.1'
            durum = Oturum(acik, ('127.0.0.1', 9001))
            with bag, paramiko.Transport(bag, server_sig_algs=False) as t:
                ayar = t.get_security_options()
                ayar.kex = ('curve25519-sha256@libssh.org',)
                ayar.key_types = ('ssh-ed25519',)
                ayar.ciphers = ('aes128-ctr',)
                ayar.digests = ('hmac-sha2-256',)
                t.add_server_key(paramiko.Ed25519Key(filename=str(w/'host')))
                hazir = Event()
                t.start_server(event=hazir, server=durum)
                assert hazir.wait(30) and t.initial_kex_done, t.get_exception()
                aktar(w, q, c, t, kip)
                assert len(durum.istekler) == 1 and durum.istekler[0][1] == durum.hedef


if __name__ == '__main__':
    for tah in (False, True):
        with TemporaryDirectory(dir='build', prefix='y140-') as tmp:
            dene(Path(tmp).resolve(), tah)
