"""C111-001. Bir önyüklemede ön plan ELF'i kapat, aynı kabuktan tekrar aç."""

import argparse
import os
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory

from bekle import bekle
from omur105 import ISTEM, KOMUT, Tablet, kapat, kos
from oturum111 import islemler
from smp_kahin import bellek


def goruntu(c):
    # kem_heap.kem'deki 16 baytlık başlıkları dolaş. Bölge zincirlerini
    # sembolden başlayarak izle, salt tepe farkını sızıntı sayma.
    arm = isinstance(c, Tablet)
    sim = c.sim if arm else c.symbols
    oku = (lambda a, n: bellek(c.q, c.w, a, n)) if arm else c.mem
    bas = sim['__heap_start']
    c.q.call('stop')
    try:
        # Yalnız BSP'ye bakmak yetmez: KVM'de öteki çekirdek o anda blok zincirini değiştiriyor olabilir.
        if not arm and 'HLT=0' in c.q.call('human-monitor-command', {'command-line': 'info registers -a'}):
            return None

        def say(ad):
            return int.from_bytes(oku(sim[ad], 8), 'little')
        son, serbest = say('kem_bump'), say('kem_bos')
        assert bas < son <= sim['__heap_end']
        veri = oku(bas, son-bas)
        kok = {k: say(k) for k in ('kem_global_bolge', 'kabuk_tur_bolge', 'kem_tah_aktif_R') if k in sim}
        bos = c.bos() if arm else c.bos_cerceve()
    finally:
        c.q.call('cont')
    blok = {}
    p = bas
    while p < son:
        n, ileri = unpack_from('<QQ', veri, p-bas)
        assert n >= 16 and n % 16 == 0 and p+n <= son
        blok[p] = n, ileri
        p += n
    while serbest:
        _, serbest = blok.pop(serbest)
    canli = {p+16: n for p, (n, _) in blok.items()}
    # Simgesiz bölge başlıklarını yalnız bütün blok zinciri, kapasite
    # ve kayıt sayısı uyuşuyorsa etiketle.
    bilinen = set()
    for ad, p in list(kok.items()):
        if p in bilinen:
            del kok[ad]
        bilinen.add(p)
    for p, n in canli.items():
        if n != 48 or p in kok.values():
            continue
        b, adet = unpack_from('<QI', veri, p-bas)
        if not 0 < adet <= len(canli):
            continue
        for _ in range(adet):
            if canli.get(b, 0) < 65584:
                break
            ileri, kap, dolu = unpack_from('<QQQ', veri, b-bas)
            if not dolu <= kap <= canli[b]-40 or kap < 65536:
                break
            b = ileri
        else:
            if not b:
                kok[hex(p)] = p
    sahip = {}
    for ad, p in kok.items():
        if not p or p not in canli:
            continue
        # Simgesiz başlık bir tahmindir: yeniden kullanılmış 32 baytlık alan eski içeriğiyle başlığa benzeyebilir.
        # Zinciri simgeli bir bölgenin bloğuna çıkıyorsa başlık değildir. Simgeli bölgelerde çakışma hatadır.
        tahmin = ad == hex(p)
        zincir = {}
        b, = unpack_from('<Q', veri, p-bas)
        while b:
            if tahmin and b in sahip:
                zincir = {}
                break
            assert b in canli and b not in sahip and b not in zincir, (hex(b), ad, sahip.get(b))
            adres = b
            b, kap, dolu = unpack_from('<QQQ', veri, b-bas)
            assert dolu <= kap
            zincir[adres] = (ad, dolu)
        sahip.update(zincir)
    return sum(canli.values()), bos, canli, sahip


def kosum(w, arm, adet, tur):
    olcut_sina()
    ornek = []
    ilk_tur = set()
    ek_bloklar = set()

    def acik(c, elf, http, *_):
        islem, _ = islemler(c, elf, http, hazirla=not ornek)
        for i in range(tur if not ornek else 1):
            sonuc = islem()
            if i in (0, 1, 9, 49, tur-1):
                kaydet(c, 'açık', i+1)
                print('ELF', sonuc, flush=True)

    def kaydet(c, durum, i):
        n, bos, blok, sahip = bekle('Durgun yığın', lambda: goruntu(c), surec=c.p)
        if not ornek and durum == 'açık':
            bolge = {a for a, (ad, _) in sahip.items() if ad == 'kabuk_tur_bolge'}
            if i == 1:
                ilk_tur.update(bolge)
            else:
                ek_bloklar.update(bolge - ilk_tur)
        if durum == 'kapalı':
            # Adres serbest kaldıktan sonra aynı boyda yeniden kullanılabilir.
            ek_bloklar.intersection_update(blok)
        kimlik = {a: (b, sahip.get(a, (None,))[0]) for a, b in blok.items()}
        print(durum, len(ornek)+1, i, n, bos,
              [(hex(a), b, sahip.get(a)) for a, b in blok.items()
               if once.get(a) != kimlik[a] and b >= 64000],
              'iade', [hex(a) for a in once if a not in blok and once[a][0] >= 64000], flush=True)
        once.clear()
        once.update(kimlik)
        if durum == 'kapalı':
            ornek.append((n, bos))

    def kapali(c, elf, http, s):
        kaydet(c, 'kapalı', 1)
        for _ in range(1, adet):
            if arm:
                s.yaz(b'baslat masaustu oturum\n')
            else:
                konum = len(c.output())
                c.input(KOMUT)
            acik(c, elf, http)
            if arm:
                c.vurus('esc')
                s.bekle(ISTEM)
                s.komut('sonuc', b'0\n')
                assert c.bos() == 3584
            else:
                kapat(c, konum)
            kaydet(c, 'kapalı', 1)

    once = {}
    kos(w, 'build/codegen', arm, 0, 0, islem=acik, smp=4, kapaninca=kapali)
    assert len(ornek) == adet
    print('Kapanışlar', ornek, 'hâlâ canlı', sorted(map(hex, ek_bloklar)))
    denetle(ornek, ek_bloklar)


def olcut_sina():
    dis = [(1000+655*(i%19//3), 3584) for i in range(50)]
    denetle(dis, set())
    for bozuk, ek in (([(n+16*i, b) for i, (n, b) in enumerate(dis)], set()), (dis[:-1]+[(1000, 3583)], set()), (dis, {1})):
        try:
            denetle(bozuk, ek)
        except AssertionError:
            continue
        raise ValueError('sessiz bozma')


def denetle(ornek, ek_bloklar):
    assert len({bos for _, bos in ornek}) == 1, 'Boş çerçeveler geri dönmedi'
    if len(ornek) >= 50:
        # İlk iki açılış ısınmadır. Bölge 64 KiB'lık adımlarla dolar ve ~19 kapanışta bir boşalır: iki yarının dibi aynı olmalı.
        yari = len(ornek)//2
        ilk, son = (min(n for n, _ in y) for y in (ornek[2:yari], ornek[yari:]))
        assert son <= ilk, f'Kapanış tabanı yükseldi {ilk} {son}'
        assert not ek_bloklar, 'İlk komutun ek blokları geri dönmedi'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mimari', choices=['aarch64', 'x86_64'])
    p.add_argument('--adet', type=int, default=50)
    p.add_argument('--tur', type=int, default=60)
    a = p.parse_args()
    if a.adet < 1 or a.tur < 1:
        p.error('Sayılar pozitif olmalı')
    os.environ['KEMGU_TAHLIYE_ESIK'] = '65536'
    with TemporaryDirectory(dir='build', prefix='o112-') as td:
        kosum(Path(td).resolve(), a.mimari == 'aarch64', a.adet, a.tur)
