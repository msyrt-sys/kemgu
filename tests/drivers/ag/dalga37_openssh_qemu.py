"""KEMGU SSH terminalini yerel OpenSSH ForceCommand kâhinine karşı sına."""
import argparse
from contextlib import contextmanager, ExitStack
import getpass
import os
from pathlib import Path
import re
import socket
import socketserver
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
import time

from dalga37_ssh_qemu import boot, derle, imajlar, komut, wait_for
from dalga37_kimlik_qemu import SshConsole
from psf_kahin import font_yukle, glif_ciz, screendump
from dalga33_pencere_kahin import dugme, ekran, git, kare, uygulamayi_kapat
from dalga42_masaustu_kahin import ekran_bekle
from dalga36_terminal_kahin import satiri_bul


def indirme_sunuculari(w, yigin):
    from dalga39_https_qemu import DNS, HTTPS, IP, ThreadingHTTPServer

    sys.path.insert(0, 'tests/drivers/disk')
    from dalga41_guncel_qemu import tls_hazirla

    tls, kok = tls_hazirla(w)
    web = yigin.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), HTTPS))
    dns = yigin.enter_context(socketserver.TCPServer(('127.0.0.1', 0), DNS))
    web.satirlar = []
    web.socket = tls.wrap_socket(web.socket, server_side=True)
    for sunucu in (web, dns):
        isci = threading.Thread(target=sunucu.serve_forever)
        isci.start()
        yigin.callback(isci.join)
        yigin.callback(sunucu.shutdown)
    fwd = ''.join(f',guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {q}'
                  for p, q in ((443, web.server_port), (53, dns.server_address[1])))
    return web, kok, fwd

def uret(yol, tur='ed25519'):
    bayrak = ['-b', '256'] if tur == 'ecdsa' else []
    subprocess.run(['ssh-keygen','-q','-t',tur,*bayrak,'-N','','-f',yol],check=True)
    return yol.with_suffix('.pub').read_text(encoding='ascii').strip()

@contextmanager
def sshd(w, *, p256=False):
    host=w/'host'
    h=uret(host, 'ecdsa' if p256 else 'ed25519').split()[1]
    client=w/'client'
    (w/'authorized').write_text(uret(client)+'\n',encoding='ascii')
    echo=w/'zorunlu.py'
    echo.write_text('''import fcntl, os, signal, struct, sys, termios, tty
from pathlib import Path
w=Path(__file__).parent
tty.setraw(0)
def boyut(degil, cerceve):
    b=struct.unpack("HHHH",fcntl.ioctl(0,termios.TIOCGWINSZ,bytes(8)))
    (w/"winch").write_text(str(b),encoding="ascii")
signal.signal(signal.SIGWINCH,boyut)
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
KexAlgorithms {"ecdh-sha2-nistp256" if p256 else "curve25519-sha256"}
HostKeyAlgorithms {"ecdsa-sha2-nistp256" if p256 else "ssh-ed25519"}
Ciphers chacha20-poly1305@openssh.com
LogLevel {"DEBUG1" if p256 else "VERBOSE"}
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

def kos(derleyici,sabotaj,masaustu,genis=False,ornek=None,*,masa_kaynak=None):
    with TemporaryDirectory(prefix='openssh-vt-',dir=Path('build/dalga37').resolve()) as gecici:
        w=Path(gecici)
        elf=w/'ssh.elf'
        terminal=None
        if sabotaj and not masaustu:
            terminal=w/'ssh_terminal_sabotaj.kem'
            s=Path('runtime/kullanici/x86_64/kem_ssh_terminal.kem').read_text(encoding='utf-8')
            once='(x olarak tam32)&255'
            assert s.count(once)==1
            terminal.write_text(s.replace(once,'((x olarak tam32)&255)^1'),encoding='utf-8')
        derle(derleyici,Path('test/kullanici/ssh.kem'),elf,ssh_terminal=terminal)
        programlar={elf.name:elf.read_bytes()}
        if genis:
            indir=w/'indir.elf'
            derle(derleyici,Path('test/kullanici/indir.kem'),indir)
            programlar[indir.name]=indir.read_bytes()
        if masaustu:
            masa=w/'masaustu.elf'
            kaynak=masa_kaynak or Path('test/kullanici/masaustu.kem')
            if sabotaj:
                s=kaynak.read_text(encoding='utf-8')
                once='eğer t.pid>0 { sis_terminal_boyutu_bildir(t.pid,sutun olarak tam64,satir olarak tam64); }'
                assert s.count(once)==1
                kaynak=w/'masaustu.kem'
                kaynak.write_text(s.replace(once,'eğer yanlış { sis_terminal_boyutu_bildir(t.pid,sutun olarak tam64,satir olarak tam64); }'),encoding='utf-8')
            derle(derleyici,kaynak,masa)
            programlar[masa.name]=masa.read_bytes()
        subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
            **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
            'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':'test/ornekler/kem_os_x86_kabuk.kem',
        })
        with sshd(w) as (port,user,h,client,log), ExitStack() as yigin:
            web, kok, fwd = indirme_sunuculari(w, yigin) if genis else (None, None, '')
            usb,nvme,sata=imajlar(w,programlar,dosyalar={'client':client},guven_pem=kok)
            net=('-netdev',f'user,id=n0{fwd}','-device','e1000,id=nic0,netdev=n0')
            with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli='max,+rdrand') as (q,p,seri):
                c=SshConsole(w,q,p,seri)
                wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
                komut(c,'disa HOME=/ram')
                komut(c,'mkdir /ram/.ssh')
                komut(c,f'yaz /ram/.ssh/known_hosts [10.0.2.2]:{port} ssh-ed25519 {h}')
                komut(c,f'disa HEDEF={user}@10.0.2.2:{port}')
                if genis:
                    assert b'DNS TCP 10.0.2.100\n' in komut(c,'ag dns tcp 10.0.2.100')
                bas=c.ser.stat().st_size
                if masaustu:
                    konum=len(c.output())
                    masa_komut = 'baslat masaustu terminal 2' if genis else 'baslat masaustu terminal'
                    c.input(masa_komut)
                    pencereler = ((1,64,64),(2,192,128))
                    terminaller = {1:['> '],2:['> ']}
                    if genis:
                        beklenen = kare(pencereler,2,(0,0),terminaller,denetimler=True)
                        ekran_bekle(c,beklenen,'yeniden boyutlanabilir SSH terminali',640,360)
                    else:
                        ekran(c,pencereler,2,(0,0),'terminal açıldı',terminaller)
                if masaustu:
                    c.input(f'ssh -i /diskler/usb0p2/veri/client {user}@10.0.2.2:{port}')
                else:
                    c.input('ssh -i /diskler/usb0p2/veri/client $HEDEF')
                def pty_hazir():
                    sonuc=c.ser.read_bytes()[bas:]
                    assert not sonuc.endswith(b'KABUK_HAZIR\n'), (sonuc,log.read_text(encoding='utf-8'))
                    pty=w/'pty'
                    return pty.exists() and pty.stat().st_size>0
                wait_for(p,pty_hazir,seconds=35)
                beklenen_pty = "(8, 32, 256, 128)" if masaustu else "(50, 160, 1280, 800)"
                assert (w/'pty').read_text(encoding='ascii')==f"('xterm-256color', {beklenen_pty})"
                if masaustu:
                    satiri_bul(c,'Ağaç İş',renk=bytes.fromhex('aa0000'))
                    winch=w/'winch'
                    if genis:
                        git(c,80,76)
                        dugme(c,True)
                        dugme(c,False)
                        c.input('echo ayri')
                        satiri_bul(c,'ayri',pencere=(64,64))
                        git(c,420,167)
                        dugme(c,True)
                        dugme(c,False)
                        satiri_bul(c,'Ağaç İş',renk=bytes.fromhex('aa0000'))
                    git(c,458,282)
                    dugme(c,True)
                    if genis:
                        git(c,538,346)
                        dugme(c,False)
                        wait_for(p,lambda:winch.exists() and winch.read_text(encoding='ascii')=='(12, 42, 336, 192)',seconds=15)
                        satiri_bul(c,'Ağaç İş',renk=bytes.fromhex('aa0000'))
                        if ornek:
                            screendump(c.q.f, ornek.absolute(), c.q.response)
                        git(c,538,346)
                        dugme(c,True)
                    git(c,378,234)
                    dugme(c,False)
                    wait_for(p,lambda:winch.exists() and winch.read_text(encoding='ascii')=='(5, 22, 176, 80)',seconds=15)
                else:
                    satir(c,'Ağaç İş',0xaa0000,0x101820)
                c.vurus('up')
                wait_for(p,lambda:(w/'ok').exists(),seconds=15)
                c.vurus('c','ctrl')
                c.input('Ağaç İş')
                beklenen=b'\x1b[A\x03'+'Ağaç İş\r'.encode()
                tuslar=w/'tuslar'
                def pty_tuslari():
                    return tuslar.exists() and tuslar.stat().st_size>=len(beklenen)
                wait_for(p,pty_tuslari,seconds=15)
                assert tuslar.read_bytes()==beklenen
                if masaustu:
                    satiri_bul(c,'ANA EKRAN')
                    c.vurus('q')
                    satiri_bul(c,'> ',sonra=155)
                    if genis:
                        from dalga39_https_qemu import DUZ

                        git(c,80,76)
                        dugme(c,True)
                        dugme(c,False)
                        c.input('indir https://dalga39.test/duz /ram/in.txt')
                        _, y = satiri_bul(c,f'indir tamam {len(DUZ)}',pencere=(64,64))
                        satiri_bul(c,'> ',sonra=y,pencere=(64,64))
                        assert [s[0] for s in web.satirlar]==['/duz'],web.satirlar
                        c.input('indir http://dalga39.test/duz /ram/hata.txt')
                        _, y = satiri_bul(c,'indir hata ',pencere=(64,64))
                        satiri_bul(c,'> ',sonra=y,pencere=(64,64))
                        assert [s[0] for s in web.satirlar]==['/duz'],web.satirlar
                    uygulamayi_kapat(c,konum,masa_komut)
                    if genis:
                        assert DUZ in komut(c,'cat /ram/in.txt')
                else:
                    satir(c,'ANA EKRAN',0xe6eef5,0x101820)
                    c.vurus('q')
                    sonuc=wait_for(p,lambda:(b if (b:=c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None),seconds=20)
                    assert re.search(rb'\[ssh\.elf pid=\d+ cikis=0\]',sonuc),sonuc
                assert f'Accepted publickey for {user} from 127.0.0.1' in log.read_text(encoding='utf-8')
                c.expected=c.output()
                c.shutdown()
        print(derleyici,'OpenSSH QEMU OK', 'masaüstü PTY ve window-change.' if masaustu else 'PTY, renk, alternatif ekran ve tuş dizileri.',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    p.add_argument('--masaustu',action='store_true')
    p.add_argument('--genis',action='store_true')
    p.add_argument('--ornek',type=Path)
    a=p.parse_args()
    kos(a.derleyici,a.sabotaj,a.masaustu or a.genis,a.genis,a.ornek)
