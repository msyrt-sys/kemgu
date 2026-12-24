"""FLUSH sırası ve güç kesintisi. Konuk diski yalnız build altındaki yerel imajdır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import monotonic
import argparse
import os
import selectors
import shutil
import struct
import subprocess

from importlib.util import find_spec
if __name__ == '__main__' and (os.name == 'nt' or not find_spec('PIL')
        or not all(shutil.which(x) for x in ('qemu-system-x86_64', 'mkfs.fat', 'sgdisk', 'fsck.fat'))):
    print('ATLANDI (QEMU, PIL, disk araçları veya POSIX yok): kesinti')
    raise SystemExit(0)

from ortak80 import ist, imaj, fat_oku, korunan, oturum, Fat
from nbd80 import aygit
from seri_kosucu import KAYIT_SINIRI

KOK = '/diskler/nvme0p4/'


@contextmanager
def baslat(w, d, p):
    baslangic = monotonic()
    d.mkdir()
    with aygit(d, p) as (depo, drive):
        cmd = ['-M', 'q35', '-m', '256M', '-display', 'none', '-vga', 'none',
               '-no-reboot', '-nic', 'none', '-kernel', str(w/'k.elf'),
               '-device', 'qemu-xhci,id=x', '-drive', drive,
               '-device', 'nvme,drive=d,serial=K80', '-trace', 'enable=pci_nvme_flush_ns']
        with oturum(d, cmd, True) as (q, s):
            q.call('cont')
            bas = s.bekle(sure=25)
            assert bas.count(b'KEMGU BAGLI /diskler/nvme0p4\n') == 1, bas[-500:]
            if os.environ.get('KEMGU_KESINTI_SAYAC') == '1':
                sure = monotonic()-baslangic
                print('G73 açılış', d.name, sure, 'KVM', q.call('query-kvm')['enabled'],
                      sayac(q), flush=True)
            yield depo, q, s
        # oturum her çıkışta QEMU'yu SIGKILL ile sonlandırıp bekler.


def komut(s, metin):
    v = s.komut(metin, sure=15)
    assert b'HATA' not in v and b'PANIK' not in v, (metin, v[-250:])
    return v


def geldi(depo, s, sure=10, *, gonderim=None):
    """Yazma kilidini beklerken seriyi boşalt. Okunmayan soket dolarsa QEMU UART'ı, çekirdek de istem yankısını
    bekler ve disk yazısı hiç çıkmaz (KVM'de her koşuda; yankı bayt başına ayrı soket tamponu tüketir)."""
    bas = monotonic() if gonderim is None else gonderim
    with selectors.DefaultSelector() as sec:
        sec.register(depo.al, selectors.EVENT_READ)
        sec.register(s.fd, selectors.EVENT_READ)
        while (kalan := bas+sure-monotonic()) > 0:
            for anahtar, _ in sec.select(kalan):
                if anahtar.fileobj is depo.al:
                    an, = struct.unpack('<d', depo.al.recv(8))
                    if os.environ.get('KEMGU_KESINTI_SAYAC') == '1':
                        print('G73 NBD kilit ve bildirim sn', an-bas, monotonic()-an, flush=True)
                    return True
                try:
                    veri = os.read(s.fd, 8192)
                except BlockingIOError:
                    continue
                if not veri:
                    raise EOFError('Kilit öncesi seri bağlantı kapandı')
                s.kaydet('al', veri)
                s.bekleyen.extend(veri)
                if len(s.bekleyen) > KAYIT_SINIRI:
                    raise ValueError('Seri işaret 8 MiB içinde gelmedi')
    return False


def gruplar(iz):
    sonuc, grup = [], []
    for x in iz:
        if x != -1:
            grup.append(x)
        elif grup:
            sonuc.append(grup)
            grup = []
    assert not grup, ('son FLUSH eksik', grup)
    return sonuc


def sayac(q):
    # Yalnız tamamlanan QEMU isteklerini say. NBD yanıtını bekleyen FLUSH
    # henüz toplamda görünmez. Zamanları nanosaniye olarak sakla.
    veri = ist(q, 'd')
    return {ad: veri[ad] for tur in ('rd', 'wr', 'flush')
            for ad in (tur+'_operations', tur+'_total_time_ns')}


def sira(w, p, l, r):
    # İkinci kısa dosyanın veri, günlük, FAT ve dizin konumlarını BPB'den hesapla.
    b = fat_oku(p, l, r)
    ayr, = struct.unpack_from('<H', b, 14)
    fs, = struct.unpack_from('<I', b, 36)
    bas = l+1
    kok = bas+ayr+2*fs
    hedef = [[bas+8], [bas+6, bas], [kok+2], list(range(bas+9, bas+14)), [bas+8],
             [bas+ayr, bas+ayr+fs], [kok], [bas+1, bas+7], [bas+8]]
    olc = os.environ.get('KEMGU_KESINTI_SAYAC') == '1'
    with baslat(w, w/'sira', p) as (depo, q, s):
        assert b'BOLUM kabul 0 ret 0 son_bosaltma 0' in komut(s, 'bolum durum')
        komut(s, 'yaz '+KOK+'a.txt kalici')
        komut(s, 'sync')
        durum = komut(s, 'bolum durum')
        assert b'BOLUM /diskler/nvme0p4 ' in durum and b' bos ' in durum and b' dolu ' in durum
        kabul = sum(x != -1 for x in depo.iz)
        assert kabul and f'BOLUM kabul {kabul} ret 0 son_bosaltma {kabul}'.encode() in durum, durum
        depo.iz.clear()
        # İkinci dosyanın ilk yazısını izleyen FLUSH henüz yanıt alamaz.
        if olc:
            ilk = sayac(q)
        depo.dur = 2
        baslangic = monotonic()
        s.gonder(('yaz '+KOK+'b.txt ikinci\r').encode())
        assert geldi(depo, s, gonderim=baslangic) and depo.iz == [bas+8, -1], depo.iz
        if olc:
            kilit = monotonic()
            bekleyen = sayac(q)
        assert q.call('query-status')['running']
        assert depo.iz == [bas+8, -1]
        if olc:
            serbest = monotonic()
        depo.devam.set()
        assert b'HATA' not in s.bekle(sure=15)
        assert gruplar(depo.iz) == hedef, depo.iz
        n = len(depo.iz)
        komut(s, 'sync')
        assert gruplar(depo.iz[n:]) == [[bas+6, bas], [bas+8]]
        if olc:
            bitti = monotonic()
            son = sayac(q)
            fark = {k: son[k]-v for k, v in ilk.items()}
            assert all(n >= 0 for n in fark.values()), fark
            assert fark['wr_operations'] == sum(x != -1 for x in depo.iz), fark
            # QMP aygıt istatistiği ile NBD sunucusu farklı katmanları izler.
            # FLUSH sırası için aşağıda NBD kaydı ve NVMe izi birlikte sınanır.
            print('G73 NBD FLUSH', depo.iz.count(-1))
            print('G73 kilitte tamamlanan yazma ve FLUSH',
                  *(bekleyen[k]-ilk[k] for k in ('wr_operations', 'flush_operations')))
            print('G73 komut → kilit → bırakma → sync sn',
                  kilit-baslangic, serbest-kilit, bitti-serbest, fark)
        say = (w/'sira/qemu.log').read_bytes().count(b'pci_nvme_flush_ns')
        assert say >= 2*len(hedef)+4, say
        print('FLUSH OK', w.name, 'NBD', depo.iz.count(-1), 'grup', len(hedef)+2, flush=True)
        return n


def kes(w, kaynak, l, r, nokta, veri):
    with TemporaryDirectory(dir=w) as td:
        d = Path(td)
        p = d/'kes.img'
        shutil.copyfile(kaynak, p)
        once = korunan(p, l, r)
        with baslat(w, d/'ilk', p) as (depo, q, s):
            komut(s, 'yaz '+KOK+'a.txt kalici')
            komut(s, 'sync')
            depo.iz.clear()
            depo.dur = nokta
            gonderim = monotonic()
            s.gonder(('yaz '+KOK+'b.txt '+veri+'\r').encode())
            assert geldi(depo, s, gonderim=gonderim), (nokta, depo.iz)
            depo.kesildi = True
            assert len(depo.iz) == nokta
            # Etkin günlük kalıcıysa kurtarma tamamlanmış işlemi yeniden yürütür.
            iz = depo.iz[:-1]
            basliklar = [i for i, x in enumerate(iz) if x == l+9]
            yayin = len(basliklar) >= 2 and -1 in iz[basliklar[1]+1:]
        with baslat(w, d/'son', p) as (_, _, s):
            assert b'kalici' in komut(s, 'cat '+KOK+'a.txt').splitlines()
            komut(s, 'sync')
        assert once == korunan(p, l, r)
        b = fat_oku(p, l, r)
        fat = Fat(b)
        assert fat.get('a.txt') == b'kalici'
        assert ('b.txt' in fat.directory(fat.root)) == yayin, (nokta, iz)
        if yayin:
            assert fat.get('b.txt') == veri.encode()
        fs = d/'son.fat'
        fs.write_bytes(b)
        subprocess.run(['fsck.fat', '-n', fs], check=True, stdout=subprocess.PIPE)
        return yayin


def kos(w, c, adet):
    w.mkdir(exist_ok=True)
    subprocess.run(['bash', 'test/bm_x86_kabuk_harness.sh'], check=True, env=dict(
        os.environ, BM_DERLEYICI='build/'+c, BM_CALISMA_DIZINI=str(w), BM_YALNIZ_DERLE='1'))
    p, l, r = imaj(w)
    prova = w/'sira.img'
    shutil.copyfile(p, prova)
    n = sira(w, prova, l, r)
    # İki eski örneklem de aynı FLUSH sırasına uygulanır.
    for tohum in (80, 81):
        ornekle(w, p, l, r, n, adet, tohum)


def ornekle(w, p, l, r, n, adet, tohum):
    rng = Random(tohum)
    noktalar = [rng.randint(1, n) for _ in range(adet)]
    with ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(kes, w, p, l, r, i, f'kes{j:03d}') for j, i in enumerate(noktalar)]
        say = sum(islem.result() for islem in isler)
    assert 0 < say < adet, noktalar
    print('KESINTI OK', tohum, adet, 'yayın öncesi', adet-say, 'sonrası', say, 'farklı konum', len(set(noktalar)), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--uzun', action='store_true')
    a = p.parse_args()
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='kes80-') as td:
        kos(Path(td).resolve()/'codegen', 'codegen', 100 if a.uzun else 10)
    print('KESINTI SURE', round(monotonic()-bas, 2))
