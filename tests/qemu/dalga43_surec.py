"""Masaüstü süreç kapılarının gerçek x86 QEMU kâhini."""

import argparse
import os
from pathlib import Path
import subprocess

from bekle import bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import uygulamayi_kapat
from dalga36_terminal_kahin import satiri_bul
from dalga42_masaustu_kahin import bildirim_goster, uygulama_hucre
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


CEKIRDEK = Path('test/ornekler/kem_os_x86_kabuk.kem')
ANA = (64, 64)
KOMUT = 'baslat masaustu oturum'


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
    uygulama_hucre(c, 72, 92, '> ')

    c.input('calistir yok.elf')
    _, satir = satiri_bul(c, 'Program acilamadi', pencere=ANA)
    satiri_bul(c, '> ', sonra=satir, pencere=ANA)
    uygulama_hucre(c, 1032, 744, ' ' * 30, arka=0x103d4f)
    assert c.sayi('d43_baski_hedef') == 0

    once = c.bos_cerceve()
    pid = c.sayi('kxs_pid_son')
    c.input('calistir /diskler/usb0p2/bin/bellek.elf')
    bildirim_goster(c, 'Bellek yetersiz', ornek)
    hedef = c.sayi('d43_baski_hedef')
    bos = c.sayi('d43_baski_bos')
    alinan = c.sayi('d43_baski_alinan')
    assert 0 <= bos < hedef and alinan + bos == once, (bos, hedef, alinan, once)
    assert c.sayi('kxs_pid_son') == pid, 'Başarısız tahsis yeni süreç üretti'
    assert c.bos_cerceve() == once, ('Baskı çerçeveleri bırakılmadı', once, c.bos_cerceve())

    c.input('calistir /diskler/usb0p2/bin/bellek.elf')
    _, satir = satiri_bul(c, 'Bellek geri geldi', pencere=ANA)
    satiri_bul(c, '> ', sonra=satir, pencere=ANA)
    bekle('Baskı kalktıktan sonra süreç çerçeveleri bırakıldı',
          c.bos_cerceve, lambda adet: adet == once, surec=c.p)
    assert c.sayi('kxs_pid_son') == pid + 1
    assert b'PANIK' not in c.output()[konum:], c.output()[konum:]
    uygulamayi_kapat(c, konum, KOMUT)
    print(f'DALGA43 BASINÇ OK 256 MiB, gereken={hedef}, baskıda boş={bos}, iade={alinan}', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', default='test/kullanici/masaustu.kem')
    p.add_argument('--ornek', type=Path, required=True)
    a = p.parse_args()
    w = a.calisma.resolve()
    cekirdek_derle(w, a.derleyici, baski_cekirdegi(w))
    masaustu, bellek = w/'masaustu.elf', w/'bellek.elf'
    derle(a.derleyici, a.kaynak, masaustu)
    kaynak = w / 'bellek.kem'
    kaynak.write_text('işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {\n'
                      '    kag_satir("Bellek geri geldi");\n    ver 0;\n}\n', encoding='utf-8')
    derle(a.derleyici, kaynak, bellek)
    usb, nvme, sata = imajlar(w, {p.name: p.read_bytes() for p in (masaustu, bellek)})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ram='256M', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        assert q.call('query-memory-size-summary')['base-memory'] == 256 * 1024**2
        baski_kos(c, a.ornek)
        c.shutdown()


if __name__ == '__main__':
    main()
