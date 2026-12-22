"""Kayıtlı G6 veya QEMU PXE açılışını ortak tabloya göre denetle."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re

from seri_satir import satirlar

TABLO = Path(__file__).with_name('kapi_beklenen.tsv')


@dataclass
class Rapor:
    eksik: list
    yasak: list
    atlanan: int

    def ozet(self):
        return (f'atlanan={self.atlanan} eksik={len(self.eksik)} [{", ".join(self.eksik)}] '
                f'yasak={len(self.yasak)} [{", ".join(self.yasak)}]')


def aciklamali_kurallar(yol=TABLO):
    satir = yol.read_text(encoding='utf-8').splitlines()
    if not satir or satir[0].split('\t') != ['desen', 'tür', 'kapsam', 'açıklama']:
        raise ValueError('kural başlığı geçersiz')
    sonuc = {}
    for no, s in enumerate(satir[1:], 2):
        desen, tur, kapsam, aciklama = s.split('\t')
        if (not desen or desen in sonuc or not aciklama or tur not in ('beklenen', 'yasak')
                or kapsam not in ('her_yer', 'yalniz_g6')):
            raise ValueError(f'geçersiz kural {no}')
        sonuc[desen] = (re.compile(desen), tur, kapsam, aciklama)
    if {t for _, t, k, _ in sonuc.values() if k == 'her_yer'} != {'beklenen', 'yasak'}:
        raise ValueError('ortak beklenen veya yasak kural yok')
    return list(sonuc.values())


def kurallar(yol=TABLO):
    return [(d, t, k) for d, t, k, _ in aciklamali_kurallar(yol)]


def denetle(veri, qemu=False):
    tumu = kurallar()
    etkin = [(d, t) for d, t, k in tumu if not qemu or k == 'her_yer']
    eksik = dict.fromkeys(d.pattern for d, t in etkin if t == 'beklenen')
    yasak = []
    for no, ham in enumerate(veri, 1):
        s = ham.rstrip(b'\r\n').decode('utf-8', errors='replace')
        for d, tur in etkin:
            if d.search(s):
                if tur == 'yasak':
                    yasak.append(f'{no}: {s}')
                elif ham.endswith(b'\n'):
                    eksik.pop(d.pattern, None)
    return Rapor(list(eksik), yasak, len(tumu)-len(etkin))


def fark_yaz(onceki, guncel):
    # Zaman damgaları ve gönderilen komutlar SOL taşıyıcısına aittir.
    # Satır sırasının değişmesi ya da aynı satırın tekrarı fark sayılmaz.
    def satir_kumesi(yol):
        return {s.rstrip(b'\r\n') for s in satirlar(yol) if s.strip()}

    eski, yeni = satir_kumesi(onceki), satir_kumesi(guncel)
    for ad, fark in (('yeni', yeni-eski), ('kaybolan', eski-yeni)):
        print(f'{ad}={len(fark)}')
        for satir in sorted(fark):
            print(ad, repr(satir.decode('utf-8', errors='backslashreplace')))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('gunluk', type=Path)
    p.add_argument('--onceki', type=Path, help='önceki kayda göre yeni ve kaybolan satırları yaz')
    p.add_argument('--qemu', action='store_true', help='yalnız ortak kuralları uygula')
    a = p.parse_args()
    try:
        rapor = denetle(satirlar(a.gunluk), a.qemu)
        if a.onceki:
            fark_yaz(a.onceki, a.gunluk)
    except (OSError, ValueError, re.error) as hata:
        p.exit(2, f'Günlük veya kural okunamadı: {hata}\n')
    print(rapor.ozet())
    return int(bool(rapor.eksik or rapor.yasak))


if __name__ == '__main__':
    raise SystemExit(main())
