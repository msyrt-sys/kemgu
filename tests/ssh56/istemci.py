"""Üretim SSH istemcisini konakta derler ve yalnız 127.0.0.1'deki sunuculara bağlar."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import threading
import time

import paramiko

KOK = Path(__file__).resolve().parents[2]
BURASI = Path(__file__).resolve().parent
ORTAK = 'runtime/kullanici/ortak/'
KAT = 5          # Sınama saati bu kadar hızlı akar.
SURE = 12/KAT    # İstemcinin 12 sn'lik süre sınırının gerçek karşılığı.
KULLANICI = 'deney'
PARCALAR = [ORTAK+f'kem_{ad}.kem' for ad in
            ('sis', 'ag', 'ssh_ulasim', 'ssh_konak', 'ssh_kimlik', 'ssh_kanal', 'ssh_sftp', 'ssh_yon')] + [
    'test/kullanici/ssh_terminal.kem.in', 'test/kullanici/ssh.kem', 'tests/ssh56/giris.kem.in']
# 2^20 paket yerine 24 pakette bir yeni anahtar.
SIK_YENILE = (ORTAK+'kem_ssh_ulasim.kem', 'SSH_YENILE_PAKET: tam64=1048576;', 'SSH_YENILE_PAKET: tam64=24;')


def agac_kur(agac, degisim):
    """Kaynakların geçici ağacı: değişen dosyalar kopya, ötekiler bağ."""
    for p in ('drivers', 'stdlib'):
        shutil.copytree(KOK/p, agac/p, copy_function=os.symlink)
    for p in (*PARCALAR, ORTAK+'kem_basla.kem'):
        (agac/p).parent.mkdir(parents=True, exist_ok=True)
        (agac/p).symlink_to(KOK/p)
    for dosya, eski, yeni in degisim:
        kod = (agac/dosya).read_text(encoding='utf-8')
        assert kod.count(eski) == 1 and eski != yeni, (dosya, kod.count(eski), eski)
        (agac/dosya).unlink()
        (agac/dosya).write_text(kod.replace(eski, yeni), encoding='utf-8', newline='')


def derle(w, ad, *degisim):
    agac = w/ad
    agac_kur(agac, degisim)
    b = (agac/ORTAK/'kem_basla.kem').read_text(encoding='utf-8')
    i = b.index('çıplak işlev sis_argv(')
    kod = b[i:b.index('\n}', i)+3] + '\n'.join((agac/p).read_text(encoding='utf-8') for p in PARCALAR)
    (agac/'u.kem').write_text(kod, encoding='utf-8', newline='')
    derleyici, ll, elf = KOK/'build/codegen', agac/'u.ll', agac/'ssh'
    subprocess.run([derleyici, '--check', 'u.kem'], cwd=agac, check=True, stdout=subprocess.DEVNULL, timeout=60)
    ir = subprocess.run([derleyici, '--llvm', 'u.kem'], cwd=agac, check=True, capture_output=True, timeout=60).stdout.decode()
    ir, n = re.subn(r'^define \S+ @(sis_cagir|malloc|free|kdl_global_bolge_al)\(.*?^}\n', '', ir, flags=re.M | re.S)
    assert n == 4
    ir += 'declare i64 @sis_cagir(i64, i64, i64, i64)\n'
    ll.write_text(ir, encoding='utf-8')
    subprocess.run(['clang', '-O1', '-Wall', '-Wextra', '-Wno-override-module', f'-DKAT={KAT}',
                    '-x', 'c', BURASI/'cagri.c', '-x', 'ir', ll, '-x', 'none', KOK/'build/kdl_runtime.o',
                    '-lm', '-lpthread', '-o', elf], check=True, timeout=120)
    return elf


def anahtar(yol, tur='ed25519'):
    # Paramiko ecdsa anahtarını yalnız PEM biçiminde okur.
    bicim = ['-m', 'PEM'] if tur == 'ecdsa' else []
    subprocess.run(['ssh-keygen', '-q', '-t', tur, *bicim, '-N', '', '-C', '', '-f', yol], check=True)
    return yol.with_suffix('.pub').read_text(encoding='ascii').strip()


class Ev:
    """İstemcinin geçici HOME dizini, anahtarları ve known_hosts dosyası."""
    def __init__(self, w):
        self.w = w
        self.host, self.baska, self.ec, self.ec2, self.rsa = (anahtar(w/a, t) for a, t in (
            ('host', 'ed25519'), ('baska', 'ed25519'), ('ec', 'ecdsa'), ('ec2', 'ecdsa'), ('rsa', 'rsa')))
        self.acik = anahtar(w/'client')
        (w/'ev/.ssh').mkdir(parents=True)

    def bilinen(self, *satirlar):
        (self.w/'ev/.ssh/known_hosts').write_text(''.join(s+'\n' for s in satirlar), encoding='ascii')

    def baslat(self, elf, *arg, **ek):
        return subprocess.Popen([elf, *map(str, arg)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env={'HOME': str(self.w/'ev')}, **ek)

    def kos(self, elf, port, *komut, secenek=(), kimlik='client', kullanici=KULLANICI):
        p = self.baslat(elf, *secenek, '-i', self.w/kimlik, f'{kullanici}@127.0.0.1:{port}', *komut)
        try:
            cikti, hata = p.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            p.kill()
            cikti, hata = p.communicate()
            raise AssertionError(f'istemci bitmedi: {len(cikti)} bayt, {hata.decode()}') from None
        return p.returncode, cikti, hata.decode()


class Kabul(paramiko.ServerInterface):
    def __init__(self):
        self.exec = threading.Event()

    def check_auth_publickey(self, username, key):
        return paramiko.AUTH_SUCCESSFUL if username == KULLANICI else paramiko.AUTH_FAILED

    def get_allowed_auths(self, username):
        return 'publickey'

    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED

    def check_channel_direct_tcpip_request(self, chanid, origin, destination):
        return paramiko.OPEN_SUCCEEDED

    def check_channel_exec_request(self, channel, command):
        return True


def ileti(tur, *alan):
    m = paramiko.Message()
    m.add_byte(bytes([tur]))
    for x in alan:
        if isinstance(x, bool):
            m.add_boolean(x)
        elif isinstance(x, int):
            m.add_int(x)
        else:
            m.add_string(x)
    return m


class Tasima(paramiko.Transport):
    """Telden çıkan kanal verisini sırasıyla kaydeder ve KEXINIT'ten önce yoldaki iletileri yollar."""
    yolda = None
    kex = 0
    ret = 0
    canli = 0

    def __init__(self, *a, **k):
        self.kilit = threading.RLock()
        self.giden = bytearray()
        super().__init__(*a, **k)

    def _send_message(self, m):
        with self.kilit:
            b = m.asbytes()
            if b[0] == 94:
                self.giden += b[9:]
            super()._send_message(m)
            if b[0] == 99:
                self.kabul.exec.set()   # Yanıttan önce veri yollanmasın.

    def _send_kex_init(self):
        self.kex += self.initial_kex_done
        if self.yolda:
            self.yolda(self)
        super()._send_kex_init()

    def _parse_global_request(self, m):
        self.canli += 1
        super()._parse_global_request(m)

    def _parse_request_failure(self, m):
        self.ret += 1
        super()._parse_request_failure(m)


@contextmanager
def sunucu(ev, *, onsoz=b'', yolda=None, el_sikisma=True, siki=True, turler=('ed25519',)):
    """Tek bağlantı kabul eder. `turler`: sunulan konak anahtarları. Bağlantıyı işleyecek gövde, `t` hazır olunca sırada bekler."""
    with socket.create_server(('127.0.0.1', 0)) as s:
        s.settimeout(30)
        yield s.getsockname()[1], lambda: bagla(ev, s, onsoz, yolda, el_sikisma, siki, turler)


def bagla(ev, s, onsoz, yolda, el_sikisma, siki, turler):
    b, _ = s.accept()
    if onsoz:
        b.sendall(onsoz)
    t = Tasima(b, server_sig_algs=False, strict_kex=siki)
    t.yolda = yolda
    ayar = t.get_security_options()
    ayar.kex = ('curve25519-sha256@libssh.org',)
    ayar.key_types = tuple({'ed25519': 'ssh-ed25519', 'ecdsa': 'ecdsa-sha2-nistp256'}[x] for x in turler)
    for x in turler:
        t.add_server_key(paramiko.Ed25519Key(filename=str(ev.w/'host')) if x == 'ed25519' else
                         paramiko.ECDSAKey(filename=str(ev.w/'ec')))
    t.kabul = Kabul()
    hazir = threading.Event()
    try:
        t.start_server(event=hazir, server=t.kabul)
        if el_sikisma:
            assert hazir.wait(30) and t.initial_kex_done, t.get_exception()
    except BaseException:
        t.close()
        raise
    return t


def bekle(kosul, sure=20):
    son = time.monotonic()+sure
    while not (v := kosul()):
        assert time.monotonic() < son, 'süre doldu'
        time.sleep(.01)
    return v


def bos_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]
