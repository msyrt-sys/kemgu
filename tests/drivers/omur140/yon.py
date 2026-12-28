"""SSH kanalında tek baytlık gidiş dönüşler. İstemci ARM'de konakta, x86'da konukta."""
import argparse
import os
from pathlib import Path
import socket
from struct import unpack_from
from tempfile import TemporaryDirectory
from threading import Event
from time import sleep
from unittest.mock import patch

import paramiko

from ag104 import CEKIRDEK, IP, boot, cekirdek_derle, imajlar, kabuk_ac
from dalga37_yon_qemu import KULLANICI, Oturum, SshConsole, komut, uret, wait_for
from hazirla import ORTAK, degis, ASIL, ISINMA, KOK, UYG, surec_elf, zamanla
from olc import ISTEM, anlik, semboller
from sinir import sinirla

# ARM'de sayfalar ilk dokunuşta ayrılır. Her iki kipi de ilk üç
# SSH devrinin görüldüğü pencere kadar ısıt, ardından bin iş daha ölç.
ILK = ISINMA+1000


def aktar(w, q, c, t, kip, kaynak):
    arm = kaynak is not None
    if arm:
        ser, p = c.seri, c.surec
    else:
        ser, p = c.ser, c.p
    ilk = ser.stat().st_size
    hazir = 'yönlendirme portu hazır'.encode()
    sim = semboller(w/'ssh.elf')
    if arm:
        cek = semboller(Path('build/kem_os.elf'))
        pid = None
        kaynak.settimeout(30)
    else:
        cek = c.symbols
        wait_for(p, lambda: hazir in ser.read_bytes(), seconds=40)
        # İkinci süreç açılmadan tek SSH kaydını belirle.
        tablo = c.mem(c.symbols['kdl_dilim_tablo'], 8*272)
        kayit = [unpack_from('<2Q', tablo, i*272+160) for i in range(8)]
        pid, = (y[1] for y in kayit if y[0] in (1, 2, 5, 7, 8))
        c.input('baslat yanki')
    ch = t.accept(timeout=30)
    assert ch, ser.read_bytes()[ilk:]
    veriler = []
    with ch:
        ch.settimeout(30)
        for i in range(ILK+1001):
            if arm:
                kaynak.sendall(bytes([i % 256]))
            veri = ch.recv(1)
            assert veri == bytes([i % 256]), (i, veri, ser.read_bytes()[ilk:])
            if i >= ISINMA and (i-ISINMA) % 100 == 0:
                # İstek geldi, yanıt bekliyor. İstemcinin yığını hesaba girmez.
                if arm:
                    sleep(.03)
                v = anlik(w, q, cek, sim, None if arm else c, pid)
                if i >= ILK:
                    veriler.append((i-ILK, *v))
                print('ORNEK140' if i >= ILK else 'ISINMA140', 'ssh-L', kip, i, *v, flush=True)
            ch.sendall(bytes([255-veri[0]]))
            if arm:
                assert kaynak.recv(1) == bytes([255-veri[0]])
        if arm:
            ch.close()
            c.bekle(ISTEM)
            c.komut('sonuc', b'0\n')
        else:
            assert ch.recv(1) == b''
            ch.shutdown_write()
    if not arm:
        wait_for(p, lambda: b'YANKI140 OK' in ser.read_bytes()[ilk:], seconds=15)
    sinirla('ssh-L', kip, veriler, arm=arm)


def dene(w, tah, arm):
    ek = {}
    if arm:
        # Dalga 37 tek oturumluk konak tohumu. Yalnız bu geçici ELF'te
        # kullanılır, önbelleğe girmez. Üretim EL0'ında bu hizmet yoktur.
        from dalga37_arm_qemu import arm_tasima
        ek['ssh_ulasim'] = w/'ulasim.kem'
        ek['ssh_ulasim'].write_text(arm_tasima(1), encoding='utf-8', newline='')
        # ARM EL0 TCP girişinde sk_gelen_ayir yalnız harici paket alır.
        # Yerel istemci soketini QEMU içinden konaktaki ölçere bağla.
        yon = (ORTAK/'kem_ssh_yon.kem').read_text(encoding='utf-8')
        yon = degis(yon, 'ssh_yon_kabul(s,l,p)', 'istemci140()')
        yon += f"""
işlev istemci140() -> sonuç<tam64,metin> {{
    değişken fd: tam64=kag_ad_ile_bagla("{IP}",9002,1);
    eğer fd<0 {{ ver hata("Ölçüm istemcisi açılamadı"); }}
    ver tamam(fd);
}}
"""
        ek['ssh_yon'] = w/'yon.kem'
        ek['ssh_yon'].write_text(yon, encoding='utf-8', newline='')
    kip = 'tahliye' if tah else 'yalin'
    with patch.object(surec_elf, 'TAHLIYELI', {'ssh'} if tah else set()), \
         patch.object(surec_elf, 'ir_nesne', zamanla if tah else ASIL), \
         patch.dict(os.environ, KEMGU_ELF_ONBELLEK='0'):
        surec_elf.derle('build/codegen', UYG/'ssh.kem', w/'ssh.elf', arm=arm, **ek)
    if not arm:
        (w/'yanki.kem').write_bytes((KOK/'yanki.kem.in').read_bytes()+
                                    f'\nsabit SON140: tam64={ILK+1001};\n'.encode())
        surec_elf.derle('build/codegen', w/'yanki.kem', w/'yanki.elf', arm=arm)
    h = uret(w/'host').split()[1]
    acik = uret(w/'client').split()[1]
    dosya = {f.name: f.read_bytes() for f in w.glob('*.elf')}
    with socket.socket() as sun, socket.socket() as besle:
        sun.bind(('127.0.0.1', 0))
        sun.listen(1)
        sun.settimeout(40)
        yon = f'user,id=n0,restrict=on,guestfwd=tcp:{IP}:2022-cmd:nc -N 127.0.0.1 {sun.getsockname()[1]}'
        if arm:
            besle.bind(('127.0.0.1', 0))
            besle.listen(1)
            besle.settimeout(30)
            yon += f',guestfwd=tcp:{IP}:9002-cmd:nc -N 127.0.0.1 {besle.getsockname()[1]}'
            img = Path('build/kem_os.img').resolve()
            net = ('-netdev', yon, '-device', 'virtio-net-device,netdev=n0')
            anahtar = f'[{IP}]:2022 ssh-ed25519 {h}\n'.encode()
            veri = {'bin': dosya, 'veri': {'client': (w/'client').read_bytes()},
                    '.ssh': {'known_hosts': anahtar}}
            with kabuk_ac(w/'vm', img, dosyalar=veri, ag=net, ek=('-no-reboot',)) as (c, q, _):
                c.komut('disa HOME=/ev')
                c.yaz(f'baslat ssh -L 27931:127.0.0.1:9001 -i /ev/veri/client {KULLANICI}@{IP}:2022\n'.encode())
                try:
                    karsila(w, q, c, sun, acik, kip, besle)
                except Exception:
                    print(c.seri.read_bytes()[-400:])
                    raise
            return
        cekirdek_derle(w, 'build/codegen', CEKIRDEK)
        usb, nvme, sata = imajlar(w, dosya, dosyalar={'client': (w/'client').read_bytes()})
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
            karsila(w, q, c, sun, acik, kip)


def karsila(w, q, c, sun, acik, kip, besle=None):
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
        if besle:
            kaynak, adres = besle.accept()
            with kaynak:
                assert adres[0] == '127.0.0.1'
                aktar(w, q, c, t, kip, kaynak)
        else:
            aktar(w, q, c, t, kip, None)
        assert len(durum.istekler) == 1 and durum.istekler[0][1] == durum.hedef


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mimari', choices=('aarch64', 'x86_64'), nargs='?', default='x86_64')
    a = p.parse_args()
    for tah in (False, True):
        with TemporaryDirectory(dir='build', prefix='y140-') as tmp:
            dene(Path(tmp).resolve(), tah, a.mimari == 'aarch64')
