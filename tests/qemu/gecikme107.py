"""105'in üç aşamalı PS/2 turunu konuk sayaçları ve gerçek GOP çıktısıyla ölç."""
import gorunum139
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from math import ceil
import os
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns
from unittest.mock import patch
from psf_kahin import screendump
from dalga42_masaustu_kahin import uygulama_hucre
from tur107 import git, tikla, tur, tus_vur, gop_hucre, ODAK
from bekle import bekle
from dalga43_masaustu import baslat
from masa104 import (ACILIS, AYAR, CEKIRDEK, acilis_konsolu, boot, derle,
                     imaj, kapat, kurulu_imaj, veri_yukle, kayit, parola_komut)

VFS = Path('test/ornekler/kem_os_x86_vfs_ortak.kem')
ALAN = ('gecis', 'dilim', 'sistem', 'kullanici', 'olay', 'hucre', 'dik', 'satir', 'sunum',
        'kopya', 'cagri', 'piksel')


def degis(s, eski, yeni):
    assert s.count(eski) == 1, eski
    return s.replace(eski, yeni)


def cekirdek(w, d):
    # Sondalar yalnız bu konuğun birleşik kaynağına girer. Üretim yolunda sayaç yok.
    k = CEKIRDEK.read_text(encoding='utf-8')
    v = VFS.read_text(encoding='utf-8')
    k = degis(k, 'kxs_bir_dilim(y);', '''
        değişken kayit107: tam64=kxs_baglam(y)+KXS_CPU_OFS;
        değişken once107: tam64=kxm_o64(kayit107);
        değişken t107: tam64=bm_tsc_oku();
        kxs_bir_dilim(y);
        d107_dilim=d107_dilim+bm_tsc_oku()-t107;
        d107_gecis=d107_gecis+1;
        d107_sistem=d107_sistem+kxs_sistem_cevrim;
        d107_kullanici=d107_kullanici+kxm_o64(kayit107)-once107;
    ''')
    v = ''.join(f'küresel değişken d107_{ad}: tam64=0;\n' for ad in ALAN)+v
    giris = 'eğer ksv_ekran_adr == 0 { ver -19; }'
    v = degis(v, giris, giris+' değişken t107: tam64=bm_tsc_oku();')
    son = 'ksv_imlec_cevir(ke.e); ver 0;'
    v = degis(v, '\n        '+son, '''
        ksv_imlec_cevir(ke.e);
        d107_hucre=d107_hucre+1;
        d107_cagri=d107_cagri+bm_tsc_oku()-t107;
        ver 0;''')
    for konum, ad, boy in [('ksv_gop_dikdortgen(ke.e,x,y,gen,yuk,c,d);','dik','gen*yuk'),
                            ('ksv_gop_satir(ke.e.fb+a*ke.e.adim,c,d,ke.e.bicim);','satir','d')]:
        v = degis(v, konum, f'''değişken bas107: tam64=bm_tsc_oku();
            {konum}
            değişken bit107: tam64=bm_tsc_oku();
            d107_sunum=d107_sunum+bit107-bas107;
            d107_kopya=d107_kopya+bit107-t107;
            d107_{ad}=d107_{ad}+1;
            d107_piksel=d107_piksel+{boy};''')
    v = degis(v, 'kxm_y64(p,dx); kxm_y64(p+8,dy);', 'd107_olay=d107_olay+1; kxm_y64(p,dx); kxm_y64(p+8,dy);')
    (w/VFS.name).write_text(v, encoding='utf-8')
    (w/CEKIRDEK.name).write_text(k, encoding='utf-8')
    betik = Path('test/bm_x86_uefi_harness.sh')
    komut = degis(betik.read_text(encoding='utf-8'), str(VFS), '$UEFI_CALISMA_DIZINI/'+VFS.name)
    subprocess.run(['bash', '-c', komut, str(betik)], check=True, env=dict(
        os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w), UEFI_DERLEYICI=d,
        UEFI_KAYNAK=str(w/CEKIRDEK.name)))


def oku(c):
    def bosta():
        c.q.call('stop')
        try:
            if 'HLT=1' in c.q.call('human-monitor-command', {'command-line': 'info registers'}):
                return {ad: c.sayi('d107_'+ad) for ad in ALAN}
        finally:
            c.q.call('cont')
    return bekle('Masaüstü beklemede', bosta, aralik=.002, surec=c.p)


def piksel(c):
    # 1280×776 gövdeyi PSF gliflerinden kur. Açık menü imleci örter.
    from masa_model139 import model
    from gorunum139 import pencere, SECIM, BEYAZ

    def hedef(n, fare=(1125, 640), menu=False):
        ps = [pencere(1280, 800, i+1) for i in range(n)]
        veri = model(1280, 800, ps, n, fare, menu_acik=menu)
        return sha256(veri[:1280*776*3]).hexdigest()

    tek, iki = hedef(1), hedef(2)
    menu = hedef(1, menu=True)
    ic = hedef(1, (45, 463), True)

    def denetle(ad, hedef):
        oku(c)
        gen, yuk, veri = screendump(c.q.f, c.w/'piksel.ppm', c.q.response)
        assert (gen, yuk) == (1280, 800)
        ozet = sha256(veri[:gen*776*3]).hexdigest()
        assert ozet == hedef, ('piksel', ad, ozet, hedef)

    git(c, 1125, 640)
    denetle('ilk', tek)
    tikla(c, 40, 787)
    uygulama_hucre(c, 20, 455, 'Terminal', arka=SECIM, on=BEYAZ)
    gop_hucre(c, 20, 455, 'Terminal', SECIM, BEYAZ)
    denetle('menü', menu)
    git(c, 45, 463)
    denetle('ilk satır', ic)
    git(c, 45, 489)
    denetle('ikinci satır', ic)
    git(c, 1125, 640)
    denetle('menüden çıkış', menu)
    tikla(c, 45, 463)
    uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=ODAK)
    gop_hucre(c, 120, 104, 'Terminal 2')
    denetle('iki pencere', iki)
    tus_vur(c, 'f4', 'alt')
    uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=ODAK)
    gop_hucre(c, 104, 72, 'Terminal 1')
    denetle('kapanış', tek)


def sayac(r):
    # Turda 58 hareket ve dört düğme olayı. Saat kesmeleri ek sunum yapabilir.
    assert r['olay'] == 62, ('PS/2', r)
    assert 0 < r['gecis'] <= 2*r['olay'], ('geçiş', r)
    # Odak değişimi iki pencerenin ortak dış dikdörtgenini kirletir.
    # Açma ve kapama için bu dikdörtgeni ve menüyü birer kere say.
    # 107'nin fazladan çizim bütçesini piksel cinsinden sabit tut.
    from gorunum139 import pencere
    _, x, y, _, _ = pencere(1280, 800)
    _, u, v, w, h = pencere(1280, 800, 2)
    eski = 2*((272+16)*(160+8) + 144*192)
    zorunlu = 2*((u+w-x)*(v+h-y) + 200*318)
    assert 0 <= r['piksel']-zorunlu <= 360000-eski, ('piksel sayısı', r)
    assert 0 < r['hucre'] and 0 < r['dik'] and 0 < r['satir'], r
    assert r['hucre']+r['dik']+r['satir'] <= 5*r['olay'], ('çizim/olay', r)


def yanit_olc(c):
    # Tekli çağrılar, toplu hareketler ve screendump aynı yanıt okuyucusunu
    # kullanır. Bu bekleme konuk çalışmasıyla kesişir, turdan çıkarılmaz.
    oku = c.q.response
    nanosaniye = adet = 0

    def yanit(*args, **kw):
        nonlocal nanosaniye, adet
        bas = monotonic_ns()
        deger = oku(*args, **kw)
        nanosaniye += monotonic_ns()-bas
        adet += 1
        return deger

    with patch.object(c.q, 'response', yanit):
        sure = tur(c)
    assert adet >= 62 and 0 < nanosaniye <= sure[0]*1e6
    return sure, nanosaniye/1e6, adet


def olc(c, n):
    m = c.sayi('kap_tsc_ms')
    assert m > 0
    piksel(c)
    ornekler = []
    for i in range(n):
        once = oku(c)
        sure, qmp, adet = yanit_olc(c)
        son = oku(c)
        r = {ad: son[ad]-once[ad] for ad in ALAN}
        print(i, [round(x, 2) for x in sure], r, 'QMP ms', round(qmp, 3), 'yanıt', adet, flush=True)
        sayac(r)
        ornekler.append(sure+[(r['dilim']-r['sistem']-r['kullanici'])/m, r['kullanici']/m,
                            r['cagri']/m, (r['kopya']-r['sunum'])/m, r['sunum']/m,
                            (r['sistem']-r['cagri']-r['kopya'])/m, sure[0]-r['dilim']/m, qmp, adet])
    print('TSC/ms', m, 'tur, menü, aç, kapat, geçiş, kullanıcı, hücre, aktarım, GOP, diğer sistem, kalan, QMP yanıt ms, adet',
          [round(median(s), 3) for s in zip(*ornekler)], 'p99', sorted(o[0] for o in ornekler)[ceil(.99*n)-1])


def kos(w, d, n, kaynak=Path('test/kullanici/masaustu.kem')):
    elf = w/'masaustu.elf'
    with ThreadPoolExecutor(2) as havuz:
        masa = havuz.submit(derle, d, kaynak, elf)
        cekirdek(w, d)
        masa.result()
    nvme, bolum = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32*2048)
    veri_yukle(w, bolum, {'ayarlar': AYAR, 'sistem': {'kullanicilar': kayit('yon', 0, 0, 'deneme43')},
                           '': {elf.name: elf.read_bytes()}})
    with boot(w, nvme, nvme, sata, **ACILIS, gop_coz=(1280, 800)) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        parola_komut(c, 'giris yon', 'deneme43', b'GIRIS yon\n')
        konum = baslat(c)
        olc(c, n)
        kapat(c, konum)
        c.shutdown()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--tur', type=int, default=3)
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='g107-') as td:
        kos(Path(td).resolve(), a.derleyici, a.tur)
