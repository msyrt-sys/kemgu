"""QEMU ve host koşulları için sınırlı bekleme; hata anındaki son gözlemi saklar."""
from contextlib import contextmanager
import os
import sys
from pathlib import Path
import socket
import subprocess
import time


class BeklemeAsimi(AssertionError):
    def __init__(self, ad, sure, kod, son_durum):
        self.ad = ad
        self.kod = kod
        self.sure = sure
        self.son_durum = son_durum
        super().__init__(f'{ad}: {sure:g} sn sınırı, süreç rc={kod}, son durum={son_durum}')

    def __reduce__(self):
        # Paralel UEFI kâhinleri hatayı ProcessPoolExecutor üzerinden geri taşır.
        return type(self), (self.ad, self.sure, self.kod, self.son_durum)


def vcpu_saati(q):
    """Tek vCPU'nun Linux zamanlayıcısında gerçekten çalıştığı saniyeler."""
    cpular = q.call('query-cpus-fast')
    if len(cpular) != 1 or not Path('/proc/self/stat').exists():
        return time.monotonic
    dosya = Path(f"/proc/{cpular[0]['thread-id']}/stat")
    hz = os.sysconf('SC_CLK_TCK')

    def oku():
        try:
            # comm boşluk ve parantez içerebilir. utime/stime alanları 14 ve 15.
            v = dosya.read_bytes().rsplit(b')', 1)[1].split()
            return (int(v[11]) + int(v[12])) / hz
        except FileNotFoundError:
            return time.monotonic()
    return oku


@contextmanager
def dosya_bildirimi(yol):
    """UART yazımında veya QMP soketi oluşturulunca uyan. Sonucu her zaman asıl kâhin belirler."""
    if yol is None or sys.platform != 'linux':
        yield None
        return
    import ctypes
    import select
    c = ctypes.CDLL(None)
    if not hasattr(c, 'inotify_init1') or not hasattr(c, 'inotify_add_watch'):
        yield None
        return
    fd = c.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
    if fd < 0:
        yield None
        return
    try:
        # İlk okumadan önce izle. Henüz oluşmayan dosyada eski yoklama
        # aralığı korunur. Dizin için IN_CREATE, seri dosya için
        # IN_MODIFY ve IN_CLOSE_WRITE.
        maske = 0x100 if Path(yol).is_dir() else 0x02 | 0x08
        if c.inotify_add_watch(fd, os.fsencode(yol), maske) < 0:
            yield None
            return
        olaylar = select.poll()
        olaylar.register(fd, select.POLLIN)

        def degisimi_bekle(kalan):
            # UART susarken de süreç çıkışı ve ilerleme sınırını denetle.
            if olaylar.poll(min(250, max(1, int(kalan*1000)))):
                os.read(fd, 4096)
        yield degisimi_bekle
    finally:
        os.close(fd)


def bekle(ad, oku, uygun=bool, *, sure=15, aralik=.01, surec=None,
          ilerleme=None, saat=time.monotonic, bildirim=None):
    with dosya_bildirimi(bildirim) as degisim:
        return _bekle(ad, oku, uygun, sure, aralik, surec, ilerleme, saat, degisim)


def _bekle(ad, oku, uygun, sure, aralik, surec, ilerleme, saat, degisim):
    # Sabit üst sınır, sahte ilerleme ve durmuş vCPU için de geçerli.
    etkin = ilerleme is not None or saat is not time.monotonic
    son = time.monotonic() + sure * (4 if etkin else 1)
    durma = saat() + sure if etkin else None
    en_ileri = None
    while True:
        durum = oku()
        if uygun(durum):
            return durum
        kalan = son - time.monotonic()
        if etkin:
            simdi = saat()
            konum = ilerleme(durum) if ilerleme else None
            if ilerleme and (en_ileri is None or konum > en_ileri):
                en_ileri = konum
                durma = simdi + sure
            kalan = min(kalan, durma - simdi)
        rc = surec.poll() if surec is not None else None
        if rc is not None or kalan <= 0:
            ozet = repr(durum)
            if len(ozet) > 1200:
                ozet = ozet[:160] + ' … ' + ozet[-1024:]
            raise BeklemeAsimi(ad, sure, rc, ozet)
        if degisim:
            degisim(kalan)
        else:
            time.sleep(min(aralik, kalan))


def gozle(ad, sure, denetle, *, surec=None, aralik=.1):
    """Boşta bekleme veya hız deneyi boyunca her örneği denetle."""
    bas = time.monotonic()
    def ornek():
        denetle()
        return time.monotonic() - bas
    return bekle(ad, ornek, lambda gecen: gecen >= sure, sure=sure+2, aralik=aralik, surec=surec)


def seri_oku(yol):
    try:
        return yol.read_bytes()
    except FileNotFoundError:
        return b''


def hlt_bekle(komut, surec, sure=5):
    return bekle('vCPU HLT', lambda: komut('human-monitor-command', {'command-line':'info registers'}),
                 lambda r: 'HLT=1' in r, sure=sure, surec=surec)


def qmp_baglan(yol, surec, *, sure=10, okuma_suresi=10):
    """Unix soketi bind ile görünür; hazır saymak için gerçek bağlantıyı tut."""
    def dene():
        sock = socket.socket(socket.AF_UNIX)
        try:
            sock.settimeout(min(1, sure))
            sock.connect(str(yol))
            sock.settimeout(okuma_suresi)
            return sock
        except (FileNotFoundError, ConnectionRefusedError, BlockingIOError, TimeoutError) as hata:
            sock.close()
            return str(hata)
        except BaseException:
            sock.close()
            raise

    return bekle(f'QMP bağlantısı {yol}', dene, lambda s: isinstance(s, socket.socket),
                 sure=sure, surec=surec, bildirim=Path(yol).parent)


def tik_bekle(oku, adet=2, *, surec=None):
    ilk = oku()
    return bekle(f'konuk tik sayacı {ilk}+{adet}', oku, lambda n: n-ilk >= adet,
                 sure=5, aralik=.002, surec=surec)


def tam_seri(ad, oku, beklenen, surec, sure, *, seri=None):
    def tamam(veri):
        if not beklenen.startswith(veri):
            raise AssertionError(f'{ad}: seri uyuşmadı, son baytlar={veri[-240:]!r}')
        return veri == beklenen
    return bekle(ad, oku, tamam, sure=sure, surec=surec, bildirim=seri)


def konuk_sayaci(dizin, komut, sembol, *, elf=None):
    """ELF sembolünü bir kez çöz; QMP üzerinden geçerli sayaç değerini oku."""
    tablo = subprocess.check_output(['nm','-n',str(elf or dizin/'k.elf')],text=True)
    adres, = [int(t.split()[0],16) for t in tablo.splitlines()
              if len(t.split()) == 3 and t.split()[2] == sembol]
    hedef = (dizin/f'{sembol}-sayac.bin').resolve()
    def oku():
        komut('pmemsave', {'val':adres,'size':8,'filename':str(hedef)})
        return int.from_bytes(hedef.read_bytes(),'little')
    return oku
