"""İş sayısı, doğrudan sapma ve bayt/iş üst sınırları."""
from statistics import linear_regression

ALAN = ('elf', 'cerceve', 'cekirdek', 'genel', 'etkin', 'tepe')


def ozet(ad, kip, veriler, adet, adim):
    assert veriler and all(len(v) == len(ALAN)+3 for v in veriler), 'eksik örnek'
    x, *sutun = zip(*veriler)
    assert list(x) == list(range(0, adet+1, adim)), ('iş sayacı', ad, x)
    for sayac in sutun[-2:]:
        assert sorted(sayac) == list(sayac), ('gerileyen tahliye sayacı', ad)
    sonuc = {}
    for k, y in zip(ALAN, sutun):
        egim, b = linear_regression(x, y)
        sapma = max(abs(v-b-egim*n) for v, n in zip(y, x))
        sonuc[k] = (round(egim, 4), round(sapma, 2), y[-1]-y[0])
    print('SONUC140', ad, kip, sonuc, 'devir', sutun[-2][-1]-sutun[-2][0],
          'en_uzun_us', sutun[-1][-1], flush=True)
    return sonuc


def sinirla(ad, kip, seri, dizin=False, *, arm=False):
    sonuc = ozet(ad, kip, seri, 6000 if dizin else 1000, 300 if dizin else 100)
    # Eğim (bayt/iş), en büyük sapma ve net artış (bayt).
    # Üretim Dosyalar ve sunucu için tüm sütunlar ısınma sonunda sabitlenir.
    blok = 65584
    butce = {}
    if ad == 'sunucu' or (kip == 'tahliye' and ad in ('dosyalar', 'ssh-L')):
        if kip != 'tahliye' or seri[-1][-2]-seri[0][-2] < 2 or seri[-1][-1] <= 0:
            raise ValueError(ad+' tahliye devri ölçülemedi')
    if ad in ('dosyalar', 'sunucu') and kip == 'tahliye':
        for alan, deger in sonuc.items():
            if deger != (0, 0, 0):
                raise ValueError(f'{ad} {alan} sabit kalmadı {deger}')
        return
    if ad == 'dosyalar':
        # İsteğe bağlı tahliyesiz karşılaştırma. Üretim bu kola girmez.
        for alan in ('elf', 'tepe', 'cerceve'):
            butce[alan] = (264, blok, 1600000) if dizin else (260, blok, 300000)
        butce['genel'] = (225, 16, 1350000 if dizin else 225000)
    elif ad == 'ssh' and kip == 'tahliye':
        for alan in ('elf', 'tepe', 'cerceve', 'etkin'):
            butce[alan] = (100, blok, 100000)
    elif ad == 'ssh-L' and kip == 'tahliye':
        for alan in ('elf', 'etkin'):
            butce[alan] = (200, 5*blok, 4*blok)
    if arm and ad == 'ssh-L':
        # ARM ağ pompasında bir bölge başlığı ve bir geçici blok görülebilir.
        # İkinci blok ya da iş sayısıyla artan kalıcı fark kabul edilmez.
        gecici = blok+48
        canli = [v[3] for v in seri]
        if len(set(canli)) > 2 or max(canli)-min(canli) not in (0, gecici):
            raise ValueError('SSH çekirdek aralığı bir geçici bölgeyi geçti')
        butce['cekirdek'] = (96, gecici, gecici)
    elif arm and ad not in ('nc', 'sunucu'):
        # ARM'de tuş beklerken de dosya sistemi geçici blokları görülebilir.
        butce['cekirdek'] = (300, 4*blok, 4*blok)
    for alan, (egim, sapma, fark) in sonuc.items():
        e, s, f = butce.get(alan, (0, 0, 0))
        if egim > e or sapma > s or fark > f:
            raise ValueError(f'{ad} {alan} {egim} B/iş, sapma {sapma} B, fark {fark} B')
