"""Doğrudan çağrı için python3 -B tools/hiz/kapi.py --help."""
import argparse
import json
import math
import platform
import tempfile
import time
from pathlib import Path

from olc import (CC, IS, KIP, KOK, RT, derle, dogrula, hazirla, isler, komut, olc, oranlar,
                 satir_yaz, sure, tablo)


def tavan_metni(olcumler):
    satirlar = ['iş\tçıktı\tK/C\tK/G']
    for s in olcumler:
        a, b = oranlar(s)
        satirlar.append(f"{s['iş']}\t{s['çıktı']}\t{1.15*a:.6f}\t{1.15*b:.6f}")
    return '\n'.join(satirlar) + '\n'


def tavan_yolu(makine=None):
    # K/C oranı makineye bağlıdır (NEON ile SSE2 aynı döngüyü farklı oranda hızlandırır): Spark'ın tavanı x86'yı ölçmez.
    return IS / ('tavan_x86_64.tsv' if (makine or platform.machine()) in ('x86_64', 'AMD64') else 'tavan.tsv')


def tavanlar(yol=None):
    satirlar = tablo(yol or tavan_yolu())
    d = {r['iş']: (int(r['çıktı']), float(r['K/C']), float(r['K/G'])) for r in satirlar}
    if len(d) != len(satirlar) or d.keys() != isler().keys():
        raise ValueError('Tavan ve iş listesi uyuşmuyor')
    if not all(math.isfinite(x) and x > 0 for r in d.values() for x in r[1:]):
        raise ValueError('Geçersiz tavan')
    return d


def denetle(s, tavan):
    beklenen, *sinir = tavan
    if s['çıktı'] != beklenen:
        raise ValueError(f"{s['iş']} yanlış çıktı: {s['çıktı']} != {beklenen}")
    return any(x > y for x, y in zip(oranlar(s), sinir))


def uzunluk(s):
    if min(sure(s, k) for k in s['örnekler']) <= 50000:
        raise ValueError(f"{s['iş']} ölçümü kısa, iş boyunu yeniden ayarla")


def ornek_al(w, ad, n, tekrar, kipler):
    # Çok hızlı konakta 50 ms veri kalitesi eşiğidir. Aynı sayıda
    # bağımsız çağrıyı her kipte topla, iş miktarını eşit tut.
    s = olc(w, ad, n, tekrar, kipler)
    for adet in range(1, 17):
        if min(sure(s, k) for k in kipler) > 50000:
            s['paket'] = adet
            return s
        if adet == 16:
            break
        ek = olc(w, ad, n, tekrar, kipler)
        if ek['çıktı'] != s['çıktı']:
            raise ValueError(f'{ad} paketler arasında değişti')
        for k in kipler:
            for a, b in zip(s['örnekler'][k], ek['örnekler'][k], strict=True):
                a[0] += b[0]
                a[1] += b[1]
                a[2] = max(a[2], b[2])
    raise ValueError(f'{ad} yeterli süre üretmedi')


def sinama(w, ad, n, tavan, kipler=KIP):
    # İlk aşımda bağımsız doğrulama. Gürültüyü ve kalıcı aşımı ayrı kaydet.
    kanit = []
    for tekrar in (2, 3, 5):
        s = ornek_al(w, ad, n, tekrar, kipler)
        kanit.append(s)
        satir_yaz(s)
        uzunluk(s)
        if not denetle(s, tavan):
            if all(x < y / 1.15 * .90 for x, y in zip(oranlar(s), tavan[1:])):
                print(f'{ad} iyileşti, tavanı düşürmeyi değerlendir')
            return False, kanit
        print(ad, 'tavan aşımı', tavan[1:], flush=True)
    return True, kanit


def baska_yerlesim(w, ad, n, tavan, dene=sinama):
    """Aşım bütün yerleşimlerde sürüyor mu? Aynı IR, kodu 64 baytın katı kadar kayınca dal öngörücüsü yüzünden 1,7 kat
    oynayabiliyor (`arama`, D-1702): çalışma zamanının boyu değişince kapı kod bozulmadan kızarıyordu. Üretilen kod
    gerçekten yavaşladıysa üç kaymada da yavaştır."""
    kanit = []
    for kat in (1, 3, 7):
        dolgu = w / f'dolgu{kat}.c'
        dolgu.write_text(f'__asm__(".text\\n.skip {64*kat}\\n");\n', encoding='utf-8')
        komut(*CC, dolgu, '-x', 'ir', w / (ad + '.ll'), '-x', 'none', RT, '-lm', '-pthread', '-o', w / (ad + '-k'))
        print(ad, f'{64*kat} bayt kaydırıldı', flush=True)
        asti, k = dene(w, ad, n, tavan)
        kanit += k
        if not asti:
            return False, kanit
    return True, kanit


def calistir(w, tur, kalibre):
    hazirla(w)
    liste = isler()
    for ad, (_, kucuk) in liste.items():
        derle(w, ad)
        dogrula(w, ad, kucuk)
    print(f'{len(liste)} iş × 3 ikili, iki tohum ve geçersiz boyut geçti')
    if kalibre:
        sonuclar = []
        for ad, (n, _) in liste.items():
            s = olc(w, ad, n)
            uzunluk(s)
            satir_yaz(s)
            sonuclar.append(s)
        (w / 'olcum.json').write_text(json.dumps(sonuclar, ensure_ascii=False), encoding='utf-8')
        (w / 'tavan.tsv').write_text(tavan_metni(sonuclar), encoding='utf-8', newline='')
        return 0
    tavan = tavanlar()
    hata = 0
    with (w / 'turlar.jsonl').open('w', encoding='utf-8') as f:
        for i in range(tur):
            bas = time.monotonic()
            kirmizi = []
            for ad, (n, _) in liste.items():
                asti, kayit = sinama(w, ad, n, tavan[ad])
                if asti:
                    asti, ek = baska_yerlesim(w, ad, n, tavan[ad])
                    kayit += ek
                if asti:
                    kirmizi.append(ad)
                print(json.dumps([i+1, ad, asti, kayit], ensure_ascii=False), file=f, flush=True)
            hata += bool(kirmizi)
            print(f'Tur {i+1}/{tur} {time.monotonic()-bas:.2f} sn, kırmızı {kirmizi}', flush=True)
    print(f'HIZ172 {len(liste)} iş, {hata}/{tur} kırmızı')
    return int(hata != 0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument('--kalibre', action='store_true', help='Ölçüm ve tavan önerisini build altında bırak')
    g.add_argument('--tur', type=int, default=1, help='Aynı ikililerle kapıyı yinele')
    a = p.parse_args()
    if a.tur < 1:
        p.error('En az bir tur gerekli')
    if a.kalibre or a.tur > 1:
        w = Path(tempfile.mkdtemp(prefix='hiz172-', dir=KOK/'build'))
        print(w, flush=True)
        return calistir(w, a.tur, a.kalibre)
    with tempfile.TemporaryDirectory(prefix='hiz172-', dir=KOK/'build') as d:
        return calistir(Path(d), 1, False)


if __name__ == '__main__':
    raise SystemExit(main())
