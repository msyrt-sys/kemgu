#!/usr/bin/env python3
"""M120 ham UART günlüğü. 0 geçti, 1 kırmızı, 2 ölçülmedi."""
import argparse
from functools import cache
from hashlib import sha256
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tests/qemu'))
from psf_kahin import font_yukle, glif_ciz

ODAK, IC = 0x2a6099, 0x17283b
# Ekrana gönderilen olaylardan bağımsız beklentiler. Sıra da sözleşmedir.
ADIMLAR = (
    ('ilk', 'Terminal 1', ODAK), ('ac', 'Terminal 2', ODAK),
    ('terminal', 'ışık', IC), ('odak', 'Terminal 1', ODAK),
    ('tasi', 'Terminal 2', ODAK), ('dose', 'Terminal 2', ODAK),
    ('kapat', 'Terminal 1', ODAK), ('dosyalar', 'Dosyalar', ODAK),
    ('sec', 'BIN/', 0x2563eb), ('resim', 'RENK.PNG', 0x2563eb),
    ('goruntule', 'Görüntüleyici', ODAK), ('png', '', IC),
    ('geri', 'Dosyalar', ODAK), ('duzenle', 'Düzenle', ODAK),
    ('turkce', 'çığ', IC), ('ayarlar', 'Ayarlar', ODAK),
    ('ag', 'Genel  |  Ağ', ODAK), ('gorev', 'Görev yöneticisi', ODAK),
    ('liste', 'PID   Durum  Dilim Surec', IC), ('bellek', 'Bellek %  10 dk', IC),
    ('don', 'Terminal 1', ODAK),
)
font = cache(font_yukle)


@cache
def ciz(yazi, arka, on=0xe6eef5):
    gen = 8*len(yazi)
    p = [arka]*(gen*16)
    for i, harf in enumerate(yazi):
        glif_ciz(p, gen, 16, font(), i*8, 0, ord(harf), on, arka)
    return b''.join(v.to_bytes(3, 'big') for v in p)


def alt_cizgili(yazi):
    # Son piksel sırası başlık ile veri arasındaki çizgidir.
    gen = 8*len(yazi)
    return ciz(yazi, IC)[:15*gen*3] + bytes.fromhex('829ab5')*gen


def liste():
    baslik = 'PID   Durum  Dilim Surec'
    assert len(baslik) == 24
    return alt_cizgili(baslik)


def beklenen(resim_gen=656):
    for ad, yazi, arka in ADIMLAR:
        rgb = ciz(yazi, arka, 0xffffff if ad in ('sec', 'resim') else 0xe6eef5)
        if ad == 'liste':
            rgb = liste()
        if ad == 'png':
            # 4×1 örnek, pencere iç genişliğine en yakın komşuyla büyütülür.
            assert resim_gen % 4 == 0
            satir = b''.join(bytes.fromhex(c)*(resim_gen//4) for c in ('2050c0', 'f0b820', 'a04050', '40c080'))
            rgb = satir*16
        yield ad, sha256(rgb).hexdigest()


def saglama(s):
    sonuc = 0
    for b in s:
        sonuc = (sonuc*257+b) % 1000000007
    return str(sonuc).encode()


def karar(veri, dakika=0, *, matris=False):
    satirlar = []
    for s in veri.splitlines():
        if not s.startswith(b'M120 '):
            continue
        ham, _, son = s.rpartition(b' ')
        if saglama(ham) != son:
            return 2, 'satır sağlaması'
        alan = ham.split()
        if len(alan) < 4 or alan[1] != str(len(satirlar)+1).encode():
            return 2, 'sıra eksik veya yinelenmiş'
        if alan[2] == b'HATA':
            return 1, ham.decode(errors='replace')
        satirlar.append(alan[2:])
    if not satirlar or satirlar[-1][0] != b'SON':
        return 2, 'SON eksik'
    ilk = b' '.join(satirlar[0])
    m = re.fullmatch(rb'MASAUSTU HAZIR (\d{3,4})x(\d{3,4})', ilk)
    if not m or int(m[1]) < 800 or int(m[2]) < 600:
        return 1, 'ekran ölçüsü'
    if ilk not in veri.splitlines():
        return 2, 'ürün hazır bildirimi eksik'
    bas = 1
    if matris or satirlar[1][0].startswith(b'gop'):
        # Her satırda kırmızı artar, mavi sütuna bağlıdır. RGB ve BGR
        # fiziksel yerleşimlerinin ikisi de bu kanonik RGB dizisini vermeli.
        rgb = bytes(k for r in range(16) for c in range(8) for k in (32+r, 64, 128+c))
        karma = sha256(rgb).hexdigest().encode()
        for g, y in ((800, 600), (1024, 768), (1920, 1080), (2560, 1440)):
            for kip in ('rgb', 'bgr'):
                ad = f'gop{g}x{y}-{kip}'.encode()
                if satirlar[bas] != [ad, karma]:
                    return 1, ad.decode()
                bas += 1
    dizi = list(beklenen())
    boy = len(dizi)+1
    tur, kalan = divmod(len(satirlar)-bas, boy)
    if not tur or kalan:
        return 2, 'eksik tur'
    ms = -1
    bellek = []
    for i in range(bas, len(satirlar), boy):
        for j, (ad, karma) in enumerate(dizi):
            if satirlar[i+j] != [ad.encode(), karma.encode()]:
                return 1, f'sıra {i+j+1}, {ad} veya bölge karması'
        son = satirlar[i+boy-1]
        if (len(son) != 6 or son[0] != (b'SON' if i+boy == len(satirlar) else b'TUR')
                or not all(v.isdigit() and len(v) <= 19 for v in son[1:])):
            return 1, 'sayaç biçimi'
        once = ms
        ms, ic, usb, heap, bos = map(int, son[1:])
        bellek.append((heap, bos))
        if ic or usb or not heap or not bos or ms <= once:
            return 1, f'{ms} ms iç={ic} USB={usb} heap={heap} boş={bos}'
    if ms < dakika*60000 or (dakika and tur < 2):
        return 2, 'süre eksik'
    heapler, sayfalar = zip(*bellek)
    return 0, (f'{m[1].decode()}x{m[2].decode()} {tur} tur {ms} ms iç=USB=0 '
               f'heap={min(heapler)}..{max(heapler)} boş={min(sayfalar)}..{max(sayfalar)}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('gunluk', type=Path)
    p.add_argument('--dakika', type=int, choices=[0, 10, 480], default=0)
    a = p.parse_args()
    rc, neden = karar(a.gunluk.read_bytes(), a.dakika)
    print(('GEÇTİ', 'KIRMIZI', 'ÖLÇÜLMEDİ')[rc], neden)
    sys.exit(rc)
