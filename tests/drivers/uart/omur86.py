"""Aynı QEMU oturumunda uygulama kapanışlarının kaynak eğrisi."""
from pathlib import Path
from typing import NamedTuple
import os
import re
import struct

from dalga42_saglam_kahin import bolge_kullanimi
from masa_dayanim import canli, durgun, masa_adresi
from surec_kahin import fiziksel_cerceve_haritasi
from surec_elf import derle


class Kaynak(NamedTuple):
    canli: int
    tur_blok: int
    kalici: int
    bos: int
    fd: int
    kullanici: int

    @property
    def net(self):
        return self.canli - self.tur_blok

    def kaydet(self, satir):
        # DAYANIM ham sayısını sakla. Bu üç alan aynı QMP durağına aittir.
        assert (self.bos, self.fd) == (satir['bos_cerceve'], satir['acik_fd'])
        satir.update(kullanici_heap=self.kullanici, cekirdek_qmp=self.canli,
                     tur_blok=self.tur_blok, cekirdek_net=self.net)


def kapasite(m):
    # kem_heap.kem: bölgenin bağlı listesindeki her bloktan önce 16 baytlık
    # malloc başlığı var. Ayrılmış gerçek boyu kullan, hizalamayı tahmin etme.
    adres = m.sayi('kabuk_tur_bolge')
    ilk, adet = struct.unpack('<QI', m.oku(adres, 12))
    assert 0 < adet < 1024
    boy = 0
    for _ in range(adet):
        assert ilk
        tam, _, ilk, sinir, dolu = struct.unpack('<5Q', m.oku(ilk-16, 40))
        assert 0 <= dolu <= sinir <= tam-40
        boy += tam
    assert not ilk
    assert 0 < boy < 1024*1024, boy
    return boy


def olc(s, m, elf=None):
    masa = elf is not None
    durum = s.komut('sistem durum')
    satir = re.search(rb'SAYFA bos kullanilan tepe (\d+) \d+ \d+\nKAYNAK surec fd soket (\d+) (\d+) 0\n', durum)
    assert satir and b'SON COKME yok' in durum, durum[-600:]
    bos, surec, fd = map(int, satir.groups())
    assert surec == int(masa) and not fd, (surec, fd)

    def oku(tablo, etkin):
        # Kullanıcı olay beklerken çekirdek hâlâ komut bölgesini boşaltabilir.
        # Aynı QMP durağında kabuğun da boşta olmasını bekle.
        if masa and 'HLT=1' not in m.q.call('human-monitor-command', {'command-line': 'info registers'}):
            return None
        _, sayi = fiziksel_cerceve_haritasi(m.oku, m.sayi('uefi_surec_ayirici'))
        assert sayi == bos, (sayi, bos)
        return Kaynak(canli(m, m.adres), kapasite(m),
                      bolge_kullanimi(m.oku, m.adres['kem_global_bolge']), bos, fd,
                      canli(m, elf, masa_adresi(tablo, etkin)) if masa else 0)

    return durgun(m, oku, masa=masa)


def denetle(ad, ilk, son):
    assert ilk.bos == son.bos > 0 and ilk.fd == son.fd == 0, (ad, ilk, son)
    assert ilk.kullanici == son.kullanici and ilk.kalici == son.kalici, (ad, ilk, son)
    assert son.net == ilk.net > 0, (ad, ilk, son)


class Egri:
    def __init__(self, s, m, elf=None):
        self.s, self.m, self.elf = s, m, elf
        self.n = int(os.environ.get('H4_N', '1'))
        if self.n < 1:
            raise ValueError('H4_N pozitif olmalı')
        self.ilk = {}
        self.bitti = set()

    def bitir(self, adlar):
        assert self.bitti == set(adlar) and not self.ilk, (self.bitti, adlar, self.ilk)

    def kaydet(self, ad, tur):
        if tur not in (self.n, 4*self.n):
            return
        o = olc(self.s, self.m, self.elf)
        print('H4', ad, tur, *o, o.net, flush=True)
        if tur == self.n:
            assert ad not in self.ilk
            self.ilk[ad] = o
        else:
            denetle(ad, self.ilk.pop(ad), o)
            self.bitti.add(ad)


# Çıkış satırından ayrı bir çıktı tanığı gerekir.
DOSYA = '/mnt/agram/KEMGU/T.TXT'
KISA = {
    'echo': ('deneme', rb'deneme'),
    'hesapla': ('6*7', rb'42'),
    'kedi': (DOSYA, rb'armut'),
    'saat': ('metin', rb'\d{4}-\d\d-\d\d \d\d:\d\d:\d\d'),
}
UZUN = {
    'hesap': ('--kayan 1/8', rb'0\.125'),
    'tablo': ('/mnt/agram/KEMGU/T.CSV', rb'ayva \| 7'),
    'degistir': ('s/ayva/nar/ '+DOSYA, rb'nar'),
    'alanla': ('-f /mnt/agram/KEMGU/A.TXT '+DOSYA, rb'ayva'),
    'wc': (DOSYA, rb' 3  3 17 '+re.escape(DOSYA.encode())),
    'say': (DOSYA, rb'satir=3 kelime=3 bayt=17'),
    'head': ('-n 1 '+DOSYA, rb'armut'),
    'tail': ('-n 1 '+DOSYA, rb'ayva'),
    'grep': ('ayva '+DOSYA, rb'ayva'),
    'sort': (DOSYA, rb'armut'),
    'uniq': (DOSYA, rb'ayva'),
    'bul': ('ayva '+DOSYA, rb'3:ayva'),
    'kes': ('-f 1 '+DOSYA, rb'armut'),
}


def uygulamalar():
    return {**KISA, **UZUN} if int(os.environ.get('H4_N', '1')) > 1 else KISA


def hazirla(k, c):
    (k/'T.TXT').write_bytes(b'armut\narmut\nayva\n')
    (k/'A.TXT').write_bytes(b'{print $1}')
    (k/'T.CSV').write_bytes(b'isim,n\nayva,7\n')
    for ad in uygulamalar():
        derle('build/'+c, Path('test/kullanici')/(ad+'.kem'), k/(ad.upper()+'.ELF'))


def kabuk(s, m):
    egri = Egri(s, m)
    # İlk kullanımdaki sabit tahsisler için bir ısınma turu yap.
    for i in range(4*egri.n+1):
        for ad, (arg, desen) in uygulamalar().items():
            isim = ad.upper()+'.ELF'
            veri = s.komut('calistir /mnt/agram/KEMGU/'+isim+' '+arg)
            assert re.search(rb'\['+re.escape(isim.encode())+rb' pid=[1-9]\d* cikis=0\]', veri, re.I), veri[-320:]
            assert any(re.fullmatch(desen, satir) for satir in veri.splitlines()), veri[-320:]
            egri.kaydet(ad, i)
    egri.bitir(uygulamalar())
