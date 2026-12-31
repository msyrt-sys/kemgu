"""Yalnız geçici çekirdeklerde eski kusurları geri getir. Özgül karşı örneği ara."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dalga62

from bekle import BeklemeAsimi
from okuyucu63 import dene as okuyucu
from sabotaj104 import degistir, imaj
from sabotaj107 import kayit, yakala
from surec108 import sinav
from ilk108 import CEKIRDEK, kos
from yuk.masa108 import Masa, beklenen, ILK


def kilit_saati():
    from arm_kilit_kahin import kilit_bekle
    from types import SimpleNamespace

    def dene(konak, konuk):
        # Her okumada aynı sahte zaman çizgisinde bir adım. Bilet ilerlemez.
        adim = 0

        def gunluk():
            nonlocal adim
            adim += 1
            return b'ARM KILIT SAYAC 1000\n' if adim == 4 else b''

        saat = SimpleNamespace(monotonic=lambda: adim*konak, sleep=lambda sn: None)
        with patch('bekle.time', saat):
            return kilit_bekle(gunluk, None, [], lambda: adim*konuk)

    # Konakta 30 saniyede konuğa yalnız üç tık verildi. Eski saat burada keser.
    assert dene(10, 1).endswith(b'1000\n')
    yakala('Konukta 2000 tık', BeklemeAsimi, 'ARM bilet', lambda: dene(.1, 1000))
    yakala('Konuk saati durdu', BeklemeAsimi, 'ARM bilet', lambda: dene(30, 0))


def arm(w, d):
    kilit_saati()
    # Beş ayrı kullanıcı senaryosu aynı imajda. Hiçbiri öbürünün sonucunu kabul etmez.
    k = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    for eski, yeni in (
            ('kg_yaz64(kg_oku64(c+144)+200,AEL_OKSUZ);', 'ael_kapat(c);'),
            ('ekran.son=kg_oku64(zaman);', ''),
            ('ael_ac(d,y,argv,ael_ortam(r),pid,doğru)', 'ael_ac(d,y,argv,[],pid,doğru)'),
            ('eğer av_paket_sahibi==r { av_paket_sahibi=0; }', '')):
        k = degistir(k, eski, yeni)
    bekle = k[k.index('işlev av_ag_bekle('):k.index('işlev av_elf_tcp(')]
    assert bekle.count('t+8') == 2
    k = degistir(k, bekle, bekle.replace('t+8', 's+24'))
    img = imaj(w, k, d)
    adlar = ['zincir', 'soket', 'ekran', 'paket', 'ortam']
    yakala('ARM süreç', AssertionError, str([(1, a) for a in adlar]),
           lambda: sinav(img, d, 1, adlar, (1,)))


def x86(w, d):
    from gecikme107 import kos as gecikme
    from tur107 import BEYAZ, SECIM, baslik

    kayit()
    # Gerçek ekran ve tam kare denetimi değişmeden yalnız son BGR baytını boz.
    # Menüdeki seçili 'Terminal' satırı gecikme ölçümünün ilk GOP denetimidir.
    metin = baslik('Terminal', SECIM, BEYAZ)
    with patch('tur107.baslik', return_value=metin[:-1]+bytes([metin[-1] ^ 1])):
        hedef = w/'gop'
        hedef.mkdir()
        yakala('GOP son piksel', BeklemeAsimi, "GOP 'Terminal' (20, 455)",
               lambda: gecikme(hedef, d, 1))
    for gen, yuk in ((1024, 768), (1920, 1080)):
        ekran = Masa(None, gen, yuk)
        veri = b'\n'.join(beklenen(gen, yuk, ILK))
        ekran.denetle('Sağlam', veri=veri)
        bozuk = veri[:-1]+bytes([veri[-1] ^ 1])
        yakala('Piksel', ValueError, 'ekran farkı', lambda: ekran.denetle('Bozuk', veri=bozuk))
    eksik = degistir(dalga62.SAYFA['/liste'], 'Şule', 'Şula')
    with patch.dict(dalga62.SAYFA, {'/liste': eksik}):
        yakala('Son satır', BeklemeAsimi, "Masaüstü hücreleri '  Şule' (88, 212)",
               lambda: dalga62.dene(d, 'liste'))
    masa = w/'masaustu.kem'
    engel = 'değil (ham_mod==4 ve (ham_kod==331 veya ham_kod==333) ve m.odak>=1 ve web_mi(dizi_al(oturumlar,m.odak-1).tur))'
    masa.write_text(degistir(Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8'),
                             engel, 'doğru'), encoding='utf-8')
    yakala('Alt+Sol', BeklemeAsimi, "Masaüstü hücreleri 'İlk' (88, 148)",
           lambda: okuyucu(d, 'sekme', kaynak=masa))
    from dalga37_openssh_qemu import kos as terminal
    Path('build/dalga37').mkdir(exist_ok=True)
    masa.write_text(degistir(Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8'),
                             'kod==46 ve değil t.uzak', 'kod==46'), encoding='utf-8')
    yakala('Uzak Ctrl+C', BeklemeAsimi, 'pty_tuslari',
           lambda: terminal(d, False, True, True, masa_kaynak=masa))
    k = degistir(CEKIRDEK.read_text(encoding='utf-8'),
                 'KS_PROGRAM_ONBELLEK_BOYU: tam64 = 1572864;',
                 'KS_PROGRAM_ONBELLEK_BOYU: tam64 = 32768;')
    yakala('ELF tekrar okundu', AssertionError, "('ELF isabeti', 0, 1)", lambda: kos(w, d, k))


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='sabotaj108-') as td:
        {'aarch64': arm, 'x86_64': x86}[sys.argv[1]](Path(td).resolve(), sys.argv[2])
