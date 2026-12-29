"""H6. Tek RAMFB oturumunda altı uygulama ve araçlar kapandıktan sonra canlı bellek."""
import gorunum139
import argparse
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import ramfb_eski
import re
import secrets
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from arm86 import kos
from bekle import bekle
from dalga42_saglam_kahin import bolge_kullanimi, bos_baytlar
from dalga43_arm import bellek
from kabul_egilim import egilim
from masa_temel import duvar_ornekleri, resim_denetle


def olc(w, q, adres):
    oku = partial(bellek, w, q)

    def sayi(ad):
        return struct.unpack('<Q', oku(adres[ad], 8))[0]

    def durak():
        q.call('stop')
        try:
            # WFI sonrasındaki PC'yi komutun kendisiyle doğrula. Geçici
            # giriş bölgesinin boşalmasını bellek sayısından çıkarsama.
            ham = q.call('human-monitor-command', {'command-line': 'info registers'})
            pc = int(re.search(r'PC=([0-9a-fA-F]+)', ham)[1], 16)
            if not adres['av_masa_yurut'] <= pc <= adres['son']:
                return None
            wfi = bytes.fromhex('7f2003d5')
            if oku(pc-4, 4) == wfi:
                pc -= 4
            elif oku(pc, 4) != wfi:
                return None
            alt, ust = adres['__heap_start'], sayi('kem_bump')
            assert alt < ust <= adres['__heap_end']
            canli = ust-alt-bos_baytlar(oku, alt, ust, sayi('kem_bos'))
            bolge = bolge_kullanimi(oku, adres['kem_global_bolge'])
            assert 0 < bolge <= canli
            # Tek CPU'da çerçeve rezervi kurulmaz. Olmayan sayacı
            # sıfır kullanılmış çerçeve diye raporlama.
            sonuc = dict(cekirdek_heap=canli, bolge=bolge, pc=pc)
            k = sayi('kaf_yonetim')
            if k:
                bos = struct.unpack('<Q', oku(k+136, 8))[0]
                assert struct.unpack('<256Q', oku(k+256, 2048)).count(0) == bos
                sonuc['bos_cerceve'] = bos
            return sonuc
        finally:
            q.call('cont')

    return bekle('ARM masaüstü WFI', durak, sure=5)


def tur(c, kare, hucre, bas, baslik, ara, kapat):
    bas('a')
    hucre(200, 172, 'a')
    bas('backspace')
    hucre(200, 172, ' ')
    bas('f2')
    baslik(104, 68, 'Dosyalar')
    ara('rapor', 'a-rapor.txt')
    bas('ret')
    baslik(120, 76, 'Düzenle')
    hucre(120, 100, 'not')
    kapat()
    baslik(104, 68, 'Dosyalar')
    ara('resim', 'resim.png')
    bas('ret')
    baslik(120, 76, 'Görüntüleyici')
    son = 3*(403*1024+663)
    renk = duvar_ornekleri()[0][2][-1][-1]
    bekle('Son PNG pikseli', lambda: kare()[2][son:son+3], lambda v: v == renk, surec=c.surec)
    resim_denetle(kare()[2], 'aarch64')
    kapat()
    baslik(104, 68, 'Dosyalar')
    kapat()
    bas('f1')
    baslik(104, 68, 'Ayarlar')
    hucre(104, 92, 'Yazı 1', arka=gorunum139.PANEL)
    kapat()
    bas('f4')
    baslik(104, 68, 'Görev yöneticisi')
    hucre(104, 92, 'Bellek ')
    hucre(104, 108, 'Serbest ')
    kapat()
    baslik(200, 132, 'Terminal')


def dongu(dakika, w, c, q, kare, *girdi):
    adres = {}
    tablo = subprocess.check_output(['nm', '-S', ramfb_eski.imaj().with_suffix('.elf')], text=True)
    for satir in tablo.splitlines():
        s = satir.split()
        if len(s) >= 3:
            adres[s[-1]] = int(s[0], 16)
            if s[-1] == 'av_masa_yurut':
                adres['son'] = adres[s[-1]] + int(s[1], 16)
    kimlik = 'arm93-'+secrets.token_hex(6)
    kayit = []
    yol = Path('build', kimlik+'.jsonl')
    imza = sha256(ramfb_eski.imaj().read_bytes()).hexdigest()
    print('H6 ARM64', yol, imza, flush=True)
    bas = monotonic()
    n = 0
    while n < 12 or len(kayit) < dakika:
        n += 1
        tur(c, kare, *girdi)
        o = olc(w, q, adres)
        print('H6 ARM TUR', n, o, flush=True)
        if n == 2:
            ilk = o
        elif n > 2:
            assert o == ilk, (n, ilk, o)
        gecen = monotonic()-bas
        if dakika and gecen >= (len(kayit)+1)*60:
            assert gecen < (len(kayit)+2)*60, 'Örnek dakikası kaçtı'
            satir = dict(o, oturum=kimlik, tur=len(kayit)+1, masa_tur=n, imaj=imza,
                         gecen_sn=round(gecen, 3))
            with yol.open('a' if kayit else 'x', encoding='utf-8') as f:
                print(json.dumps(satir), file=f, flush=True)
                os.fsync(f.fileno())
            kayit.append(satir)
        if dakika and len(kayit) < dakika:
            # Tur hızını yaklaşık x86 oturumuna sınırla.
            sleep(max(0, 4*n-gecen))
    if dakika > 62:
        veri = kayit[60:]
        for ad in ('cekirdek_heap', 'bolge', 'bos_cerceve'):
            if ad not in ilk:
                continue
            print('H6 ARM', ad, egilim([o['gecen_sn']/60 for o in veri], [o[ad] for o in veri]))
    print('H6 ARM64 OK', n, len(kayit), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dakika', type=int, default=0)
    a = p.parse_args()
    if a.dakika < 0:
        p.error('Süre negatif olamaz')
    with TemporaryDirectory(dir='build', prefix='a93-') as dizin:
        kos(Path(dizin), dongu=partial(dongu, a.dakika))
