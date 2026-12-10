"""Gerçek GOP ekranında kabuk istemini ve dizin renklerini ölç."""

from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
import subprocess
import sys

from bekle import bekle
from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt, mbr
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from program15_kahin import rtc_yolu
from psf_kahin import font_yukle, glif_ciz, screendump
from surec_imaj import dosyali_fat, imajlar


ARKA, BEYAZ = 0x102040, 0xFFFFFF
renkler = {'klasor/': 0x55FFFF, 'calis': 0x55FF55, 'salt': 0xFFD75F, 'duz': BEYAZ}
font = cache(font_yukle)


@cache
def piksel_satirlari(metin, renk):
    _, (g, y, *_) = font()
    gen = len(metin) * g
    alan = [ARKA] * (gen * y)
    for i, harf in enumerate(metin):
        glif_ciz(alan, gen, y, font(), i * g, 0, ord(harf), renk, ARKA)
    return tuple(b''.join(v.to_bytes(3, 'big') for v in alan[i:i + gen]) for i in range(0, len(alan), gen))


def satir_var(ekran, row, metin, renk):
    gen, yuk, piksel = ekran
    ilk = 8 + row * 16
    if ilk + 16 > yuk - 8:
        return False
    for ofset, beklenen in enumerate(piksel_satirlari(metin, renk)):
        bas = ((ilk + ofset) * gen + 8) * 3
        if piksel[bas:bas + len(beklenen)] != beklenen:
            return False
    return True


def kare(c):
    return screendump(c.q.f, c.w / 'istem.ppm', c.q.response)


def hazir_satiri(ekran):
    baslar = [i for i in range((ekran[1] - 16) // 16) if satir_var(ekran, i, 'KABUK_HAZIR', BEYAZ)]
    return max(baslar, default=-1)


def istem(c, adaylar):
    def olc():
        ekran = kare(c)
        hazir = hazir_satiri(ekran)
        return hazir >= 0 and any(satir_var(ekran, hazir + 1, a, BEYAZ) for a in adaylar)

    bekle('GOP istemi ' + repr(adaylar), olc, sure=8, surec=c.p)


def rtc_an(c, yol):
    d = c.q.call('qom-get', {'path': yol, 'property': 'date'})
    return datetime(2000, 1, 1, d['tm_hour'], d['tm_min'], d['tm_sec'])


def zamanli_istem(c, rtc, komut, yol, kod, sonuc=b'', kullanici='kok'):
    once = rtc_an(c, rtc)
    c.run(komut, sonuc)
    sonra = rtc_an(c, rtc)
    fark = (sonra - once).seconds
    assert fark < 10, (once, sonra)
    adaylar = [f'{kullanici}:{yol}:{once + timedelta(seconds=i):%H:%M:%S}:{kod}'
               for i in range(-1, fark + 2)]
    istem(c, adaylar)


def ls_ekran(c, etiket, beklenen):
    def olc():
        ekran = kare(c)
        hazir = hazir_satiri(ekran)
        satirlar = range(max(0, hazir - len(beklenen)), hazir)
        return [ad for ad, renk in beklenen.items() if not any(
            satir_var(ekran, s, ad, renk) for s in satirlar)]

    bekle(etiket, olc, lambda kalan: not kalan, sure=8, surec=c.p)


def fikstur(w):
    imaj = w / 'renk.ext2'
    n = 8192
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-b', '1024', imaj, str(n // 2)], check=True)
    belge = w / 'veri'
    belge.write_bytes(b'deneme\n')
    with (w / 'renk.debugfs').open('w') as f:
        print('mkdir /klasor', file=f)
        for ad, kip in [('calis', '0100755'), ('salt', '0100444'), ('duz', '0100644')]:
            print(f'write {belge} /{ad}\nset_inode_field /{ad} mode {kip}', file=f)
    subprocess.run(['debugfs', '-w', '-f', w / 'renk.debugfs', imaj], check=True, capture_output=True)
    nvme, = gpt(w / 'renk-nvme.img', [(imaj, 0, DATA)], bolum_sektor=n)
    return nvme


def kos(w):
    usb, _, _ = imajlar(w, {})
    nvme = fikstur(w)
    fat = w / 'renk.fat'
    dosyali_fat(fat, {'renk': {'fat-salt.txt': b'FAT izin bayragi\n'}})
    b = fat.read_bytes()
    kisa_ad = b'F0000001TXT'
    assert b.count(kisa_ad) == 1
    with fat.open('r+b') as f:
        f.seek(b.index(kisa_ad) + len(kisa_ad))
        f.write(b'\x21')
    sata = mbr(w / 'renk-sata.img', fat, 0, 0xCC336699)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        rtc = rtc_yolu(q)
        istem(c, ['> '])
        c.run('bagla ext2 nvme0p1 /mnt/renk')
        zamanli_istem(c, rtc, 'ayarla ISTEM=%u:%d:%t:%k', '/ev', 0)
        zamanli_istem(c, rtc, 'cd /mnt/renk', '/mnt/renk', 0)
        zamanli_istem(c, rtc, 'cat yok', '/mnt/renk', 1, b'HATA bulunamadi\n')
        c.run('echo $?', b'1\n')

        def liste(s):
            assert set(s.decode().splitlines()) == {*renkler, 'lost+found/'}, s

        c.run('ls', liste)
        ls_ekran(c, 'normal ls rengi', dict.fromkeys({*renkler, 'lost+found/'}, BEYAZ))
        c.run('ls --renk', liste)
        ls_ekran(c, 'renkli ls', {**renkler, 'lost+found/': 0x55FFFF})
        c.run('ls --renk /diskler/sata0p1/renk', b'fat-salt.txt\n')
        ls_ekran(c, 'FAT salt okunur rengi', {'fat-salt.txt': 0xFFD75F})
        c.run('ayarla ISTEM=')
        istem(c, ['> '])
        c.run('ls --renk /mnt/renk/yok', b'HATA bulunamadi\n')
        c.run('bagla --yazilabilir usb0p2')
        parola_komut(c, 'kullanici ekle ada 1000 100 /ev/ada', 'yerelparola')
        c.run('sync')
        c.shutdown()
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')
        parola_komut(c, 'giris ada', 'yerelparola', b'GIRIS ada\n')
        zamanli_istem(c, rtc_yolu(q), 'ayarla ISTEM=%u:%d:%t:%k', '/ev/ada', 0, kullanici='ada')
    print('ISTEM OK kullanıcı, dizin, RTC, durum ve FAT/ext2 liste renkleri', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
