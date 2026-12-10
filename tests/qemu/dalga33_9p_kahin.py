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
    aygit = f'local,path={paylasim},mount_tag=k33,security_model=none'
    with boot(w, usb[0], nvme, sata, klavye='ps2',
              ag_aygitlari=('-nic', 'none', '-virtfs', aygit)) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        c.run('bagla 9p yanlis /paylasim', b'HATA 9p etiket bulunamadi\n')
        c.run('bagla 9p k33 /paylasim')
        c.run('bagla 9p k33 /paylasim', b'HATA 9p zaten bagli\n')
        c.run('ls /paylasim', b'alt/\n')
        c.run('ls /paylasim/alt', f'{dosya.name}\n'.encode())
        c.run('cat /paylasim/alt/ornek.txt', dosya.read_bytes())
        c.run('cat /paylasim/alt/olmayan', b'HATA 9p yolun tamami bulunamadi\n')
        c.run('yaz /paylasim/alt/ornek.txt izin-yok', b'HATA 9p salt okunur\n')
        c.run('cd /paylasim/alt')
        c.run('pwd', b'/paylasim/alt\n')
        c.run('cat ornek.txt', dosya.read_bytes())
        c.run('bagla 9p-ayir /paylasim')
        c.run('pwd', b'/\n')
        c.run('bagla 9p k33 /paylasim')
        c.run('cat /paylasim/alt/ornek.txt', dosya.read_bytes())
        c.shutdown()
    assert dosya.read_bytes() == b'Bu dosya KEMGU diskinde bulunmaz.\n' * 150
    print('9P OK etiket, dizin, cok parcali okuma, hata ve yeniden baglama')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
