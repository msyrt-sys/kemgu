"""Masaüstü süreç kapılarının gerçek x86 QEMU kâhini."""

import gorunum139
import argparse
import os
from pathlib import Path
import subprocess

from bekle import bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import git, uygulamayi_kapat
from dalga36_terminal_kahin import satiri_bul
from dalga42_masaustu_kahin import bildirim_goster, dugme_bekle, uygulama_hucre
from dalga42_saglam_kahin import anlik_bellek, semboller
from dalga43_profil import surec_sayfalari
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


CEKIRDEK = Path('test/ornekler/kem_os_x86_kabuk.kem')
ANA = gorunum139.hucre()
KOMUT = 'baslat masaustu oturum'


def bos_masa_bellek(c, adresler):
    # Zamanlayıcı bekleyen masaüstünü görürken çekirdek hâlâ bir olay
    # işliyor olabilir. Asıl örneği çekirdek boşta uyuduğunda al.
    def oku():
        return anlik_bellek(c, adresler, bos_cekirdek=True)

    return bekle('Masaüstü ve çekirdek beklemede', oku, aralik=.02, surec=c.p)


def baski_cekirdegi(w):
    kod = CEKIRDEK.read_text(encoding='utf-8')
    once = 'eşleş kxs_hazirla(uefi_surec_ayirici,p.son_program.plan,argv,ortam,ebeveyn) {'
    sonra = '''değişken tutulan: Dizi<tam64> = d43_baski_al(ebeveyn,p.son_program.ad,
            kxs_cerceve_sayisi(kxs_yer(p.son_program.plan.giris)));
        değişken aday: sonuç<tam64,metin> = kxs_hazirla(uefi_surec_ayirici,p.son_program.plan,argv,ortam,ebeveyn);
        d43_baski_iade(tutulan);
        eşleş aday {'''
    assert kod.count(once) == 1, once
    fikstur = Path('tests/drivers/ekran/dalga43_baski.kem.in')
    hedef = w / CEKIRDEK.name
    hedef.write_text(kod.replace(once, sonra) + '\n' + fikstur.read_text(encoding='utf-8'), encoding='utf-8')
    return hedef


def cekirdek_derle(w, derleyici, kaynak):
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': str(kaynak),
    })


def baski_kos(c, ornek):
    konum = len(c.output())
    c.input(KOMUT)
    uygulama_hucre(c, *gorunum139.hucre(), '> ')

    c.input('calistir yok.elf')
    _, satir = satiri_bul(c, 'Program bulunamadı', baslangic=ANA)
    satiri_bul(c, '> ', sonra=satir, baslangic=ANA)
    uygulama_hucre(c, 1032, 744, ' ' * 30, arka=0x103d4f)
    assert c.sayi('d43_baski_hedef') == 0
    uygulama_hucre(c, *gorunum139.kutu(1280, 800, 1), 'Program bulunamadı.',
                   on=gorunum139.HATA_ON, arka=gorunum139.HATA)
    c.vurus('esc')

    once = c.bos_cerceve()
    pid = c.sayi('kxs_pid_son')
    c.input('calistir /diskler/usb0p2/bin/bellek.elf')
    bildirim_goster(c, 'Bellek yetersiz', ornek)
    uygulama_hucre(c, *gorunum139.kutu(1280, 800, 1), 'Bellek yetersiz.',
                   on=gorunum139.HATA_ON, arka=gorunum139.HATA)
    c.vurus('esc')
    hedef = c.sayi('d43_baski_hedef')
    bos = c.sayi('d43_baski_bos')
    alinan = c.sayi('d43_baski_alinan')
    assert 0 <= bos < hedef and alinan + bos == once, (bos, hedef, alinan, once)
    assert c.sayi('kxs_pid_son') == pid, 'Başarısız tahsis yeni süreç üretti'
    assert c.bos_cerceve() == once, ('Baskı çerçeveleri bırakılmadı', once, c.bos_cerceve())

    c.input('calistir /diskler/usb0p2/bin/bellek.elf')
    _, satir = satiri_bul(c, 'Bellek geri geldi', baslangic=ANA)
    satiri_bul(c, '> ', sonra=satir, baslangic=ANA)
    bekle('Baskı kalktıktan sonra süreç çerçeveleri bırakıldı',
          c.bos_cerceve, lambda adet: adet == once, surec=c.p)
    assert c.sayi('kxs_pid_son') == pid + 1
    assert b'PANIK' not in c.output()[konum:], c.output()[konum:]
    uygulamayi_kapat(c, konum, KOMUT)
    print(f'DALGA43 BASINÇ OK 256 MiB, gereken={hedef}, baskıda boş={bos}, iade={alinan}', flush=True)


def cokme_kos(c, elf, ornek, tekrar):
    konum = len(c.output())
    c.input(KOMUT)
    uygulama_hucre(c, *gorunum139.hucre(), '> ')
    adresler = semboller(elf)
    assert len(adresler) == 5, adresler
    bos = c.bos_cerceve()

    def tikla(x, y):
        git(c, x, y)
        dugme_bekle(c, True)
        dugme_bekle(c, False)

    def tur():
        pid = c.sayi('kxs_pid_son')
        tikla(40, 787)
        x, y = gorunum139.menu_satiri(0, 8)
        tikla(x+12, y+8)
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        c.input('calistir /diskler/usb0p2/bin/ariza.elf')
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        _, x, y, en, _ = gorunum139.pencere(1280, 800, 2)
        _, yol = uygulama_hucre(c, x+en-12, y+32, ' ', arka=gorunum139.duvar_rengi(y+32))
        assert c.sayi('kxs_pid_son') == pid + 1
        assert len(list(surec_sayfalari(c))) == 1
        assert c.bos_cerceve() == bos, ('Çöken uygulama çerçeveleri', bos, c.bos_cerceve())
        return yol

    # Önce yürütülebilir dosya, süreç yuvası ve terminal tamponları ısınır.
    for _ in range(10):
        tur()
    ilk = bos_masa_bellek(c, adresler)
    print(f'DALGA43 ÇÖKME TABAN {ilk}', flush=True)
    for i in range(1, tekrar + 1):
        yol = tur()
        if i == 1:
            ornek.write_bytes(yol.read_bytes())
        if i % 10 == 0 or i == tekrar:
            son = bos_masa_bellek(c, adresler)
            print(f'DALGA43 ÇÖKME {i}: {son}', flush=True)
            assert son[3:] == ilk[3:], ('Canlı yığın veya bölge kullanımı artıyor', i, ilk, son)
    c.input('echo saglam')
    _, y = satiri_bul(c, 'saglam', baslangic=ANA)
    satiri_bul(c, '> ', sonra=y, baslangic=ANA)
    assert b'PANIK' not in c.output()[konum:], c.output()[konum:]
    uygulamayi_kapat(c, konum, KOMUT)
    print(f'DALGA43 ÇÖKME OK {tekrar} yeniden açılış, {ilk} -> {son}', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', default='test/kullanici/masaustu.kem')
    p.add_argument('--ornek', type=Path, required=True)
    p.add_argument('--senaryo', choices=('baski', 'cokme'), default='baski')
    p.add_argument('--tekrar', type=int, default=100)
    a = p.parse_args()
    if a.tekrar < 1:
        p.error('Tekrar sayısı pozitif olmalı')
    w = a.calisma.resolve()
    cekirdek_derle(w, a.derleyici, baski_cekirdegi(w) if a.senaryo == 'baski' else CEKIRDEK)
    masaustu = w/'masaustu.elf'
    derle(a.derleyici, a.kaynak, masaustu)
    if a.senaryo == 'baski':
        kaynak = w/'bellek.kem'
        kaynak.write_text('işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {\n'
                          '    kag_satir("Bellek geri geldi");\n    ver 0;\n}\n', encoding='utf-8')
    else:
        kaynak = w/'ariza.kem'
        kaynak.write_bytes(Path('tests/drivers/ekran/dalga42_ariza.kem.in').read_bytes())
    program = kaynak.with_suffix('.elf')
    derle(a.derleyici, kaynak, program)
    usb, nvme, sata = imajlar(w, {p.name: p.read_bytes() for p in (masaustu, program)})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ram='256M', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        assert q.call('query-memory-size-summary')['base-memory'] == 256 * 1024**2
        if a.senaryo == 'baski':
            baski_kos(c, a.ornek)
        else:
            cokme_kos(c, masaustu, a.ornek, a.tekrar)
        c.shutdown()


if __name__ == '__main__':
    main()
