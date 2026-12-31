"""Değişmez ürün grubunu tek anahtarla kilitle ve her okumada doğrula."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path.extend((str(KOK / 'tools/kapi'), str(KOK / 'test')))
from cekirdek_modulleri import modul_ozeti
from kilitli import kilit_al


def ozet(yol):
    h = sha256()
    with Path(yol).open('rb') as f:
        for veri in iter(lambda: f.read(1024 * 1024), b''):
            h.update(veri)
    return h.hexdigest()


def anahtar(tur, araclar, girdiler, bayraklar):
    # Yol yerine sıralı rol ve içerik. Geçici .kem dizini değişse de içe
    # aktarılan modüllerin hangi baytlara çözüldüğü anahtarda kalır.
    kayit = [tur, ozet(__file__), list(bayraklar)]
    for ad in araclar:
        arac = Path(shutil.which(str(ad)) or ad).resolve(strict=True)
        kayit.append((str(arac), ozet(arac)))
    for yol in map(Path, girdiler):
        kayit.append((yol.name, ozet(yol), modul_ozeti(yol) if yol.suffix == '.kem' else ''))
    return sha256(json.dumps(kayit, separators=(',', ':')).encode()).hexdigest()


def damga(dizin, ad, dosyalar):
    return {isim: sha256(bytes.fromhex(ad) + isim.encode() +
                         bytes.fromhex(ozet(dizin / isim))).hexdigest() for isim in dosyalar}


def ortak(kok, ad, dosyalar, uret):
    """Yarım yayın görünmez. Üretim hatası ve yabancı damga sert hatadır."""
    yol = kok / ad
    with kilit_al(kok / (ad[:2] + '.lock')):
        if yol.exists():
            if json.loads((yol/'damga.json').read_bytes()) != damga(yol, ad, dosyalar):
                raise ValueError(f'Bayat veya yanlış anahtarlı ürün {ad}')
            print('ORTAK208 isabet', ad, flush=True)
        else:
            with TemporaryDirectory(dir=kok) as td:
                ara = Path(td) / 'urun'
                ara.mkdir()
                uret(ara)
                (ara/'damga.json').write_text(json.dumps(damga(ara, ad, dosyalar)), encoding='ascii')
                ara.rename(yol)
            print('ORTAK208 derlendi', ad, flush=True)
    return yol


def depo():
    return Path(os.getenv('KEMGU_CEKIRDEK_ONBELLEK_KOK', 'build/cekirdek_onbellek')) / 'ortak208'
