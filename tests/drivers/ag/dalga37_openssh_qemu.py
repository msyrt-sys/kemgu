"""KEMGU SSH terminalini yerel OpenSSH ForceCommand kâhinine karşı sına."""
import argparse
from contextlib import contextmanager
import getpass
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for
from dalga37_kimlik_qemu import SshConsole
from psf_kahin import font_yukle, glif_ciz, screendump

def uret(yol):
    subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',yol],check=True)
    return yol.with_suffix('.pub').read_text(encoding='ascii').strip()

@contextmanager
def sshd(w):
    host=w/'host'
    h=uret(host).split()[1]
    client=w/'client'
    (w/'authorized').write_text(uret(client)+'\n',encoding='ascii')
    echo=w/'zorunlu.py'
    echo.write_text('''import fcntl, os, struct, sys, termios, tty
from pathlib import Path
w=Path(__file__).parent
tty.setraw(0)
boy=struct.unpack("HHHH",fcntl.ioctl(0,termios.TIOCGWINSZ,bytes(8)))
(w/"pty").write_text(str((os.environ.get("TERM"),boy)),encoding="ascii")
os.write(1,bytes([27])+b"[HANA EKRAN"+bytes([27])+b"[?1049h"+bytes([27])+b"[2J"+bytes([27])+b"[H"+bytes([27])+b"[31m"+"Ağaç İş".encode()+bytes([27])+b"[0m")
girdi=bytearray()
while not girdi.endswith(bytes([13])):
    b=os.read(0,1)
    if not b: sys.exit(1)
    girdi+=b
    if girdi==bytes([27])+b"[A":
        (w/"ok").touch()
(w/"tuslar").write_bytes(girdi)
os.write(1,bytes([27])+b"[?1049l")
if os.read(0,1)!=b"q": sys.exit(1)
''',encoding='utf-8')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    user=getpass.getuser()
    conf=w/'sshd_config'
    conf.write_text(f'''Port {port}
ListenAddress 127.0.0.1
HostKey {host}
PidFile {w/'sshd.pid'}
AuthorizedKeysFile {w/'authorized'}
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
PermitUserEnvironment no
PermitUserRC no
AuthenticationMethods publickey
AllowUsers {user}
StrictModes no
AllowAgentForwarding no
AllowTcpForwarding no
PermitTunnel no
X11Forwarding no
UseDNS no
ForceCommand {sys.executable} {echo}
KexAlgorithms curve25519-sha256
HostKeyAlgorithms ssh-ed25519
Ciphers chacha20-poly1305@openssh.com
LogLevel VERBOSE
''',encoding='utf-8')
    log=w/'sshd.log'
    with log.open('w') as l:
        p=subprocess.Popen(['/usr/sbin/sshd','-D','-e','-f',conf],stderr=l)
        try:
            son=time.monotonic()+10
            while b'Server listening on 127.0.0.1' not in log.read_bytes():
                if p.poll() is not None or time.monotonic()>son:
                    raise RuntimeError(log.read_text(encoding='utf-8'))
                time.sleep(0.02)
            yield port,user,h,client.read_bytes(),log
        finally:
            if p.poll() is None:
                p.terminate()
            p.wait(timeout=10)

def satir(c,metin,on,arka):
    font=font_yukle()
    gen=len(metin)*8
    bek=[arka]*(gen*16)
    for i,ch in enumerate(metin):
        glif_ciz(bek,gen,16,font,i*8,0,ord(ch),on,arka)
    renk=b''.join(x.to_bytes(3,'big') for x in bek)
    def oku():
        w,_,p=screendump(c.q.f,c.w/'ssh-ekran.ppm',c.q.response)
        return b''.join(p[y*w*3:y*w*3+gen*3] for y in range(16))
    wait_for(c.p,lambda:oku()==renk,seconds=15)

def kos(derleyici,sabotaj):
    with TemporaryDirectory(prefix='openssh-vt-',dir=Path('build/dalga37').resolve()) as gecici:
        w=Path(gecici)
        elf=w/'ssh.elf'
        terminal=None
        if sabotaj:
            terminal=w/'ssh_terminal_sabotaj.kem'
            s=Path('runtime/kullanici/x86_64/kem_ssh_terminal.kem').read_text(encoding='utf-8')
            once='(x olarak tam32)&255'
            assert s.count(once)==1
            terminal.write_text(s.replace(once,'((x olarak tam32)&255)^1'),encoding='utf-8')
        derle(derleyici,Path('test/kullanici/ssh.kem'),elf,ssh_terminal=terminal)
        subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
            **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
            'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem',
        })
        with sshd(w) as (port,user,h,client,log):
            usb,nvme,sata=imajlar(w,{elf.name:elf.read_bytes()},dosyalar={'client':client})
            net=('-netdev','user,id=n0','-device','e1000,id=nic0,netdev=n0')
            with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli='max,+rdrand') as (q,p,seri):
                c=SshConsole(w,q,p,seri)
                wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
                komut(c,'disa HOME=/ram')
                komut(c,'mkdir /ram/.ssh')
                komut(c,f'yaz /ram/.ssh/known_hosts [10.0.2.2]:{port} ssh-ed25519 {h}')
                bas=c.ser.stat().st_size
                c.input(f'ssh -i /diskler/usb0p2/veri/client {user}@10.0.2.2:{port}')
                def pty_hazir():
                    sonuc=c.ser.read_bytes()[bas:]
                    assert not sonuc.endswith(b'KABUK_HAZIR\n'), (sonuc,log.read_text(encoding='utf-8'))
                    pty=w/'pty'
                    return pty.exists() and pty.stat().st_size>0
                wait_for(p,pty_hazir,seconds=35)
                assert (w/'pty').read_text(encoding='ascii')=="('xterm-256color', (50, 160, 1280, 800))"
                satir(c,'Ağaç İş',0xaa0000,0x101820)
                c.vurus('up')
                wait_for(p,lambda:(w/'ok').exists(),seconds=15)
                c.vurus('c','ctrl')
                c.input('Ağaç İş')
                beklenen=b'\x1b[A\x03'+'Ağaç İş\r'.encode()
                tuslar=w/'tuslar'
                wait_for(p,lambda:tuslar.exists() and tuslar.stat().st_size>=len(beklenen),seconds=15)
                assert tuslar.read_bytes()==beklenen
                satir(c,'ANA EKRAN',0xe6eef5,0x101820)
                c.vurus('q')
                sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),seconds=20)
                assert re.search(rb'\[ssh\.elf pid=\d+ cikis=0\]',sonuc),sonuc
                assert f'Accepted publickey for {user} from 127.0.0.1' in log.read_text(encoding='utf-8')
                c.expected=c.output()
                c.shutdown()
        print(derleyici,'OpenSSH QEMU OK PTY, renk, alternatif ekran ve tuş dizileri.',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    a=p.parse_args()
    kos(a.derleyici,a.sabotaj)
