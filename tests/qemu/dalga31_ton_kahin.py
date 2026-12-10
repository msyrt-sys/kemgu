"""Gerçek AC97 ses çıkışında WAV spektrumu ve etkin PCM süresi."""
from pathlib import Path
import struct
import sys
import wave

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from dalga29_ses_kahin import olc
from surec_imaj import imajlar


def etkin_sure(kayit):
    with wave.open(str(kayit), 'rb') as wav:
        hiz = wav.getframerate()
        cerceveler = wav.readframes(wav.getnframes())
    etkin = [i for i, (sol, sag) in enumerate(struct.iter_unpack('<hh', cerceveler))
             if max(abs(sol), abs(sag)) >= 32]
    assert etkin, "WAV içinde etkin PCM yok"
    return (etkin[-1] - etkin[0] + 1) * 1000 / hiz


def kos(ana, komut, hz, ms):
    w = ana / f'ton-{hz}'
    w.mkdir()
    for ad in ('esp', 'k.elf'):
        (w / ad).symlink_to(ana / ad)
    u, n, s = imajlar(w, {})
    kayit = w / 'ton.wav'
    aygitlar = ('-nic', 'none', '-audiodev',
                f'wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16',
                '-device', 'AC97,audiodev=ses')
    with boot(w, u[0], n, s, ag_aygitlari=aygitlar) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        hata = b'HATA ton 20..10000 Hz 10..5000 ms\n'
        c.run('ton 0 250', hata)
        c.run('ton 750 5001', hata)
        c.run(komut, f'TON {hz} Hz {ms} ms\n'.encode())
        q.call('quit')
        assert p.wait(timeout=8) == 0
    olc(kayit, hz, (6500, 7500))
    olculen = etkin_sure(kayit)
    assert abs(olculen - ms) < 15, (olculen, ms)
    print(f'AC97 etkin PCM süresi {olculen:.2f} ms, beklenen {ms} ms', flush=True)


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    kos(w, 'ton 750 250', 750, 250)
    kos(w, 'ton 1600 375', 1600, 375)
