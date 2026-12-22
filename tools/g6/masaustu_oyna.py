"""Açık masaüstünde bir H6 turu oynat. Seri yol ya da unix:/... gereklidir."""
from contextlib import contextmanager
from pathlib import Path
import argparse
import os
import re
import socket
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'donanim'))
from seri_kosucu import SeriKosucu

TABLO = Path(__file__).with_name('masaustu_tur.tsv')


class Soket(SeriKosucu):
    # Aynı süre, parçalı okuma ve günlük biçimini seri bağlantıda da kullan.
    def __init__(self, bag, gunluk):
        bag.setblocking(False)
        self.fd = bag.fileno()
        self.gunluk = gunluk
        self.bekleyen = bytearray()


@contextmanager
def baglan(yol, gunluk):
    if yol.startswith('unix:'):
        with socket.socket(socket.AF_UNIX) as bag:
            bag.settimeout(10)
            bag.connect(yol[5:])
            yield Soket(bag, gunluk)
    else:
        with SeriKosucu(yol, gunluk) as s:
            yield s


def adimlar():
    adim = []
    for satir in TABLO.read_text(encoding='utf-8').splitlines():
        ad, komutlar, *alanlar = satir.split('\t')
        olaylar = komutlar.split(',') if komutlar else []
        if any(not re.fullmatch(r'(?:tus [0-9]+|fare)(?: [0-9]+){3}', k) for k in olaylar):
            raise ValueError('bozuk olay')
        if len(alanlar) != 4 or not all(re.fullmatch(r'EKRAN OZET [a-z]+(?: [0-9]+){4} [0-9a-f]{64}', a)
                                       for a in alanlar):
            raise ValueError('eksik veya bozuk bölge')
        adim.append((ad, olaylar, [a.encode() for a in alanlar]))
    if len(adim) != 10 or adim[0][1] or adim[0][2] != adim[-1][2]:
        raise ValueError('eksik tur')
    return adim


def oyna(s, gozle=None):
    def emir(k, onay):
        v = s.komut(k, sure=30)
        if b'\nHATA ' in v or v.splitlines().count(onay) != 1:
            raise ValueError(f'{k} yanıtı geçersiz {v[-200:]!r}')

    tablo = adimlar()
    # Açılışın hazır satırı ve ilk özetleri bağlantıdan önce gelmiş olabilir.
    emir('echo H6', b'H6')
    try:
        emir('masa kayit ac', b'MASA KAYIT ACIK')
        for ad, olaylar, alanlar in tablo:
            for k in olaylar:
                emir('masa '+k, b'MASA KUYRUK')
                v = s.bekle(b'MASA ISLENDI\n', sure=30)
                if b'HATA ' in v or v.splitlines()[-1] != b'MASA ISLENDI':
                    raise ValueError(f'{ad} olay işlenmedi')
            v = s.komut('ekran ozet', sure=30)
            gelen = [a for a in v.splitlines() if a.startswith(b'EKRAN OZET')]
            if b'\nHATA ' in v or gelen != alanlar:
                raise ValueError(f'{ad} ekran özeti uyuşmuyor, gelen {gelen!r}, beklenen {alanlar!r}')
            if gozle:
                gozle(ad, v)
            print(ad, 'OK', flush=True)
    finally:
        emir('masa kayit kapat', b'MASA KAYIT KAPALI')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baglanti', required=True, help='seri yol veya unix:/soket/yolu')
    p.add_argument('--gunluk', type=Path)
    a = p.parse_args()
    try:
        with (a.gunluk or Path(os.devnull)).open('a', encoding='utf-8') as log, baglan(a.baglanti, log) as s:
            oyna(s)
    except (ValueError, EOFError, OSError) as hata:
        p.exit(2, f'{hata}\n')


if __name__ == '__main__':
    main()
