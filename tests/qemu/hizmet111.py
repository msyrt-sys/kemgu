"""Durana dek çalışan sunucular istek başına bellek büyütmez (H4, G243).

Ölçü konuğun kendi sayaçlarıdır: çekirdek yığınının hiç inmeyen tepesi ve ELF havuzunun boş çerçeveleri.
Tahliyesiz `sunucu` ELF'i bu veriyle 1540 istek dolayında yığını bitirip `PANIK: bellek bitti` ile ölür."""
from contextlib import closing
from pathlib import Path
import re
import shutil
import socket
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from bekle import bekle, konuk_izle

from ag104 import CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, derle, imajlar, kabuk_ac, seri_komut
from arm_kabuk_parite import ISTEM
from http111 import VERI, iste, yanit
from smp_kahin import sayac, semboller

ISINMA, ISTEK = 300, 2000
TAVAN = 128*1024
ELF = Path('test/kullanici/sunucu.kem')


def baglan(q, port, tampon=None):
    bilgi = q.call('human-monitor-command', {'command-line': 'info usernet'})
    yerel = int(re.search(rf'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+\S+\s+{port}', bilgi)[1])
    s = socket.socket()
    s.settimeout(60)
    if tampon:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, tampon)
    s.connect(('127.0.0.1', yerel))
    return closing(s)


def olc(ad, istek, tepe, cerceve=None):
    """Isınmadan sonra tepe TAVAN'dan, çerçeve kullanımı birkaç sayfadan fazla artamaz."""
    for i in range(ISTEK):
        if i == ISINMA:
            ilk = tepe(), cerceve and cerceve()
        istek(i)
    son = tepe(), cerceve and cerceve()
    print(f'{ad}: {ISTEK} istek, ısınmadan sonra çekirdek yığını {son[0]-ilk[0]} bayt'
          + (f', süreç {ilk[1]-son[1]} çerçeve' if cerceve else ''), flush=True)
    assert son[0]-ilk[0] <= TAVAN, (ad, 'çekirdek yığını büyüyor', ilk, son)
    assert not cerceve or ilk[1]-son[1] <= 16, (ad, 'süreç büyüyor', ilk, son)


def kalici(c):
    def istek(_):
        iste(c)
        yanit(c, False)
    return istek


def toplu(c, p, istek, adet, govde, durdur=None):
    """İstekler ve cevaplar ayrı TCP parçalarında gelebilir."""
    kalan = memoryview(istek * adet)
    veri = bytearray()
    boy = None
    c.setblocking(False)

    def gonder():
        nonlocal kalan
        if kalan:
            try:
                n = c.send(kalan)
            except BlockingIOError:
                return
            assert n > 0
            kalan = kalan[n:]

    def oku():
        nonlocal boy
        gonder()
        try:
            parca = c.recv(1 << 20)
        except BlockingIOError:
            return len(veri)
        assert parca, ('sunucu bekleyen bağlantıyı kapattı', len(veri))
        veri.extend(parca)
        if boy is None:
            son = veri.find(b'\r\n\r\n')
            if son >= 0:
                baslik = veri[:son].split(b'\r\n')
                assert baslik[0] == b'HTTP/1.1 200 OK'
                assert b'Content-Length: %d' % len(govde) in baslik
                boy = son + 4 + len(govde)
        return len(veri)

    if durdur:
        gonder()
        durdur(gonder)
    bekle('HTTP yanıt baytları', oku, lambda n: boy and n >= adet*boy,
          surec=p, ilerleme=lambda n: n, aralik=.001)
    ilk = veri[:boy]
    assert not kalan and ilk.endswith(govde) and veri == ilk*adet, 'bekleyen başlık bozuldu'


def duran(baglanti, istekci, yanitlanan, p):
    """Başlığı bekletirken diğer bağlantıda 400 tam yanıt al."""
    n = 15000

    def durdur(gonder):
        once, son = 0, monotonic()

        def say():
            nonlocal once, son
            gonder()
            k = yanitlanan()
            assert once <= k < n, ('bağlantı durmadı', k)
            if k > once:
                once, son = k, monotonic()
            return k

        simdi = bekle('HTTP gönderim kuyruğu', say, lambda k: k > 0 and monotonic()-son >= 1,
                      sure=70, surec=p, ilerleme=lambda k: k, aralik=.1)   # 60 sn üstü: ilerledikçe sürer, 55 sn duvar sınırı yok
        # Sunucunun 3000 tıklık boş bağlantı süresi içinde 400 ayrı
        # gidiş dönüşü bekleme. İlk bağlantıdan hâlâ tek bayt okuma.
        with istekci() as d:
            toplu(d, p, b'GET /A.BIN HTTP/1.1\r\nHost: a\r\n\r\n', 400, VERI)
        assert yanitlanan() == simdi, 'bekleyen yanıt diğer istekler sırasında ilerledi'
        print(f'{n} sıralı istek ({simdi}. yanıtta durdu) beklerken 400 istek', flush=True)

    with baglanti() as c:
        toplu(c, p, b'GET /B.TXT HTTP/1.1\r\nHost: a\r\n\r\n', n, b'kisa', durdur)
    print('Bekleyen başlıklar aynı', flush=True)


def arm(w, elf, img):
    sim = semboller(img.with_suffix('.elf'))
    ag = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080,hostfwd=tcp:127.0.0.1:0-:9001',
          '-device', 'virtio-net-device,netdev=n0')
    with kabuk_ac(w/'vm', img, dosyalar={'bin': {'sunucu.elf': elf}, 'VERI': {'A.BIN': VERI, 'B.TXT': b'kisa'}}, ag=ag,
                  ek=('-no-reboot',)) as (s, q, _):
        def tepe():
            return sayac(q, w, sim['kem_bump'])

        def kisa(_):
            with baglan(q, 8080) as c:
                iste(c)
                yanit(c)

        def yanki(i):
            with baglan(q, 9001) as c:
                c.sendall(b'%64d' % i)
                assert c.recv(64, socket.MSG_WAITALL) == b'%64d' % i

        s.yaz(b'sunucu http /ev/VERI\n')
        s.bekle(b'HTTP dinliyor 8080\n')
        olc('ARM64 çekirdek HTTP', kisa, tepe)
        s.yaz(b'\x03')
        s.bekle(ISTEM)
        s.yaz(b'baslat sunucu http /ev/VERI\n')
        s.bekle(b'HTTP dinliyor 8080\n')
        with baglan(q, 8080) as c:
            olc('ARM64 sunucu ELF', kalici(c), tepe, lambda: sayac(q, w, sim['ael_bos']))
        konuk_izle(s.surec, q.call, s.seri)
        duran(lambda: baglan(q, 8080, 4096), lambda: baglan(q, 8080),
              lambda: s.seri.read_bytes().count(b'/B.TXT\n'), s.surec)
        s.yaz(b'\x03')
        s.bekle(b'^C\n'+ISTEM)
        s.komut('ag tcp dinle')
        olc('ARM64 TCP yankısı', yanki, tepe)
        q.call('quit')


def x86(w, elf, derleyici):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    usb, nvme, sata = imajlar(w, {'sunucu.elf': elf, 'A.BIN': VERI})
    ag = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080', '-device', 'e1000,netdev=n0')
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, ag_aygitlari=ag, smp=1) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        with ser.open('rb') as f:
            f.seek(0, 2)
            seri = SeriAkis(p, f)
            assert b'DHCP OK' in seri_komut(seri, 'ag dhcp')
            seri_komut(seri, 'cd /diskler/usb0p2/bin')
            ham = b'sunucu http /diskler/usb0p2/bin'
            for i, tus in enumerate(ham, 1):
                seri.gonder(bytes([tus]))
                seri.bekle(b'> '+ham[:i], 5)
            seri.gonder(b'\r')
            seri.bekle(b'HTTP dinliyor 8080\n', 20)
            with baglan(q, 8080) as b:
                olc('x86_64 sunucu ELF', kalici(b), lambda: c.sayi('kem_bump'))


if __name__ == '__main__':
    derleyici, *hedefler = sys.argv[1:]
    for mimari in hedefler or ('aarch64', 'x86_64'):
        if not shutil.which('qemu-system-'+mimari):
            print(f'ATLANDI (qemu-system-{mimari} yok): sunucu belleği')
            continue
        with TemporaryDirectory(dir='build', prefix='hz111-') as tmp:
            w = Path(tmp).resolve()
            derle(derleyici, ELF, w/'sunucu.elf', arm=mimari == 'aarch64')
            elf = (w/'sunucu.elf').read_bytes()
            if mimari == 'aarch64':
                arm(w, elf, Path('build/kem_os.img').resolve())
            else:
                x86(w, elf, derleyici)
