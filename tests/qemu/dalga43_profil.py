"""Dalga 43 kare tablosunu QMP ile fiziksel konuk belleğinden okur."""

import re
import struct
import subprocess

from bekle import bekle
from surec_kahin import kullanici_bellek


def olcum_kaynagi(kaynak, calisma, *, sabit_cpu=False):
    kod = kaynak.read_text(encoding='utf-8')
    if sabit_cpu:
        # Ölçekli sürükleme ölçümünde görev çubuğunun yarım saniyelik
        # işlemci örneklerini sabitle. Saat ve çizim yolları çalışır.
        ornek = 'değişken yeni_olcum: MasaOlcum=masa_olcum(is,cpu.grafik);'
        assert kod.count(ornek) == 1
        kod = kod.replace(ornek, 'cpu.grafik=0; ' + ornek)
    bayrak = 'sabit MASA_PROFIL: mantıksal = yanlış;'
    assert kod.count(bayrak) == 1, bayrak
    sonuc = calisma / 'masaustu.kem'
    sonuc.write_text(kod.replace(bayrak, 'sabit MASA_PROFIL: mantıksal = doğru;'),
                    encoding='utf-8')
    return sonuc


def surec_sayfalari(c):
    # kem_surec_hw.kem: sekiz yuva, durum + PID 160'ta, CR3 192'de.
    ham = c.mem(c.symbols['kdl_dilim_tablo'], 8 * 272)
    for yer in range(0, len(ham), 272):
        durum, pid, _, _, cr3 = struct.unpack_from('<5Q', ham, yer + 160)
        if durum and pid:
            yield pid, durum, cr3


def kare_profili(elf, acik, *, olcek=False):
    semboller = subprocess.check_output(['llvm-nm', '--defined-only', elf], text=True)
    tablo = re.findall(r'^([0-9a-f]+) [a-zA-Z] masa_kare_profili$', semboller, re.M)
    komutlar = subprocess.check_output(['llvm-objdump', '-d', elf], text=True)
    saat = re.findall(r'\brdtsc\b', komutlar)
    assert bool(tablo) == bool(saat) == acik, (acik, tablo, saat)
    yapraklar = subprocess.check_output([
        'llvm-objdump', '--disassemble-symbols=masa_piksel', elf
    ], text=True)
    assert '<masa_piksel>:' in yapraklar, yapraklar
    assert 'kdl_bolge_' not in yapraklar, yapraklar
    if not acik:
        assert 'masa_profil_' not in semboller
        print('DALGA43 PROFIL KAPALI ELF içinde sayaç okuması ve profil tablosu yok', flush=True)
        return None

    assert len(tablo) == 1, tablo
    adres = int(tablo[0], 16)
    once = 0

    def kare(c, numara, *, basma=False):
        nonlocal once
        pid = c.sayi('ksv_ekran_sahibi')
        cr3, = [kok for kimlik, _, kok in surec_sayfalari(c) if kimlik == pid]
        taban, = struct.unpack('<Q', kullanici_bellek(c, cr3, adres, 8))
        bicim = '<6Q' if olcek else '<5Q'

        def oku():
            return struct.unpack(bicim, kullanici_bellek(c, cr3, taban, struct.calcsize(bicim)))

        sira, *sayaclar = bekle(
            'QMP kare profili', oku, lambda t: t[0] > once and (not basma or t[3:5] == (0, 0)),
            sure=3, surec=c.p
        )
        if once:
            assert sira == once + 1, (numara, once, sira)
        once = sira
        if basma:
            assert min(sayaclar[:2]) > 0 and sayaclar[2:] == [0, 0], sayaclar
            return
        assert min(sayaclar) > 0, (numara, sayaclar)
        if olcek:
            assert sayaclar[4] <= sayaclar[3], (numara, sayaclar)
        print(f'DALGA43 PROFIL {numara},' + ','.join(map(str, sayaclar)), flush=True)
        return sayaclar

    return kare
