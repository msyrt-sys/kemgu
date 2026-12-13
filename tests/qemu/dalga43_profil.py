"""Dalga 43 kare tablosunu QMP ile fiziksel konuk belleğinden okur."""

import re
import struct
import subprocess

from bekle import bekle
from surec_kahin import ADRES


def olcum_kaynagi(kaynak, calisma):
    kod = kaynak.read_text(encoding='utf-8')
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


def kullanici_bellek(c, cr3, adres, boy):
    sonuc = bytearray()
    while boy:
        taban = cr3 & ADRES
        for kay in (39, 30, 21, 12):
            konum = taban + ((adres >> kay) & 511) * 8
            deger, = struct.unpack('<Q', c.mem(konum, 8))
            assert deger & 1, (hex(adres), kay, hex(deger))
            taban = deger & ADRES
            if kay in (30, 21) and deger & 128:
                break
        maske = (1 << kay) - 1
        ofset = adres & maske
        parca = min(boy, maske + 1 - ofset)
        sonuc.extend(c.mem((taban & ~maske) + ofset, parca))
        adres += parca
        boy -= parca
    return bytes(sonuc)


def kare_profili(elf, acik):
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

    def kare(c, numara):
        nonlocal once
        pid = c.sayi('ksv_ekran_sahibi')
        cr3, = [kok for kimlik, _, kok in surec_sayfalari(c) if kimlik == pid]
        taban, = struct.unpack('<Q', kullanici_bellek(c, cr3, adres, 8))

        def oku():
            return struct.unpack('<5Q', kullanici_bellek(c, cr3, taban, 40))

        sira, girdi, duzen, cizim, sunum = bekle(
            'QMP kare profili', oku, lambda t: t[0] > once, sure=3, surec=c.p
        )
        if once:
            assert sira == once + 1, (numara, once, sira)
        once = sira
        assert min(girdi, duzen, cizim, sunum) > 0, (numara, girdi, duzen, cizim, sunum)
        print(f'DALGA43 PROFIL {numara},{girdi},{duzen},{cizim},{sunum}', flush=True)

    return kare
