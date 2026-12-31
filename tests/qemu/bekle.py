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
    return _saat(q.call('query-cpus-fast'))


def _saat(cpular):
    """En çok çalışan vCPU. SMP'de eşzamanlı süreler toplanmaz."""
    if not cpular or not Path('/proc/self/stat').exists():
        return time.monotonic
    yollar = [Path(f"/proc/{c['thread-id']}/stat") for c in cpular]
    hz = os.sysconf('SC_CLK_TCK')

    def tik(yol):
        # comm boşluk ve parantez içerebilir. utime/stime alanları 14 ve 15.
        v = yol.read_bytes().rsplit(b')', 1)[1].split()
        return int(v[11]) + int(v[12])

    def oku():
        try:
            return max(map(tik, yollar)) / hz
        except OSError:
            # Süreç çıkışını poll() bildirecek. Saat kökenini değiştirme.
            return None

    son = oku()
    if son is None:
        return time.monotonic

    def saat():
        nonlocal son
        son = max(son, oku() or 0)
        return son
    return saat


def konuk_izle(surec, komut, seri):
    """Aynı QEMU'nun olay beklemelerine zaman ve UART kaynağını bağla."""
    saat = _saat(komut('query-cpus-fast'))

    def boy(_):
        try:
            return seri.stat().st_size
        except FileNotFoundError:
            return 0

    # Yeniden bağlanan soketlerde dosya yerine alınan bayt sayısı var.
    surec.kemgu_iz = saat, seri if callable(seri) else boy
    return saat


class EkranIzi:
    """Yalnız hedefle eşleşen satır sayısının yeni rekoru ilerlemedir."""

    def __init__(self, surec, hedef, adim):
        self.iz = getattr(surec, 'kemgu_iz', None)
        self.hedef, self.adim = hedef, adim
        self.en_iyi = 0

    def gozle(self, veri):
        # Farklı aday satırlar ve farklı kareler birbirini tamamlayamaz.
        n = self.adim
        sayi = sum(veri[i:i+n] == self.hedef[i:i+n] for i in range(0, len(self.hedef), n))
        self.en_iyi = max(self.en_iyi, sayi)

    def __call__(self, _):
        return self.en_iyi, self.iz[1](None) if self.iz else 0


def _dosya_izle(yol):
    import ctypes
    c = ctypes.CDLL(None)
    if not hasattr(c, 'inotify_init1') or not hasattr(c, 'inotify_add_watch'):
        return None
    fd = c.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
    if fd < 0:
        return None
    # Dizin için IN_CREATE, seri dosya için IN_MODIFY ve IN_CLOSE_WRITE.
    maske = 0x100 if Path(yol).is_dir() else 0x02 | 0x08
    if c.inotify_add_watch(fd, os.fsencode(yol), maske) < 0:
        os.close(fd)
        return None
    return fd


@contextmanager
def dosya_bildirimi(yol, surec=None, aralik=.01):
    """UART, QMP soketi veya süreç çıkışında uyan. Sonucu kâhin belirler."""
    if callable(yol):
        # Aynı UART üzerinde ardışık satırlar açık izleyiciyi paylaşabilir.
        yield yol
        return
    if sys.platform != 'linux':
        yield None
        return
    import select
    from math import ceil
    # İlk okumadan önce izle. Dosya yoksa QMP durumunu eski aralıkla
    # yokla, ama konuk çıkarsa bu aralığın dolmasını da bekleme.
    fd = _dosya_izle(yol) if yol is not None else None
    cikis = None
    try:
        if hasattr(os, 'pidfd_open') and isinstance(surec, subprocess.Popen):
            try:
                cikis = os.pidfd_open(surec.pid)
            except OSError:
                pass
        if fd is None and cikis is None:
            yield None
            return
        olaylar = select.poll()
        for izlenen in (fd, cikis):
            if izlenen is not None:
                olaylar.register(izlenen, select.POLLIN)

        def degisimi_bekle(kalan):
            sinir = aralik if fd is None else .25
            for kaynak, olay in olaylar.poll(ceil(min(sinir, kalan) * 1000)):
                if kaynak == fd and olay & select.POLLIN:
                    os.read(fd, 4096)
        yield degisimi_bekle
    finally:
        if cikis is not None:
            os.close(cikis)
        if fd is not None:
            os.close(fd)


def konuk_tiki(oku):
    """Bu sayacın birimi saniye değil. Doğrudan tik_bekle ile kullanılır."""
    oku.kemgu_tik = True
    return oku


def _olay(oku):
    if getattr(oku, 'kemgu_tik', False) is True:
        raise ValueError('konuk tiki için tik_bekle kullanın')


def bekle(ad, oku, uygun=bool, *, sure=15, aralik=.01, surec=None,
          ilerleme=None, saat=time.monotonic, bildirim=None, tavan=None):
    # Eski olay beklemeleri, varsa izlenen vCPU ve UART ilerlemesini kullanır.
    _olay(oku)
    _olay(saat)
    if not callable(saat):
        raise TypeError('saat saniye döndüren bir çağrı olmalı')
    iz = getattr(surec, 'kemgu_iz', None) if sure <= 60 or tavan is not None else None
    if iz:
        if saat is time.monotonic:
            saat = iz[0]
        if ilerleme is None:
            ilerleme = iz[1]
    with dosya_bildirimi(bildirim, surec, aralik) as degisim:
        return _bekle(ad, oku, uygun, sure, aralik, surec, ilerleme, saat, degisim, iz, tavan=tavan)


def konak_bekle(ad, oku, uygun=bool, *, sure=15, aralik=.01, surec=None, bildirim=None):
    """Konak süresi. HLT ve UART trafiği bu son tarihi değiştiremez."""
    _olay(oku)
    with dosya_bildirimi(bildirim, surec, aralik) as degisim:
        return _bekle(ad, oku, uygun, sure, aralik, surec, None, time.monotonic, degisim)


def vcpu_bekle(ad, oku, uygun=bool, *, surec, sure=15, aralik=.01, bildirim=None):
    """Yalnız çalışan konuğun işi. HLT'de geçen süre veya tik hedefi için kullanma."""
    _olay(oku)
    iz = getattr(surec, 'kemgu_iz', None)
    if not iz or iz[0] is time.monotonic:
        raise ValueError('vCPU saati ölçülemiyor')
    with dosya_bildirimi(bildirim, surec, aralik) as degisim:
        return _bekle(ad, oku, uygun, sure, aralik, surec, None, iz[0], degisim,
                      iz if sure <= 60 else None)


def _bekle(ad, oku, uygun, sure, aralik, surec, ilerleme, saat, degisim, iz=None, *, tik=False, tavan=None):
    # Sabit üst sınır, sahte ilerleme ve durmuş vCPU için de geçerli.
    etkin = ilerleme is not None or saat is not time.monotonic
    bas = time.monotonic()
    # İzlenmeyen kısa tik beklemesinin eski konak tavanını da koru.
    sinir = sure if tik and not iz and sure <= 60 else sure * (4 if etkin else 1)
    # Sahte seri hareketi ve hiç koşmayan vCPU için de sonlu bütçe.
    son = bas + (min(55, sinir) if iz else sinir)
    if tavan is not None:
        # PXE açılışında mevcut uzun tavanı koru. Durma penceresi yine 15 sn.
        son = bas + tavan
    ilk = saat()
    durma = ilk + sure
    son_cpu, hareket = ilk, bas
    en_ileri = None
    while True:
        durum = oku()
        if uygun(durum):
            return durum
        duvar = time.monotonic()
        kalan = son - duvar
        if etkin:
            simdi = saat()
            konum = ilerleme(durum) if ilerleme else None
            if ilerleme and (en_ileri is None or konum > en_ileri):
                en_ileri = konum
                durma = simdi + sure
                hareket = duvar
            if iz:
                # Durdurulmuş QEMU'da bile QMP birkaç zaman dilimi tüketir.
                if not tik and simdi - son_cpu >= .1:
                    son_cpu, hareket = simdi, duvar
                kalan = min(kalan, hareket + min(sure, 15) - duvar)
            kalan = min(kalan, durma - simdi)
        rc = surec.poll() if surec is not None else None
        if rc is not None or kalan <= 0:
            ozet = repr(durum)
            if len(ozet) > 1200:
                ozet = ozet[:160] + ' … ' + ozet[-1024:]
            if iz:
                kaynak = 'duvar' if saat is time.monotonic else 'etkin'
                ozet += (f', konak={duvar-bas:.3f} sn, {kaynak}={simdi-ilk:.3f} sn, '
                         f'ilerleme={en_ileri!r}, seri={iz[1](None)} bayt')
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
    return konak_bekle(ad, ornek, lambda gecen: gecen >= sure, sure=sure+2, aralik=aralik, surec=surec)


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

    return konak_bekle(f'QMP bağlantısı {yol}', dene, lambda s: isinstance(s, socket.socket),
                        sure=sure, surec=surec, bildirim=Path(yol).parent)


def tik_bekle(oku, adet=2, *, ilk=None, surec=None, sure=5, aralik=.002, ad='konuk tik sayacı'):
    """Yalnız konuk sayacı ilerlemedir. Konak saati durmayı ve tavanı sınırlar."""
    if type(adet) is not int or adet <= 0:
        raise ValueError('pozitif tam tik sayısı gerekli')
    if ilk is None:
        ilk = oku()
    if type(ilk) is not int or ilk < 0:
        raise ValueError('konuk sayacı işaretsiz tam sayı olmalı')
    once = ilk

    def say():
        nonlocal once
        n = oku()
        if type(n) is not int or n < once:
            raise AssertionError(f'{ad}: geçersiz tik {once} → {n}')
        once = n
        return n

    iz = getattr(surec, 'kemgu_iz', None) if sure <= 60 else None
    return _bekle(f'{ad} {ilk}+{adet}', say, lambda n: n-ilk >= adet, sure, aralik,
                  surec, lambda n: n, time.monotonic, None, iz, tik=True)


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
