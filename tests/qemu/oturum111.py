"""Dört vCPU'da yeni terminal, betik, indirme, kapanış ve boşta sayaçları."""
import argparse
import os
import gorunum139 as gor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from omur105 import (IP, ODAK, VERI, Tablet, arm_olc, hucre, klavye, kos, semboller,
                     x86_olc)
from dalga42_saglam_kahin import bolge_kullanimi
from smp_kahin import arm_soket_bos, sayac
from tur107 import tikla, tus_vur
from uefi_kabuk_kahin import keys


def islemler(c, elf, http, *, hazirla=True):
    arm = isinstance(c, Tablet)
    sim = semboller(elf)
    assert len(c.q.call('query-cpus-fast')) == 4
    hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
    if hazirla:
        klavye(c)
        # Altı uygulamadan sonra menü görev yöneticisinde kalır.
        c.vurus('f1', 'alt')
        for _ in range(6):
            c.vurus('up')
        hucre(c, 20, 455, 'Terminal', arka=gor.SECIM, on=gor.BEYAZ)
        c.vurus('esc')
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)

    def yaz(komut):
        if not arm:
            c.input(komut)
            return
        for i, ch in enumerate(komut+'\n', 1):
            ad, buyuk = keys(ch)
            c.vurus(ad, *(['shift'] if buyuk else []))
            if i % 8 == 0:
                c.hazir()

    def olc():
        if arm:   # biten indirmenin soketi FIN ve TIME_WAIT bitince kalkar
            arm_soket_bos(c.q, c.w, c.sim, c.p)
        # İki ölçer de tam bir kullanıcı süreci ve olay bekleme durumu arar.
        cekirdek, kullanici, bos, fd = arm_olc(c, sim) if arm else x86_olc(c, sim, bosta=True)
        c.q.call('stop')
        try:
            adres = sayac(c.q, c.w, c.sim['sk_alan']) if arm else c.sayi('sk_alan')
            assert adres
            adim = 1024 if arm else 53248
            soket = sum(sayac(c.q, c.w, adres+i*adim) != 0 for i in range(32))
            assert fd == soket == 0, (fd, soket)
            if not arm:
                print('Tahliye, genel ve tur bölgesi', c.sayi('kem_tahliye_sayisi'),
                      *(bolge_kullanimi(c.mem, c.symbols[k]) for k in ('kem_global_bolge', 'kabuk_tur_bolge')),
                      flush=True)
        finally:
            c.q.call('cont')
        return 1, soket, fd, bos, cekirdek, kullanici

    def tur():
        dokun = Tablet.tikla if arm else tikla
        dokun(c, 40, 787)
        hucre(c, 20, 455, 'Terminal', arka=gor.SECIM, on=gor.BEYAZ)
        dokun(c, 45, 463)
        hucre(c, *gor.baslik(2), 'Terminal 2', arka=ODAK)
        yaz('calistir /ev/bin/a.ks')
        hucre(c, *gor.hucre(2), 'oturum105', satirlar=8)
        hucre(c, *gor.hucre(2), 'Çıkış 0', satirlar=8)
        once = len(http.istek)
        yaz(f'calistir /ev/bin/indir.elf http://{IP}/a.txt /ev/indi.txt')
        hucre(c, *gor.hucre(2), f'indir tamam {len(VERI)}', satirlar=12, sure=30)
        assert len(http.istek) == once+1 and http.istek[-1].startswith(b'GET /a.txt ')
        if arm:
            c.vurus('f4', 'alt')
        else:
            tus_vur(c, 'f4', 'alt')
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
        return olc()

    return tur, olc


def oturum(c, elf, http, sure, aralik):
    tur, olc = islemler(c, elf, http)
    print('4 vCPU, süreç soket FD boş_çerçeve çekirdek kullanıcı', flush=True)
    # Kapanışta geçici bir ayırma sürerken taban alma. Arka arkaya
    # iki eşit tam tur aranır. Artış sürüyorsa ölçüme geçmeden dur.
    onceki = None
    for _ in range(5):
        ilk = tur()
        print('Isınma', ilk, flush=True)
        if ilk == onceki:
            break
        onceki = ilk
    else:
        raise AssertionError('Isınma sonunda kaynak sayaçları sabitlenmedi')
    bas = monotonic()
    while monotonic()-bas < sure:
        son = tur()
        print(round(monotonic()-bas, 1), len(http.istek), son, flush=True)
        assert son[:4] == ilk[:4], (ilk, son)
        sleep(min(aralik, max(0, sure-(monotonic()-bas))))
    son = olc()
    print('Bitiş', round(monotonic()-bas, 1), ilk, son, flush=True)
    assert son == ilk, (ilk, son)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=['aarch64', 'x86_64'])
    ap.add_argument('--sure', type=int, default=1800)
    ap.add_argument('--on-plan', action='store_true',
                    help='C111-001 için x86 masaüstünü kabuğun ön planında başlat')
    a = ap.parse_args()
    if a.on_plan:
        if a.mimari != 'x86_64':
            ap.error('--on-plan yalnız x86_64 için kullanılabilir')
        os.environ['KEMGU_TAHLIYE_ESIK'] = '65536'
    assert a.sure > 0
    with TemporaryDirectory(dir='build', prefix='o111-') as td:
        kos(Path(td).resolve(), 'build/codegen', a.mimari == 'aarch64', a.sure, 30,
            islem=oturum, smp=4, her_tur=not a.on_plan, kurulu=not a.on_plan)
