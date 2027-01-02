"""SSH istemcisinin kurala uygun ama alışılmadık sunuculara davranışı. Üretim kodu konakta, sunucular 127.0.0.1'de."""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import getpass
import logging
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from dinle272 import dinle
from istemci import KULLANICI, ORTAK, SIK_YENILE, SURE, Ev, bekle, bos_port, derle, ileti, sunucu

HOSTKEYS = 'hostkeys-00@openssh.com'
DEGISTI = 'UYARI: SSH SUNUCU ANAHTARI DEĞİŞTİ. BAĞLANTI REDDEDİLDİ.\n'
SORU = 'Anahtara güveniyorsanız evet yazın:'
TAMAM = 'SSH kimlik doğrulaması tamamlandı.\n'.encode()
KONAK = '[127.0.0.1]:{port}'


def dogrula(ev, elf, *satirlar, onsoz=b'', kimlik='client'):
    """--dogrula koşumu. Satırlardaki {port} yerine sunucunun kapısı konur."""
    with sunucu(ev, onsoz=onsoz, el_sikisma=False) as (port, kabul), ThreadPoolExecutor(1) as h:
        ev.bilinen(*(s.replace('{port}', str(port)) for s in satirlar or [f'{KONAK} {ev.host}']))
        es = h.submit(kabul)
        r = ev.kos(elf, port, secenek=['--dogrula'], kimlik=kimlik)
        es.result(timeout=30).close()
    return r


class Yolda:
    """İstemcinin KEXINIT'i gelince, kendi KEXINIT'inden önce kanal verisi ve yanıt isteyen genel istek yollar."""
    veri = istek = 0

    def __call__(self, t):
        for ch in t._channels.values():
            for i in range(6):
                with ch.lock:
                    n = 0 if ch.closed else min(ch.out_window_size, 700)
                    if n:
                        ch.out_window_size -= n
                        t._send_message(ileti(94, ch.remote_chanid, bytes((self.veri+j) % 251 for j in range(n))))
                        self.veri += n
                if n and i == 4:
                    self.istek += 1
                    t._send_message(ileti(80, 'keepalive@openssh.com', True))

    def bitti(self, t, cikti):
        assert cikti == bytes(t.giden), (len(cikti), len(t.giden))
        assert t.kex >= 3 and self.veri and t.ret == self.istek, (t.kex, self.veri, t.ret, self.istek)


def parca(t, ch, b):
    # Pencerenin bir bölümü, Yolda da yollasın diye boş kalır.
    bekle(lambda: ch.out_window_size > 8192 or not t.is_alive())
    ch.sendall(b)


def akit(t, ch):
    for i in range(500):
        parca(t, ch, bytes((i+j) % 256 for j in range(600)))


def sus(t, ch, yolda):
    """Yeniden anahtarlamadan sonra sunucu susar: kuyruk yeni soket verisi beklenmeden işlenmeli.

    Canlılık isteğinin yanıtı da soketi uyandırdığı için o araya girmemeli. Yüklü makinede anahtarlama
    canlılık süresini aşabilir, üç denemenin biri yeter."""
    for _ in range(3):
        n, t.canli = t.kex, 0
        while t.kex == n and t.is_alive():
            # Yanıtı beklemek, sokette işlenmemiş ileti bırakmaz.
            parca(t, ch, bytes(600))
            yolda.istek += 1
            t._send_message(ileti(80, 'keepalive@openssh.com', True))
            bekle(lambda: t.ret == yolda.istek or not t.is_alive())
        if not t.canli:
            return
    raise AssertionError('kuyruk canlılık isteğini bekledi')


def yenile(ev, elf):
    """1: komut çıktısı akarken yeniden anahtarlama."""
    yolda = Yolda()
    with sunucu(ev, yolda=yolda) as (port, kabul), ThreadPoolExecutor(1) as h:
        ev.bilinen(f'[127.0.0.1]:{port} {ev.host}')
        es = h.submit(ev.kos, elf, port, 'cikti')
        with kabul() as t:
            ch = t.accept(timeout=20)
            assert ch and t.kabul.exec.wait(20), es.result(timeout=30)
            try:
                akit(t, ch)
                sus(t, ch, yolda)
                ch.send_exit_status(23)
                ch.close()
            except (OSError, EOFError):
                pass    # İstemci koptuysa nedeni aşağıdaki çıktıda.
            rc, cikti, hata = es.result(timeout=30)
            assert (rc, hata) == (23, ''), (rc, hata)
            yolda.bitti(t, cikti)


def yon_yenile(ev, elf):
    """1: -L aktarımı sürerken yeniden anahtarlama. Aktarım döngüsü her turda bölge belleğini geri verir."""
    yolda, yerel = Yolda(), bos_port()
    with sunucu(ev, yolda=yolda) as (port, kabul), yon_ac(ev, elf, port, yerel) as p, kabul() as t:
        assert 'portu hazır'.encode() in p.stdout.readline()
        with ThreadPoolExecutor(1) as h, socket.create_connection(('127.0.0.1', yerel), timeout=10) as s:
            def oku():
                b = bytearray()
                try:
                    while x := s.recv(65536):
                        b += x
                except OSError:
                    pass
                return bytes(b)
            es = h.submit(oku)
            ch = t.accept(timeout=20)
            assert ch
            try:
                akit(t, ch)
                sus(t, ch, yolda)
                ch.close()
            except (OSError, EOFError):
                pass
            cikti = es.result(timeout=30)
        hata = p.communicate(timeout=20)[1].decode()
        assert (p.returncode, hata) == (0, ''), (p.returncode, hata)
        yolda.bitti(t, cikti)


def erken(ev, elf):
    """1: ilk anahtar değişiminden önce gelen kanal verisi yine reddedilir (sıkı değişim duyurmayan sunucu)."""
    with sunucu(ev, yolda=lambda t: t._send_message(ileti(94, 0, b'x')), el_sikisma=False, siki=False) as (port, kabul), \
         ThreadPoolExecutor(1) as h:
        ev.bilinen(f'[127.0.0.1]:{port} {ev.host}')
        es = h.submit(kabul)
        r = ev.kos(elf, port, secenek=['--dogrula'])
        es.result(timeout=30).close()
    assert r == (1, b'', 'SSH beklenmeyen ileti\n'), r


def tasma(ev, elf):
    """1: KEXINIT'ini geciktirip veri yığan sunucu belleği tüketemez."""
    def yolda(t):
        try:
            for ch in t._channels.values():
                for _ in range(300 if t.kex == 1 else 0):
                    t._send_message(ileti(94, ch.remote_chanid, bytes(16000)))
        except (OSError, EOFError):
            pass
    with sunucu(ev, yolda=yolda) as (port, kabul), ThreadPoolExecutor(1) as h:
        ev.bilinen(f'[127.0.0.1]:{port} {ev.host}')
        es = h.submit(ev.kos, elf, port, 'cikti')
        with kabul() as t:
            ch = t.accept(timeout=20)
            assert ch and t.kabul.exec.wait(20)
            try:
                akit(t, ch)
            except (OSError, EOFError):
                pass
            rc, _, hata = es.result(timeout=30)
    assert (rc, hata) == (1, 'SSH yeniden anahtarlama kuyruğu doldu\n'), (rc, hata)


def sessiz_kanal(ev, elf):
    """2: yan iletiden sonra 12 sn'den uzun susan sunucunun oturumu sürer."""
    with sunucu(ev) as (port, kabul), ThreadPoolExecutor(1) as h:
        ev.bilinen(f'[127.0.0.1]:{port} {ev.host}')
        es = h.submit(ev.kos, elf, port, 'cikti')
        with kabul() as t:
            ch = t.accept(timeout=20)
            assert ch and t.kabul.exec.wait(20)
            t._send_message(ileti(80, HOSTKEYS, False, b'x'))
            sleep(SURE+.8)
            assert not es.done(), es.result()
            ch.sendall(b'gec')
            ch.send_exit_status(5)
            ch.close()
            assert es.result(timeout=30) == (5, b'gec', '')


@contextmanager
def yon_ac(ev, elf, port, yerel, hedef='hedef:80', kullanici=KULLANICI):
    ev.bilinen(f'[127.0.0.1]:{port} {ev.host}')
    p = ev.baslat(elf, '-L', f'{yerel}:{hedef}', '-i', ev.w/'client', f'{kullanici}@127.0.0.1:{port}')
    try:
        yield p
    finally:
        p.kill()
        p.communicate()


def yon(ev, elf):
    """2: -L hostkeys bildiriminden sonra bekler, yan iletiler aktarımı da durdurmaz."""
    yerel = bos_port()
    with sunucu(ev) as (port, kabul), yon_ac(ev, elf, port, yerel) as p, kabul() as t:
        bekle(t.is_authenticated)
        t._send_message(ileti(80, HOSTKEYS, False, b'x'))
        assert 'portu hazır'.encode() in p.stdout.readline()
        t._send_message(ileti(80, 'keepalive@openssh.com', True))
        sleep(SURE+.8)
        assert p.poll() is None, (p.returncode, p.stderr.read().decode())
        assert t.ret == 1, t.ret
        with socket.create_connection(('127.0.0.1', yerel), timeout=20) as s:
            ch = t.accept(timeout=20)
            assert ch
            ch.settimeout(20)
            s.sendall(b'bir')
            assert ch.recv(3) == b'bir'
            t._send_message(ileti(2, b'yok say'))
            sleep(.2)
            s.sendall(b'iki')
            assert ch.recv(3) == b'iki'
            ch.sendall(b'uc')
            assert s.recv(2) == b'uc'
            ch.close()
            hata = p.communicate(timeout=20)[1]
        assert (p.returncode, hata) == (0, b''), (p.returncode, hata.decode())


def onsoz(ev, elf):
    """6: sürümden önceki satırlar atlanır, toplam boy ve sürüm satırı denetimi kalır."""
    for b in (b'Ho\xc5\x9f geldiniz\r\n', b'a\tb\n', b'satir\n'*40, b'\n', b'u'*3000+b'\n', b'SSH\n', b'x'*8187+b'\n'):
        r = dogrula(ev, elf, onsoz=b)
        assert r == (0, TAMAM, ''), (b[:20], r)
    for b, neden in ((b'x'*8188+b'\n', 'SSH sürüm öncesi metin uzun'), (b'satir\n'*1400, 'SSH sürüm öncesi metin uzun'),
                     (b'a\0b\n', 'SSH surum karakteri'), (b'SSH-2.0-\xc5\x9f\r\n', 'SSH surum karakteri'),
                     (b'SSH-2.0-'+b'x'*300+b'\r\n', 'SSH surum satiri uzun')):
        r = dogrula(ev, elf, onsoz=b)
        assert r == (1, b'', neden+'\n'), (b[:20], r)


def konak(ev, elf):
    """4, 5: başka türün satırı değişmiş anahtar değildir, liste satırındaki değişmiş anahtar değişmiştir."""
    k, liste = KONAK, f'baska.ev,{KONAK},10.0.0.5'
    for s in ([f'{k} {ev.host}', f'{k} {ev.ec}'], [f'{k} {ev.ec}', f'{k} {ev.host}'], [f'{liste} {ev.host}']):
        r = dogrula(ev, elf, *s)
        assert r == (0, TAMAM, ''), (s, r)
    yanlis_ad = ev.baska.replace('ssh-ed25519', 'ecdsa-sha2-nistp256', 1)   # Anahtar ed25519, etiketi değil.
    for s in ([f'{k} {ev.baska}'], [f'{k} {yanlis_ad}'], [f'{k} {ev.ec}', f'{k} {ev.baska}'], [f'{liste} {ev.baska}'],
              [f'{k} {ev.host}', f'{k} {ev.baska}']):
        r = dogrula(ev, elf, *s)
        assert r == (3, b'', DEGISTI), (s, r)
    # Yalnız başka tür kayıtlı: ret sürer ama anahtar değişti denmez, onay da sorulmaz.
    rc, cikti, hata = dogrula(ev, elf, f'{k} {ev.ec}')
    assert (rc, cikti) == (3, b'') and 'başka türde' in hata and 'DEĞİŞTİ' not in hata and SORU not in hata, (rc, hata)
    rc, _, hata = dogrula(ev, elf, f'baska.ev {ev.baska}')
    assert rc == 1 and SORU in hata, (rc, hata)


def ozel(ev, elf):
    """3: özel anahtarın her kesiği açık hatadır."""
    bas, *govde, son = (ev.w/'client').read_text(encoding='ascii').split('\n')[:-1]
    ikili = base64.b64decode(''.join(govde))
    for n in (0, 1, 13, 14, 15, 18, 19, 40, len(ikili)-1):
        (ev.w/'kesik').write_text('\n'.join((bas, base64.b64encode(ikili[:n]).decode(), son, '')), encoding='ascii')
        rc, cikti, hata = dogrula(ev, elf, kimlik='kesik')
        assert (rc, cikti) == (1, b'') and hata.startswith('SSH özel anahtar') and hata.count('\n') == 1, (n, rc, hata)


def openssh(ev, elf):
    """1, 2: gerçek sshd. Büyük çıktıda sık yeniden anahtarlama ve 12 sn boşta duran -L."""
    w, ad, n = ev.w, getpass.getuser(), 3_000_000
    (w/'yetkili').write_text(ev.acik+'\n', encoding='ascii')
    yaz = f'import sys; sys.stdout.buffer.write(bytes(i*7%251 for i in range({n})))'
    (w/'yaz.py').write_text(yaz, encoding='ascii')
    (w/'sshd_config').write_text(f'''ListenAddress 127.0.0.1
HostKey {w}/host
PidFile none
AuthorizedKeysFile {w}/yetkili
AuthenticationMethods publickey
AllowUsers {ad}
UsePAM no
StrictModes no
PermitUserRC no
UseDNS no
X11Forwarding no
AllowTcpForwarding local
ForceCommand {sys.executable} {w}/yaz.py
''', encoding='utf-8')
    yerel = bos_port()
    with dinle(w/'sshd_config', w/'sshd.log') as port, socket.create_server(('127.0.0.1', 0)) as uzak:
        ev.bilinen(f'[127.0.0.1]:{port} {ev.host}')
        rc, cikti, hata = ev.kos(elf, port, 'cikti', kullanici=ad)
        assert (rc, hata) == (0, ''), (rc, len(cikti), hata)
        assert cikti == bytes(i*7 % 251 for i in range(n)), len(cikti)
        uzak.settimeout(20)
        hedef = f'127.0.0.1:{uzak.getsockname()[1]}'
        with yon_ac(ev, elf, port, yerel, hedef, ad) as p:
            assert 'portu hazır'.encode() in p.stdout.readline(), p.stderr.read().decode()
            sleep(SURE+.8)
            assert p.poll() is None, (p.returncode, p.stderr.read().decode())
            with socket.create_connection(('127.0.0.1', yerel), timeout=20) as s, uzak.accept()[0] as u:
                u.settimeout(20)
                s.sendall(b'gidis')
                assert u.recv(5) == b'gidis'
                u.sendall(b'donus')
                assert s.recv(5) == b'donus'


SENARYO = [yenile, yon_yenile, erken, tasma, sessiz_kanal, yon, onsoz, konak, ozel, openssh]
ULASIM, KANAL, YON = (ORTAK+f'kem_ssh_{x}.kem' for x in ('ulasim', 'kanal', 'yon'))
AG_KONAK = 'drivers/ag/ssh_konak.kem'
# (ad, dosya, üretimdeki kod, bozuk kod, kırmızı olması gereken senaryo)
BOZMA = [
    ('kuyruk', ULASIM, 'eğer tur==20 ve değil s.ilk_kex ve t>=80 ve t<=100 {', 'eğer yanlış {', yenile),
    ('sira', ULASIM, 'v=s.kuyruk[s.kuyruk_bas];', 'v=s.kuyruk[dizi_boyut(s.kuyruk)-1];', yenile),
    ('ilk_kex', ULASIM, 'eğer tur==20 ve değil s.ilk_kex ve', 'eğer tur==20 ve', erken),
    ('kuyruk_sinir', ULASIM, 's.kuyruk_boy>SSH_KUYRUK_SINIR', 'yanlış', tasma),
    ('kanal_sira', KANAL, '        eğer sirada { ag=1; }\n', '', yenile),
    ('yon_sira', YON, '    eğer sirada { kag_koy(p,2,1); }', '', yon_yenile),
    ('kanal_yan', KANAL, 'ssh_oku_bir(s,sis_tik()+1200)', 'ssh_oku(s,sis_tik()+1200)', sessiz_kanal),
    ('yon_yan', YON, 'ssh_oku_bir(s,sis_tik()+1200)', 'ssh_oku(s,sis_tik()+1200)', yon),
    ('onsoz', ULASIM, 'eğer c==0 { ver', 'eğer c!=10 ve c!=13 ve (c<32 veya c>126) { ver', onsoz),
    ('onsoz_sinir', ULASIM, 'onsoz>SSH_ONSOZ_SINIR', 'yanlış', onsoz),
    ('tur', AG_KONAK, 'eğer ssh_konak_esit(ad,tur) { ver -1; }', 'eğer doğru { ver -1; }', konak),
    ('degisen', AG_KONAK, 'eğer ssh_konak_esit(ad,tur) { ver -1; }', 'eğer yanlış { ver -1; }', konak),
    ('etiket', AG_KONAK, ' veya değil ssh_konak_esit(ad,ssh_konak_turu(kayitli))', '', konak),
    ('liste', AG_KONAK, 'oku_u8(adlar,i)==44', 'oku_u8(adlar,i)==0', konak),
    ('baska_tur', AG_KONAK, 'bulunan= -2;', 'bulunan=0;', konak),
    ('ozel', 'drivers/ag/ssh_anahtar.kem', 'dizi_boyut(b)<15 veya ', '', ozel),
]


def dene(elf, w, senaryo):
    """Yeşilse boş, kırmızıysa nedeni."""
    with TemporaryDirectory(dir=w, prefix=senaryo.__name__+'-') as d:
        try:
            senaryo(Ev(Path(d)), elf)
        except (AssertionError, subprocess.TimeoutExpired) as e:
            return str(e) or 'neden yazılmadı'
    return ''


def kapi(w, yalniz_asil):
    bas = monotonic()
    asil = derle(w, 'asil', SIK_YENILE)
    with ThreadPoolExecutor(6) as h:
        isler = [(s.__name__, h.submit(dene, asil, w, s)) for s in SENARYO]
        hatalar = [f'{ad}: {n[:500]}' for ad, es in isler if (n := es.result())]
        if not hatalar and not yalniz_asil:
            def boz(ad, dosya, eski, yeni, senaryo):
                return dene(derle(w, ad, SIK_YENILE, (dosya, eski, yeni)), w, senaryo)
            isler = [(b[0], h.submit(boz, *b)) for b in BOZMA]
            for ad, es in isler:
                n = es.result()
                print('bozma', ad, 'yakalandı:' if n else 'YAKALANMADI', n[:110].strip().replace('\n', ' '))
                if not n:
                    hatalar.append(f'{ad} bozması yeşil kaldı')
    for x in hatalar:
        print('HATA', x)
    if not hatalar:
        print('SSH56 OK', len(SENARYO), 'senaryo', 0 if yalniz_asil else len(BOZMA), 'bozma', round(monotonic()-bas, 1), 'sn')
    return bool(hatalar)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    # Kopan istemcinin Paramiko iz dökümleri kapı çıktısını örtmesin.
    logging.getLogger('paramiko').addHandler(logging.NullHandler())
    with TemporaryDirectory(dir='build', prefix='ssh56-') as d:
        sys.exit(kapi(Path(d).resolve(), '--asil' in sys.argv[1:]))
