"""QEMU 9p üzerinden konuğun okuduğu veriyi konak dosyalarıyla karşılaştır."""

from pathlib import Path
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
    c.run('sil /paylasim/alt/tasinan.txt')
    assert not hedef.exists()
    c.run('sil /paylasim/alt/tasinan.txt', b'HATA 9p errno 2\n')
    c.run('sil /paylasim', b'HATA 9p kok dizin islemi\n')
    print('9P YAZ OK konak baytlari, kisaltma, tasima, silme ve hata')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
