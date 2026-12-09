"""AC'97 PCM çıkışını QEMU WAV dosyasından ölçer."""
from cmath import exp, pi
from math import sin
from pathlib import Path
import struct
import sys
import wave

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def fft(xs):
    n = len(xs)
    a = [complex(x) for x in xs]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    boy = 2
    while boy <= n:
        w0 = exp(-2j * pi / boy)
        yari = boy // 2
        for i in range(0, n, boy):
            w = 1
            for k in range(i, i + yari):
                s = a[k + yari] * w
                a[k], a[k + yari] = a[k] + s, a[k] - s
                w *= w0
        boy *= 2
    return a


def olc(dosya, frekans, duzey_siniri):
    with wave.open(str(dosya), 'rb') as w:
        hiz = w.getframerate()
        assert (w.getnchannels(), w.getsampwidth(), hiz) == (2, 2, 48000)
        ornekler = list(struct.iter_unpack('<hh', w.readframes(w.getnframes())))
    ilk = next((i for i, (sol, _) in enumerate(ornekler) if abs(sol) > 16), None)
    assert ilk is not None and len(ornekler) - ilk >= 8192, 'PCM çıkışı yok veya kısa'
    kutu = ornekler[ilk + 32:ilk + 32 + 8192]
    assert len(kutu) == 8192 and all(abs(sol - sag) <= 1 for sol, sag in kutu), 'stereo PCM eşit değil'
    xs = [sol for sol, _ in kutu]
    spektrum = fft(xs)
    tepe = max(range(1, 4096), key=lambda i: abs(spektrum[i]))
    hz = tepe * hiz / 8192
    assert abs(hz - frekans) < 8, (hz, frekans)
    genlik = max(map(abs, xs))
    assert duzey_siniri[0] <= genlik <= duzey_siniri[1], genlik
    # İlk birkaç tam periyodu, bağımsız saf sinüs örneklerine faz kaydırarak kıyasla.
    periyot = round(hiz / frekans)
    beklenen = [round(genlik * sin(2 * pi * i / periyot)) for i in range(periyot)]
    fark = min(sum((xs[i] - beklenen[(i + kiz) % periyot]) ** 2 for i in range(periyot * 4))
               for kiz in range(periyot)) / (periyot * 4)
    assert fark ** 0.5 < max(8, genlik * .07), fark
    print(f'WAV {hz:.2f} Hz, genlik {genlik}, örnek kare hata ortalaması {fark:.2f}', flush=True)
    return genlik


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    kayit = w / 'ac97.wav'
    aygitlar = ('-nic', 'none',
                '-audiodev', f'wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16',
                '-device', 'AC97,audiodev=ses')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=aygitlar) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        cikti = komut(c, 'ses dene')
        assert b'AC97 PCM OK\n' in cikti, cikti
        q.call('quit')
        assert p.wait(timeout=8) == 0
    olc(kayit, 1000, (6000, 8000))


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
