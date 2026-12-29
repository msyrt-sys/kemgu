"""Konuk saatini, sıralı UART kayıtlarını ve uzun oturumun bütçesini doğrula."""
from pathlib import Path
import re
from statistics import median


def isler(metin=None):
    if metin is None:
        metin = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md').read_text(encoding='utf-8')
    satirlar = re.findall(r'^(\d\d)\. (Hata · )?`([^`\n]+)` (.+)$', metin, re.M)
    if [int(n) for n, *_ in satirlar] != list(range(1, 31)):
        raise ValueError('Otuz iş bekleniyor')
    if sum(bool(h) for _, h, *_ in satirlar) < 8:
        raise ValueError('Hata yolları eksik')
    return {int(n): g.split(' → ') for n, _, g, _ in satirlar}


def isaretler(veri, sira, tik):
    satirlar = re.findall(rb'M127 (\d+) (\d+) (\d+)\r?\n', veri)
    if not satirlar or len(satirlar) != veri.count(b'M127 '):
        raise ValueError('Seri kayıt eksik')
    cizimler = []
    for olay, an, sure in satirlar:
        sira += 1
        if int(olay) != sira or int(an) < tik:
            raise ValueError('Sıra veya saat geriledi')
        tik = int(an)
        if int(sure):
            cizimler.append(int(sure))
    return sira, tik, cizimler


def butce(satirlar, tik):
    # 10 ms/tık. İlk çeyrek ısınma referansı, son çeyrek karşılaştırmadır.
    if len(satirlar) < 4 or tik < 360000:
        raise ValueError('Eksik oturum')
    if min(s[0] for s in satirlar) < satirlar[0][0]-64:
        raise ValueError('64 sayfadan çok büyüme')
    n = len(satirlar)//4
    a = median(v for _, v in satirlar[:n])
    b = median(v for _, v in satirlar[-n:])
    if a <= 0 or b <= 0 or b > a*1.25:
        raise ValueError('Çizim süresi geriledi')
    return a, b


def sinama():
    metin = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md').read_text(encoding='utf-8')
    assert len(isler(metin)) == 30
    assert isaretler(b'M127 1 33 0\nM127 2 35 17\n', 0, 0) == (2, 35, [17])
    taban = [(2048, 100)]*8
    assert butce(taban, 360000) == (100, 100)
    for fn, args, hata in [
            (isler, [metin.replace('01. `Düzenle', '02. `Düzenle')], 'Otuz'),
            (isler, [metin.replace('Hata · ', '')], 'Hata'),
            (isaretler, [b'M127 2 35 17\n', 0, 0], 'Sıra'),
            (isaretler, [b'M127 1 35', 0, 0], 'Seri'),
            (isaretler, [b'M127 1 35 17\n', 0, 40], 'Sıra'),
            (butce, [taban, 359999], 'Eksik'),
            (butce, [taban+[(1983, 100)], 360000], '64'),
            (butce, [taban+[(2048, 126)]*2, 360000], 'Çizim')]:
        try:
            fn(*args)
        except ValueError as e:
            assert str(e).startswith(hata), e
        else:
            raise AssertionError(hata)
    print('Kılavuz, seri ve oturum ölçümleri OK, 8 bozma reddedildi')
