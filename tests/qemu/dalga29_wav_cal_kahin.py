"""cal komutunu FAT32 ve ext2 kaynak WAV'larıyla karşılaştırır."""
from io import BytesIO
from math import pi, sin
from pathlib import Path
import struct
import subprocess
import sys
import wave

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot, wait_for
from dalga29_ses_kahin import olc
from surec_imaj import imajlar


def wav():
    dosya = BytesIO()
    with wave.open(dosya, 'wb') as w:
        w.setparams((1, 2, 48000, 0, 'NONE', 'not compressed'))
        w.writeframes(b''.join(struct.pack('<h', round(6000 * sin(2 * pi * i / 32))) for i in range(12000)))
    return dosya.getvalue()


def duzenle(w, ext2):
    iyi = wav()
    bozuk = iyi[:20] + b'\x03\x00' + iyi[22:]
    dosyalar = {'iyi.wav': iyi, 'bozuk.wav': bozuk}
    usb, nvme, sata = imajlar(w, {}, dosyalar=dosyalar)
    if ext2:
        f = w / 'ses-kok'
        f.mkdir()
        for ad, veri in dosyalar.items():
            (f / ad).write_bytes(veri)
        imaj = w / 'ses-ext2.img'
        with imaj.open('wb') as g:
            g.truncate(64 * 1024 ** 2)
        subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', str(f), str(imaj)], check=True)
        nvme, = gpt(w / 'ses-nvme.img', [(imaj, 0, DATA)])
    return usb, nvme, sata


def kos(ana, w, ext2, aralik):
    w.mkdir()
    for ad in ('esp', 'k.elf'):
        (w / ad).symlink_to(ana / ad)
    usb, nvme, sata = duzenle(w, ext2)
    kayit = w / 'ac97.wav'
    ek = ('-nic', 'none', '-audiodev', f'wav,id=ses,path={kayit},out.frequency=48000',
          '-device', 'AC97,audiodev=ses')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ek) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        yol = '/diskler/usb0p2/veri'
        if ext2:
            yol = '/mnt/ses'
            komut(c, 'bagla ext2 nvme0p1 /mnt/ses')
        bas = seri.stat().st_size
        c.input(f'cal {yol}/bozuk.wav')
        cikti = wait_for(p, lambda: (x if (x := seri.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None))
        assert b'HATA WAV PCM bicimi' in cikti, cikti
        cal = ('cal /mnt/ses/iyi.wav 75' if ext2
               else 'cal /diskler/usb0p2/veri/iyi.wav 100')
        assert b'CAL PCM cerceve 12000\n' in komut(c, cal)
        q.call('quit')
        assert p.wait(timeout=8) == 0
    return olc(kayit, 1500, aralik)


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    tam = kos(w, w / 'fat', False, (5700, 6200))
    kisik = kos(w, w / 'ext2', True, (1000, 5650))
    assert kisik < tam, (kisik, tam)
    print(f'FAT32 ve ext2 WAV: spektrum, bozuk biçim ve ses düzeyi {tam} → {kisik} doğrulandı')
