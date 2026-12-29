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
from tempfile import NamedTemporaryFile
from time import monotonic

from dayanim_ag import baglan
from kanit157 import GECTI, KALDI, YOK, IMAJ, KIRA, PXE, SANAL, acilis, ayikla, sonuc, tek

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
                    raise EOFError
                yield satir
                if satir.startswith(b'G157 SONRA '):
                    return
            raise TimeoutError


class Gunluk:
    """Tam satırları hemen kaydet. Süre ve tarih yeniden oynatmada değişmez."""

    def __init__(self, yol, ayar=None, *, surdur=False):
        self.yol = yol
        self.v = []
        self.olay = {}
        if ayar:
            self.ayar = ayar
            with yol.open('x', encoding='utf-8', newline='') as f:
                f.write(json.dumps(ayar)+'\n')
        else:
            # Yalnız devam kipinde son kesik eklemeyi at. Kaynaktan yeniden okunacak.
            with yol.open('r+b' if surdur else 'rb') as f:
                self.ayar = json.loads(f.readline())
                a = self.ayar
                if (not isinstance(a, dict) or type(a['fiziksel']) is not bool
                        or a['dakika'] not in (5, 480) or not re.fullmatch('[0-9a-f]{40}', a['beklenen'])
                        or date.fromisoformat(a['tarih']).isoformat() != a['tarih']):
                    raise ValueError('bozuk başlık')
                for satir in f:
                    if not satir.endswith(b'\n'):
                        if surdur:
                            f.truncate(f.tell()-len(satir))
                            break
                        raise ValueError('yarım olay kaydı')
                    ad, veri = json.loads(satir)
                    self.ekle(ad, veri, yaz=False)

    def ekle(self, ad, veri, yaz=True):
        if ad == 'seri':
            if (not yaz and veri not in ('M120 HATA', 'M120 BOZUK', 'BOZUK ISARET', 'ACILIS HATASI')
                    and (not isinstance(veri, str) or ayikla(veri.encode()) != veri)):
                raise ValueError('tanınmayan seri satırı')
            self.v.append(veri)
        elif ad not in ('usb', 'klavye', 'fare', 'tcp') or ad in self.olay or veri not in (YOK, KALDI, GECTI):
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
        if self.ayar['fiziksel']:
            kira = tek(self.v, KIRA)
            if SANAL in self.v or not kira or kira[1] != str(adres):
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
    if SANAL in g.v or not g.ayar['fiziksel'] or acilis(g.v, g.ayar['beklenen'])[0] != GECTI:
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


def atomik(yol, satirlar):
    with NamedTemporaryFile(dir=yol.parent, delete=False) as f:
        ara = Path(f.name)
        f.write(('\n'.join(satirlar)+'\n').encode())
    try:
        ara.replace(yol)
    finally:
        ara.unlink(missing_ok=True)


def rapor(g, *, yazdir=True):
    r = sonuc(g.v, g.ayar, g.olay)
    imaj = tek(g.v, IMAJ)
    commit = imaj[1] if imaj else 'imaj bilinmiyor'
    fiziksel = g.ayar['fiziksel'] and SANAL not in g.v
    ortam = 'Fiziksel gözlem' if fiziksel else 'Prova'
    tarih = g.ayar['tarih']
    ozet = [f'# G6 · {ortam} · {tarih}', '', f'Konuk `{commit}`',
            f" · beklenen `{g.ayar['beklenen']}` · hedef {g.ayar['dakika']} dk", '',
            '| Madde | Sonuç | Ölçüm |', '|---|---|---|']
    tsv = ['id\ttarih\tcommit\tsonuc\tkaynak\tolcum']
    kaynak = f'build/g6_kosu/{commit}/ham.jsonl'
    for ad, (durum, bilgi) in r.items():
        if yazdir:
            print(ad, durum, bilgi)
        ozet.append(f'| {ad} | {durum} | {bilgi} |')
        if fiziksel and commit == g.ayar['beklenen'] and durum != YOK:
            tsv.append('\t'.join((ad, tarih, commit, durum, kaynak, bilgi)))
    ozet.extend(['', '## İnsan gözlemleri', ''])
    for ad in ('usb', 'klavye', 'fare'):
        ozet.append(f'- {ad} · {g.olay.get(ad, YOK)}')
    ozet.extend(['', '[Ham ölçümler](ham.jsonl) · [Kayıt önerisi](kayit_onerisi.tsv)'])
    atomik(g.yol.parent/'ozet.md', ozet)
    atomik(g.yol.parent/'kayit_onerisi.tsv', tsv)
    durumlar = {d for d, _ in r.values()}
    return 1 if KALDI in durumlar else 2 if YOK in durumlar else 0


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
        if not a.yeniden.resolve().is_relative_to(KOK.resolve()) or a.yeniden.name != 'ham.jsonl':
            p.error('yeniden oynatma için build/g6_kosu altındaki ham.jsonl gerekli')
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
    g = Gunluk(dizin/'ham.jsonl', None if a.surdur else dict(ayar, tarih=date.today().isoformat()),
               surdur=a.surdur)
    if any(g.ayar[k] != v for k, v in ayar.items()):
        p.error('önceki koşumun parametreleri farklı')
    try:
        if not (a.surdur and a.seri.startswith('unix:') and any(s.startswith('G157 SONRA ') for s in g.v)):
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
