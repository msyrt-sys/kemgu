#!/usr/bin/env python3
"""[D-892] G34: sabitlenmiş CPU çekişme ölçüsü ve canlılık kararı — QEMU'suz, sahte ölçümlerle."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tests' / 'qemu'))
from cpu_cekisme import OlcumDisi, canlilik_karar, cpu_mesgul, olcum_disi_mi, sessizi_bekle, zaman_asimi_mi  # noqa: E402

ZA = AssertionError('ARM bilet kilidinin son sayacı: 20 sn sınırı, süreç rc=None, son durum=b""')


def sessiz(*_a, **_k):
    pass


class Dene:
    def __init__(self, *sonuclar):
        self.sonuclar = list(sonuclar); self.sayi = 0

    def __call__(self):
        self.sayi += 1
        s = self.sonuclar.pop(0)
        if s is not None:
            raise s


def karar(dene, mesgul_degeri, bekle_sonuc=True, yeniden_mi=zaman_asimi_mi):
    cagri = {'mesgul': 0, 'bekle': 0}
    def mesgul():
        cagri['mesgul'] += 1; return mesgul_degeri
    def bekle():
        cagri['bekle'] += 1; return bekle_sonuc
    try:
        canlilik_karar(dene, mesgul, bekle, yaz=sessiz, yeniden_mi=yeniden_mi)
        return 'gecti', cagri
    except AssertionError as h:
        return ('zaman' if zaman_asimi_mi(h) else 'olcum' if olcum_disi_mi(h) else 'dogruluk'), cagri


def main():
    d = Dene(None); r, c = karar(d, 0.9)
    assert r == 'gecti' and d.sayi == 1 and c == {'mesgul': 0, 'bekle': 0}, 'zaman aşımsız tur tek koşu'
    d = Dene(ZA); r, c = karar(d, 0.05)
    assert r == 'zaman' and d.sayi == 1 and c['bekle'] == 0, 'çekişmesiz zaman aşımı HEMEN kırmızı'
    d = Dene(ZA, None); r, c = karar(d, 0.9)
    assert r == 'gecti' and d.sayi == 2 and c['bekle'] == 1, 'çekişmeli zaman aşımı sessiz koşuyla karar'
    d = Dene(ZA, ZA); r, c = karar(d, 0.9)
    assert r == 'zaman' and d.sayi == 2, 'sessiz koşuda da zaman aşımı kırmızı'
    d = Dene(AssertionError('Bilet sırası bozuldu')); r, c = karar(d, 0.9)
    assert r == 'dogruluk' and d.sayi == 1 and c['mesgul'] == 0, 'doğruluk hatası ASLA tekrarlanmaz'
    # [D-895] ölçüm kipi: bant ihlali çekişmede yeniden ölçülür; çekişmesizde ve ikinci kez kırmızı
    O = OlcumDisi(0.94)
    d = Dene(O, None); r, c = karar(d, 0.9, yeniden_mi=olcum_disi_mi)
    assert r == 'gecti' and d.sayi == 2, 'çekişmeli ölçüm sessizlikte yeniden'
    d = Dene(O); r, c = karar(d, 0.05, yeniden_mi=olcum_disi_mi)
    assert r == 'olcum' and d.sayi == 1, 'çekişmesiz ölçüm ihlali hemen kırmızı'
    d = Dene(ZA); r, c = karar(d, 0.9, yeniden_mi=olcum_disi_mi)
    assert r == 'zaman' and d.sayi == 1, 'ölçüm kipinde ZAMAN AŞIMI tekrarlanmaz (G37b: gizlenmez)'
    d = Dene(AssertionError('KMMU_L2 global')); r, c = karar(d, 0.9, yeniden_mi=olcum_disi_mi)
    assert r == 'dogruluk' and d.sayi == 1, 'ölçüm kipinde doğruluk hatası tekrarlanmaz'
    # /proc/stat ölçüsü: cpu8 %50, cpu9 %0 meşgul → 0.25
    durum = iter([{8: (100, 50), 9: (100, 100)}, {8: (200, 100), 9: (200, 200)}])
    m = cpu_mesgul([8, 9], stat=lambda: next(durum), uyku=sessiz)
    assert abs(m - 0.25) < 1e-9, m
    assert cpu_mesgul([8], stat=lambda: {}, uyku=sessiz) == 0.0, '/proc yoksa çekişme bilinemez → 0'
    seri = iter([0.9, 0.1, 0.9, 0.1, 0.1, 0.1])
    assert sessizi_bekle(lambda: next(seri), sure=1e9) is True, 'art arda 3 sessiz ölçüm'
    saat = iter(range(100))
    assert sessizi_bekle(lambda: 0.9, sure=5, saat=lambda: next(saat)) is False, 'süre dolunca False'
    print('✓ cpu_cekisme: zaman aşımsız · çekişmesiz kırmızı · çekişmeli sessiz karar · iki zaman aşımı kırmızı · '
          'doğruluk tekrarlanmaz · ölçüm kipi (4 şekil) · /proc ölçüsü · sessizlik bekleme')


if __name__ == '__main__':
    main()
