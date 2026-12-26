"""Üretilen ya da küçültülen programı (ve derleyiciyi) bellek, süre ve çıktı sınırıyla koştur.

Rastgele ya da yarım küçültülmüş bir program sınırsız bellek isteyebilir; konaktaki öteki süreçleri düşürmemesi için HER alt
süreç buradan geçer. Normal koşuda `RLIMIT_AS` (2 GB). ASan gölge belleği adres alanını baştan ayırdığı için orada
`RLIMIT_AS` kullanılamaz: varsa `systemd-run --scope` ile MemoryMax, her durumda ASan'ın kendi `hard_rss_limit_mb` sınırı.
Çıktı borudan değil sınırlı boyda dosyadan okunur (sonsuz yazan program çağıranı da büyütmesin). Windows'ta `resource`
yoktur; orada yalnız süre sınırı uygulanır."""
import os
import shutil
import signal
import subprocess
import tempfile
import time
try:
    import resource
except ImportError:      # Windows
    resource = None

BELLEK = 2_000_000 << 10            # `ulimit -v 2000000`
CIKTI = 64 << 20
POSIX = resource is not None
_kapsam = None


class Sonuc:
    """`kod`: çıkış kodu (sinyal eksi). `durum`: '' koştu · 'ZAMAN' · 'BELLEK' · 'ÇIKTI' (çıktı sınırı)."""
    def __init__(self, kod, cikti, hata, durum):
        self.kod, self.cikti, self.hata, self.durum = kod, cikti, hata, durum


def _sinirla(bellek):
    def f():
        if bellek:
            resource.setrlimit(resource.RLIMIT_AS, (bellek, bellek))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (CIKTI, CIKTI))
    return f


def _kapsam_var():
    """Kullanıcı düzeyinde `systemd-run --scope` çalışıyor mu (CI kapsayıcısında çoğu kez çalışmaz)."""
    global _kapsam
    if _kapsam is None:
        _kapsam = bool(shutil.which('systemd-run')) and subprocess.run(
            ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=64M', '--', 'true'], capture_output=True).returncode == 0
    return _kapsam


def _bekle(p, sure):
    """(kod, tepe KB); süre dolarsa süreç grubu öldürülür ve kod None döner."""
    if not POSIX:
        try:
            return p.wait(sure), 0
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            return None, 0
    son, ara = time.monotonic()+sure, .001
    while True:
        pid, st, ru = os.wait4(p.pid, os.WNOHANG)
        if pid:
            p.returncode = os.waitstatus_to_exitcode(st)
            return p.returncode, ru.ru_maxrss
        if time.monotonic() > son:
            os.killpg(p.pid, signal.SIGKILL)
            _, st, ru = os.wait4(p.pid, 0)
            p.returncode = os.waitstatus_to_exitcode(st)
            return None, ru.ru_maxrss
        time.sleep(ara)
        ara = min(ara*1.5, .02)


def kos(komut, sure, asan=False, ortam=None, stdout=None, bellek=BELLEK):
    """`komut`u koştur. `stdout`: açık ikili dosya verilirse çıktı oraya gider (`Sonuc.cikti` boş kalır)."""
    ortam = {**os.environ, **(ortam or {})}
    komut = [str(x) for x in komut]
    if asan:
        ortam['ASAN_OPTIONS'] = ':'.join(x for x in (ortam.get('ASAN_OPTIONS'), f'hard_rss_limit_mb={bellek >> 20}') if x)
        if POSIX and _kapsam_var():
            komut = ['systemd-run', '--user', '--scope', '-q', '-p', f'MemoryMax={bellek}', '-p', 'MemorySwapMax=0', '--', *komut]
    with tempfile.TemporaryFile() as c, tempfile.TemporaryFile() as h:
        p = subprocess.Popen(komut, stdin=subprocess.DEVNULL, stdout=stdout or c, stderr=h, env=ortam, start_new_session=POSIX,
                             preexec_fn=_sinirla(0 if asan else bellek) if POSIX else None)
        try:
            kod, tepe = _bekle(p, sure)
        except BaseException:
            if POSIX and p.returncode is None:
                os.killpg(p.pid, signal.SIGKILL)
            raise
        c.seek(0)
        h.seek(0)
        cikti, hata = c.read(CIKTI), h.read(1 << 20)
    durum = ''
    if kod is None:
        durum = 'ZAMAN'
    elif POSIX and kod == -signal.SIGXFSZ:
        durum = 'ÇIKTI'
    elif kod and (kod == -9 or kod == 137 or tepe << 10 > bellek*3//4
                  or any(x in hata for x in (b'bellek bitti', b'tahsis basarisiz', b'tahsis edilemedi', b'bellek yetersiz', b'hard rss limit', b'out of memory', b'std::bad_alloc'))):
        durum = 'BELLEK'
    return Sonuc(-9 if kod is None else kod, cikti, hata, durum)
