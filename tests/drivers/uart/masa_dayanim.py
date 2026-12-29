"""H6 açma, taşıma, döşeme ve kapatma döngüsü."""
from time import monotonic
import re
import struct
import subprocess

from bekle import bekle
from dalga75 import Bellek
from dayanim_ag import baglan
from dayanim_olcut import KISA, Ornek, denetle
from masa_olay import yanit, fare, tus
from masa_piksel import ILK, IKI, TASINDI, model, karsilastir


def simgeler(elf):
    satirlar = subprocess.check_output(['nm', '-n', elf], text=True).splitlines()
    return {s[2]: int(s[0], 16) for s in map(str.split, satirlar) if len(s) == 3}


def canli(m, tablo, fark=0):
    def sayi(ad):
        return int.from_bytes(m.oku(tablo[ad]+fark, 8), 'little')
    alt = tablo['__heap_start']
    ust = sayi('kem_bump')
    bos = sayi('kem_bos')
    assert 0 < ust-alt <= 64 << 20, (alt, ust)
    kalan = ust-alt
    gorulen = set()
    while bos:
        assert alt <= bos <= ust-16 and bos not in gorulen, (alt, bos, ust)
        gorulen.add(bos)
        boy, sonraki = struct.unpack('<QQ', m.oku(bos+fark, 16))
        assert 0 < boy <= ust-bos and boy < kalan
        kalan -= boy
        bos = sonraki
    return kalan


def durgun(m, oku, *, masa=True):
    # KXS_TUS_BEKLIYOR (7) çizim ve geçici tahsislerin bittiği evre.
    # Evre ve ölçüm aynı QMP durağında okunur. Sonuca göre örnek seçme.
    def dene():
        m.q.call('stop')
        try:
            tablo = m.oku(m.adres['kdl_dilim_tablo'], 272*8)
            etkin = [i for i in range(0, len(tablo), 272)
                     if struct.unpack_from('<Q', tablo, i+160)[0] not in (0, 3, 4)]
            assert len(etkin) == int(masa), etkin
            if masa and struct.unpack_from('<Q', tablo, etkin[0]+160)[0] != 7:
                return None
            # Çekirdek iş yaparken geçici bölgesi (65.584 + 48 bayt) canlıdır; uygulamanın tuş beklemesi bunu
            # dışlamaz. Boşta işlemci HLT'de durur. ARM yazmaç dökümünde HLT alanı yok, orada yalnız evre bakılır.
            yazmac = m.q.call('human-monitor-command', {'command-line': 'info registers'})
            if 'HLT=0' in yazmac or (not masa and 'HLT=1' not in yazmac):
                return None
            return oku(tablo, etkin)
        finally:
            m.q.call('cont')

    return bekle('Masaüstü olay bekliyor', dene, lambda v: v is not None, sure=5)


def masa_adresi(tablo, etkin):
    i, = etkin
    cr3 = struct.unpack_from('<Q', tablo, i+192)[0]
    giris = struct.unpack_from('<Q', tablo, i+256)[0]
    assert cr3 and giris >= 0x54200000, (cr3, giris)
    # kxs_yer ve kxs_esle, yeni ELF için on tablo sayfası.
    return cr3+10*4096-0x54200000


def olc(m, uygulama=None):
    def ornek(tablo, etkin):
        kullanici = 0
        if etkin:
            fark = masa_adresi(tablo, etkin)
            kullanici = canli(m, uygulama, fark)
        hata = sum(m.sayi('ag_tcp_'+ad) for ad in ('rst', 'red', 'veri_hatasi'))
        return Ornek(m.sayi('kem_tik')*10, canli(m, m.adres), kullanici, len(etkin),
                     m.sayi('ag_tcp_etkin', 4), m.sayi('ag_tcp_bitti'), hata)

    return durgun(m, ornek, masa=uygulama is not None)


def dinle(s, m):
    ag = m.q.call('human-monitor-command', {'command-line': 'info usernet'})
    port, = re.findall(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9001\b', ag)
    yanit(s, 'ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK')
    yanit(s, 'ag tcp dinle', b'TCP dinle 9001')
    return int(port)


def yanki(m, port, no):
    baglan('127.0.0.1', port, no)
    bekle('TCP kapanışı', lambda: m.sayi('ag_tcp_bitti') == no and m.sayi('ag_tcp_etkin', 4) == 0)


def dongu(s, oku, m, elf, sure=0):
    port = dinle(s, m)
    yanit(s, 'masa kayit ac', b'MASA KAYIT ACIK')
    uygulama = simgeler(elf)
    ilk = model(1024, 768)
    acik = model(1024, 768, (ILK, IKI), 2)[:744*3072]
    tasindi = model(1024, 768, (ILK, TASINDI), 2, (256, 154))[:744*3072]
    yarim = model(1024, 768, (ILK, (2, 512, 0, 512, 744)), 2)[:744*3072]
    ornekler = []
    bas = monotonic()
    while len(ornekler) < KISA or monotonic()-bas < sure:
        tus(s, 59, 4)
        tus(s, 28)
        assert oku().startswith(acik), 'pencere açılmadı'
        fare(s, 152, 106)
        fare(s, 152, 106, 1)
        fare(s, 256, 154, 1)
        fare(s, 256, 154, 0)
        assert oku().startswith(tasindi), 'pencere taşınmadı'
        tus(s, 347, bas=1)
        tus(s, 333)
        tus(s, 347, bas=0)
        fare(s, 0, 0)
        assert oku().startswith(yarim), 'pencere döşenmedi'
        tus(s, 62, 4)
        veri = oku()
        assert veri.startswith(ilk[:744*3072]), 'kapanıştan sonra ekran değişti'
        karsilastir(s.komut('ekran ozet'), veri, ilk, 1024, 768)
        no = len(ornekler)+1
        yanki(m, port, no)
        o = olc(m, uygulama)
        if o.hata or o.surec != 1:
            raise ValueError(f'{no}. tur {o}')
        if not sure or no % 100 == 0:
            print(no, round(monotonic()-bas, 2), o, flush=True)
        ornekler.append(o)
    print(denetle(ornekler), flush=True)
