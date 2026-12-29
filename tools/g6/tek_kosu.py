#!/usr/bin/env python3
"""G6 kabul kaydını topla, kesilirse aynı açılışın ölçümlerinden sürdür."""
import argparse
from datetime import date
from ipaddress import IPv4Address
import json
from pathlib import Path
import re
import select
import socket
import sys
from time import monotonic

from dayanim_ag import baglan
from kanit157 import GECTI, KALDI, YOK, acilis, ayikla, sonuc

KOK = Path('build/g6_kosu')


def seri(kaynak, dakika):
    if not kaynak.startswith('unix:'):
        from seri_satir import satirlar
        yield from satirlar(Path(kaynak))
        return
    son = monotonic()+300+90*dakika
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(10)
        s.connect(kaynak[5:])
        with s.makefile('rb') as f:
            while monotonic() < son:
                s.settimeout(min(180, max(.01, son-monotonic())))
                satir = f.readline(1 << 20)
                if not satir:
                    return
                yield satir
                if satir.startswith(b'G157 SONRA '):
                    return
            raise TimeoutError


class Gunluk:
    """Tam satırları hemen kaydet. Süre ve tarih yeniden oynatmada değişmez."""

    def __init__(self, yol, ayar=None):
        self.yol = yol
        self.v = []
        self.olay = {}
        if ayar:
            self.ayar = ayar
            with yol.open('x', encoding='utf-8', newline='') as f:
                f.write(json.dumps(ayar)+'\n')
        else:
            with yol.open(encoding='utf-8', newline='') as f:
                self.ayar = json.loads(next(f, ''))
                for satir in f:
                    if not satir.endswith('\n'):
                        raise ValueError('yarım olay kaydı')
                    ad, veri = json.loads(satir)
                    self.ekle(ad, veri, yaz=False)

    def ekle(self, ad, veri, yaz=True):
        if ad == 'seri':
            self.v.append(veri)
        elif ad in self.olay or veri not in (YOK, KALDI, GECTI):
            raise ValueError('çift veya bozuk olay')
        else:
            self.olay[ad] = veri
        if yaz:
            with self.yol.open('a', encoding='utf-8', newline='') as f:
                f.write(json.dumps([ad, veri], ensure_ascii=False)+'\n')

    def topla(self, kaynak):
        # Dosya açılıştan başlar. Canlı soket kesilme noktasından devam eder.
        eski = [] if kaynak.startswith('unix:') else self.v.copy()
        i = 0
        for ham in seri(kaynak, self.ayar['dakika']):
            if not ham.endswith(b'\n'):
                raise EOFError
            s = ayikla(ham)
            if s is None:
                continue
            if i < len(eski):
                if eski[i] != s:
                    raise ValueError('dosya başka bir açılışa ait')
            else:
                self.ekle('seri', s)
            i += 1
        if i < len(eski):
            raise ValueError('seri dosyası kısaldı')

    def ag(self, adres, port):
        if adres is None or 'tcp' in self.olay or 'TCP dinle 9001' not in self.v:
            return
        if acilis(self.v, self.ayar['beklenen'])[0] != GECTI:
            return
        try:
            baglan(str(adres), port, 157)
        except (ValueError, OSError):
            self.ekle('tcp', KALDI)
        else:
            self.ekle('tcp', GECTI)


def gozlem(metin, sure):
    print(metin, f'[e/h, {sure} sn]', flush=True)
    if not select.select([sys.stdin], [], [], sure)[0]:
        return YOK
    return {'e': GECTI, 'h': KALDI}.get(sys.stdin.readline().strip().lower(), YOK)


def insan(g, sure, sor=gozlem):
    from kanit157 import PXE
    if not g.ayar['fiziksel'] or acilis(g.v, g.ayar['beklenen'])[0] != GECTI:
        return
    isler = {}
    if PXE not in g.v:
        isler['usb'] = 'USB takılıyken bu açılışta UEFI menüsünden USB seçtiğinizi doğrulayın.'
    if any(s.startswith('G157 SONRA ') for s in g.v):
        isler['klavye'] = 'USB klavyeyi takıp terminale ığüşöç yazın, ekrandaki sırayı doğrulayın.'
        isler['fare'] = 'USB fareyi oynatıp imlecin izlediğini ve tıklamayla odak değiştiğini doğrulayın.'
    for ad, metin in isler.items():
        if ad not in g.olay:
            g.ekle(ad, sor(metin, sure))
        print(ad, g.olay[ad])


def rapor(g):
    r = sonuc(g.v, g.ayar, g.olay)
    for ad, (durum, bilgi) in r.items():
        print(ad, durum, bilgi)
    return 1 if any(d == KALDI for d, _ in r.values()) else 2 if any(d == YOK for d, _ in r.values()) else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    grup = p.add_mutually_exclusive_group(required=True)
    grup.add_argument('--seri', help='ham dosya, SOL JSONL veya unix:/soket')
    grup.add_argument('--yeniden', type=Path, help='ham.jsonl ile çevrimdışı tekrar')
    p.add_argument('--beklenen', help='imaj için beklenen tam git commit değeri')
    p.add_argument('--adres', type=IPv4Address)
    p.add_argument('--port', type=int, default=9001)
    p.add_argument('--dakika', type=int, choices=(5, 480), default=5)
    p.add_argument('--fiziksel', action='store_true')
    p.add_argument('--insan', type=int, metavar='SANIYE', help='her gözlem için bekleme')
    p.add_argument('--surdur', action='store_true')
    a = p.parse_args(argv)
    if a.yeniden:
        return rapor(Gunluk(a.yeniden))
    if not re.fullmatch('[0-9a-f]{40}', a.beklenen or '') or not 1 <= a.port <= 65535:
        p.error('tam --beklenen commit ve geçerli port gerekli')
    if a.insan is not None and (not a.fiziksel or not 1 <= a.insan <= 600):
        p.error('--insan fiziksel koşuda 1..600 saniye alır')
    if a.adres and not a.fiziksel and str(a.adres) != '127.0.0.1':
        p.error('prova yalnız 127.0.0.1 kullanır')
    dizin = KOK/a.beklenen
    dizin.mkdir(parents=True, exist_ok=True)
    ayar = dict(beklenen=a.beklenen, dakika=a.dakika, fiziksel=a.fiziksel)
    g = Gunluk(dizin/'ham.jsonl', None if a.surdur else dict(ayar, tarih=date.today().isoformat()))
    if any(g.ayar[k] != v for k, v in ayar.items()):
        p.error('önceki koşumun parametreleri farklı')
    try:
        if not (a.surdur and any(s.startswith('G157 SONRA ') for s in g.v)):
            g.topla(a.seri)
        g.ag(a.adres, a.port)
        if a.insan:
            insan(g, a.insan)
    except (EOFError, OSError, KeyboardInterrupt):
        print('Bağlantı kesildi, --surdur ile devam edilebilir.', file=sys.stderr)
        rapor(g)
        return 3
    return rapor(g)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError) as hata:
        sys.exit(f'Koşum açılamadı ({type(hata).__name__}). Dosyayı ve --surdur seçimini denetleyin.')
