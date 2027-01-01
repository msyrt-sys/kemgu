"""[D-1077] Disk kalıcılaştırması bir saniyeyi aşınca komut başarılı kalır.

Yüklü konakta fdatasync saniyeler sürer, gerçek bellek de SYNCHRONIZE CACHE'i uzun
tutabilir. Çekirdek bunu aygıt arızası sayıp diski düşürüyordu. İkinci deney aynı
sırada belleği söker: yanıt gelmeyecekse uzun sınırın dolması beklenmez.
"""
import os
from pathlib import Path
import re
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from bekle import bekle
from buyuk_disk_kahin import buyuk_bolum
from dalga12_kahin import boot
from surec_imaj import usb_hazirla
from surec_kahin import SurecConsole

MS = 4000
os.environ['KEMGU_KONUK_FLUSH'] = 'gercek'   # başlatıcı FLUSH'ı konaktan kesmesin
IMAJ = 'yavas-hedef.img'
HAZIR = b'KABUK_HAZIR\n'


def komut(c, satir, sure):
    ilk = c.ser.stat().st_size
    c.input(satir)
    return bekle(satir, lambda: c.ser.read_bytes()[ilk:], lambda v: v.endswith(HAZIR),
                 sure=sure, surec=c.p, bildirim=c.ser)


def gecikme(w):
    return (w / 'dalga12-qemu.log').read_bytes().count(b'YAVAS_FLUSH ' + IMAJ.encode())


def kos(w, aygit):
    """Hedef disk SATA ya da ek USB bellek. Yalnız hedefin imajı gecikir."""
    bolum = 'sata0p1' if aygit == 'sata' else 'usb1p1'
    usb = usb_hazirla(w, {})
    diskler = {ad: buyuk_bolum(w / (IMAJ if ad == aygit else f'yavas-{ad}.img'), ad == 'sata')
               for ad in ('sata', 'nvme', 'usb')}
    with boot(w, usb[0], diskler['nvme'], diskler['sata'], usb2=diskler['usb'], ram='384M',
              ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        # Kirli işaretin yazımı kalıcılaştırılmadan komut dönmez.
        for satir in (f'bagla --yazilabilir {bolum}', 'sync'):
            bas = time.monotonic()
            once = gecikme(w)
            yanit = komut(c, satir, 60)
            sure = time.monotonic() - bas
            assert HAZIR in yanit and b'HATA ' not in yanit.replace(
                b'KABUK HATA ahci MSI zaman asimi; yoklama\n', b''), (aygit, satir, yanit)
            assert gecikme(w) > once and sure > MS / 1000, (satir, once, gecikme(w), sure)
            print(f'YAVAS_FLUSH {aygit} {satir.split()[0]} {sure:.2f} sn', flush=True)
        c.expected = c.output()
        c.shutdown()


def sok(w):
    usb = usb_hazirla(w, {})
    sata, nvme = (buyuk_bolum(w / f'yavas-{ad}.img') for ad in ('sata', 'nvme'))
    hedef = buyuk_bolum(w / IMAJ)
    ek = ('-nic', 'none', '-drive', f'if=none,id=u2,format=raw,file={hedef.disk}',
          '-device', 'usb-storage,bus=x.0,drive=u2,id=cek')
    with boot(w, usb[0], nvme, sata, ram='384M', ag_aygitlari=ek) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        # QEMU ek belleği bu sırada ilk porta takar. Açılış belleği usb1 olur.
        acilis = re.search(rb'^ACILIS_BOLUMU /diskler/(usb\d)p', seri.read_bytes(), re.M)
        bolum = 'usb1p1' if acilis[1] == b'usb0' else 'usb0p1'
        ilk = seri.stat().st_size
        c.input(f'bagla --yazilabilir {bolum}')
        bekle('kalıcılaştırma başladı', lambda: gecikme(w), sure=20, surec=p)
        # QMP yanıtı uçuştaki fdatasync bitince gelir. CSW artık gönderilmez.
        q.call('device_del', {'id': 'cek'})
        bas = time.monotonic()
        yanit = bekle('sökülen aygıtın hatası', lambda: seri.read_bytes()[ilk:],
                      lambda v: v.endswith(HAZIR), sure=10, surec=p, bildirim=seri)
        assert re.search(rb'^HATA usb ', yanit, re.M), yanit
        print(f'YAVAS_FLUSH sökme {time.monotonic()-bas:.2f} sn', flush=True)
        q.call('quit')
        assert p.wait(timeout=30) == 0


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    so = w / 'yavas_flush.so'
    subprocess.run([os.environ.get('CC', 'gcc'), '-shared', '-fPIC', '-Wall', '-Wextra', '-Werror',
                    str(Path(__file__).with_suffix('.c')), '-o', str(so), '-ldl'], check=True)
    os.environ.update(LD_PRELOAD=str(so), KEMGU_FLUSH_MS=str(MS), KEMGU_FLUSH_DOSYA=IMAJ)
    kos(w, 'usb')
    kos(w, 'sata')
    sok(w)
    print('YAVAS_FLUSH OK', flush=True)
