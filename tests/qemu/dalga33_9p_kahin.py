"""QEMU 9p üzerinden konuğun okuduğu veriyi konak dosyalarıyla karşılaştır."""

import os
from pathlib import Path
from stat import S_IMODE
import sys

from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w):
    paylasim = w / 'paylasim'
    paylasim.mkdir()
    (paylasim / 'alt').mkdir()
    dosya = paylasim / 'alt' / 'ornek.txt'
    dosya.write_bytes(b'Bu dosya KEMGU diskinde bulunmaz.\n' * 150)
    usb, nvme, sata = imajlar(w, {})
    aygit = f'local,path={paylasim},mount_tag=k33,security_model=none,readonly=on'
    yazilabilir = w / 'yazilabilir'
    yazilabilir.mkdir()
    (yazilabilir / 'alt').mkdir()
    yaz_aygiti = f'local,path={yazilabilir},mount_tag=k33rw,security_model=none'
    with boot(w, usb[0], nvme, sata, klavye='ps2',
              ag_aygitlari=('-nic', 'none', '-virtfs', aygit, '-virtfs', yaz_aygiti)) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        c.run('bagla 9p yanlis /paylasim', b'HATA 9p etiket bulunamadi\n')
        c.run('bagla 9p k33 /paylasim')
        c.run('bagla 9p k33 /paylasim', b'HATA 9p zaten bagli\n')
        c.run('ls /paylasim', b'alt/\n')
        c.run('ls /paylasim/alt', f'{dosya.name}\n'.encode())
        c.run('cat /paylasim/alt/ornek.txt', dosya.read_bytes())
        c.run('cat /paylasim/alt/olmayan', b'HATA 9p yolun tamami bulunamadi\n')
        c.run('yaz /paylasim/alt/ornek.txt izin-yok', b'HATA 9p errno 30\n')
        c.run('stat /paylasim/alt/ornek.txt', nitelik(dosya))
        c.run('kip 640 /paylasim/alt/ornek.txt', b'HATA 9p errno 30\n')
        c.run('dokun 1700000123 /paylasim/alt/ornek.txt', b'HATA 9p errno 30\n')
        c.run('cd /paylasim/alt')
        c.run('pwd', b'/paylasim/alt\n')
        c.run('cat ornek.txt', dosya.read_bytes())
        c.run('bagla 9p-ayir /paylasim')
        c.run('pwd', b'/\n')
        c.run('bagla 9p k33 /paylasim')
        c.run('cat /paylasim/alt/ornek.txt', dosya.read_bytes())
        c.run('bagla 9p-ayir /paylasim')
        yazma_kos(c, yazilabilir)
        c.shutdown()
    assert dosya.read_bytes() == b'Bu dosya KEMGU diskinde bulunmaz.\n' * 150
    assert [p.name for p in yazilabilir.iterdir()] == ['alt']
    assert not list((yazilabilir / 'alt').iterdir())
    print('9P OK etiket, dizin, cok parcali okuma, hata ve yeniden baglama')


def yazma_kos(c, paylasim):
    kaynak = paylasim / 'yeni.txt'
    hedef = paylasim / 'alt' / 'tasinan.txt'
    c.run('bagla 9p k33rw /paylasim')
    c.run('yaz /paylasim/yeni.txt ilk deger')
    assert kaynak.read_bytes() == b'ilk deger'
    c.run('yaz /paylasim/yeni.txt a')
    assert kaynak.read_bytes() == b'a'
    c.run('mv /paylasim/yeni.txt /ram/yeni.txt', b'HATA 9p farkli baglama noktasi\n')
    assert kaynak.read_bytes() == b'a'
    c.run('mv /paylasim/yeni.txt /paylasim/alt/tasinan.txt')
    assert not kaynak.exists() and hedef.read_bytes() == b'a'
    c.run('cat /paylasim/alt/tasinan.txt', b'a\n')
    zamanla(hedef)
    c.run('stat /paylasim/alt/tasinan.txt', nitelik(hedef))
    c.run('kip 640 /paylasim/alt/tasinan.txt')
    assert S_IMODE(hedef.stat().st_mode) == 0o640
    c.run('dokun 1700000123 /paylasim/alt/tasinan.txt')
    assert hedef.stat().st_mtime_ns == 1_700_000_123_000_000_000
    assert hedef.stat().st_atime_ns == 1_600_000_000_123_456_789
    c.run('stat /paylasim/alt/tasinan.txt', nitelik(hedef))
    c.run('dokun -1 /paylasim/alt/tasinan.txt', b'HATA gecersiz unix saniyesi\n')
    c.run('kip 860 /paylasim/alt/tasinan.txt', b'HATA kip <000-777> <yol>\n')
    c.run('stat /ram/dosya', b'HATA 9p paylasim yolu gerekli\n')
    c.run('sil /paylasim/alt/tasinan.txt')
    assert not hedef.exists()
    c.run('sil /paylasim/alt/tasinan.txt', b'HATA 9p errno 2\n')
    c.run('sil /paylasim', b'HATA 9p kok dizin islemi\n')
    print('9P YAZ OK konak baytlari, kisaltma, tasima, silme ve hata')


def zamanla(yol):
    os.utime(yol, ns=(1_600_000_000_123_456_789, 1_650_000_000_987_654_321))


def nitelik(yol):
    s = yol.stat()
    satirlar = [f'kip {S_IMODE(s.st_mode) & 0o777:03o} {s.st_uid} {s.st_gid} {s.st_size}']
    for ad, ns in (('erisim', s.st_atime_ns), ('icerik', s.st_mtime_ns), ('nitelik', s.st_ctime_ns)):
        saniye, nanosaniye = divmod(ns, 10**9)
        satirlar.append(f'{ad} {saniye} {nanosaniye}')
    return ('\n'.join(satirlar) + '\n').encode()


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
