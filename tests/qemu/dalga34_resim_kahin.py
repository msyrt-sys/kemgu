"""Pillow ile üretilen ilk görüntüyü QEMU ekranındaki RGB baytlarıyla karşılaştır."""
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image
from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from psf_kahin import screendump
from surec_imaj import imajlar


KILAVUZ = {
    'gecis.gif': 'goster /ev/veri/gecis.gif',
    'renk420.jpg': 'goster /ev/veri/renk420.jpg',
}


def gifler():
    gen, yuk = 47, 27
    im = Image.new('P', (gen, yuk))
    im.putpalette([(30 + i * 37 + j * 71) % 256 for i in range(256) for j in range(3)])
    im.putdata([(x * 13 + y * 17 + x * y) % 256 for y in range(yuk) for x in range(gen)])
    bir = BytesIO()
    im.save(bir, format='GIF', interlace=True, optimize=False)
    ham = bir.getvalue()
    assert ham[:6] == b'GIF87a' and ham[781] == 0x2c and ham[790] & 64
    # Pillow'un genel tablosunu değişiklik yapmadan görüntüye taşı.
    yerel = (ham[:10] + bytes([ham[10] & 0x7f]) + ham[11:13]
             + ham[781:790] + bytes([ham[790] | 0x87]) + ham[13:781] + ham[791:])
    iki = BytesIO()
    son = im.copy()
    son.putdata([27] * (gen*yuk))
    im.save(iki, format='GIF', save_all=True, append_images=[son], transparency=13, duration=50, optimize=False)
    assert iki.getvalue()[:6] == b'GIF89a'
    return {'gecis.gif': ham, 'yerel.gif': yerel, 'anim.gif': iki.getvalue()}

def jpegler():
    gen, yuk = 57, 39
    im = Image.new('RGB', (gen, yuk))
    im.putdata([((11*x+7*y)%256, (4*x+23*y)%256, (9*x+13*y)%256)
                for y in range(yuk) for x in range(gen)])
    sonuc = {}
    for ad, alt, goruntu, ek in (('renk444', 0, im, {}),
                                 ('renk420', 2, im, {'restart_marker_blocks': 3}),
                                 ('gri', 0, im.convert('L'), {})):
        b = BytesIO()
        goruntu.save(b, format='JPEG', quality=87, subsampling=alt, **ek)
        sonuc[ad + '.jpg'] = b.getvalue()
    assert b'\xff\xdd' in sonuc['renk420.jpg'] and b'\xff\xd0' in sonuc['renk420.jpg']
    return sonuc


def model(ham):
    with Image.open(BytesIO(ham)) as im:
        rgba = im.convert('RGBA')
        arka = Image.new('RGB', rgba.size)
        arka.paste(rgba, mask=rgba.getchannel('A'))
        return arka.size, arka.tobytes()


def kos(w, tur, goruntuler):
    bozuk = next(iter(goruntuler.values()))
    uzanti = 'jpg' if tur == 'jpeg' else tur
    dosyalar = {**goruntuler, f'kisa.{uzanti}': bozuk[:len(bozuk)//2]}
    u, n, s = imajlar(w, {'goster.elf': (w/'goster.elf').read_bytes()}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        for pid, (ad, ham) in enumerate(goruntuler.items(), 1):
            (gen, yuk), bek = model(ham)
            c.input(KILAVUZ.get(ad, f'goster /ev/veri/{ad}'))

            def kare():
                wpx, hpx, rgb = screendump(q.f, w / f'{tur}.ppm', q.response)
                assert wpx >= gen and hpx >= yuk
                alan = b''.join(rgb[y*wpx*3:(y*wpx+gen)*3] for y in range(yuk))
                fark = [abs(a-b) for a, b in zip(alan, bek)]
                tepe, ort = max(fark), sum(fark) / len(fark)
                # İki derleyicide ölçülen JPEG tepe farkı 3, en yüksek ortalama 0.105.
                return (tepe, ort) if tepe <= (4 if tur == 'jpeg' else 0) and ort <= 0.2 else None

            try:
                sonuc = wait_for(p, kare, seconds=14)
            except AssertionError as e:
                raise AssertionError((ad, 'GOP pikselleri Pillow kâhininden farklı')) from e
            if tur == 'jpeg':
                print(f'JPEG {ad} tepe fark={sonuc[0]}, ortalama={sonuc[1]:.3f}', flush=True)
            c.vurus('q')
            c.expected += f'[goster.elf pid={pid} cikis=0]\nKABUK_HAZIR\n'.encode()
            wait_for(p, lambda: c.output() == c.expected)
        c.input(f'goster /ev/veri/kisa.{uzanti}')
        c.expected += f'[goster.elf pid={len(goruntuler)+1} cikis=2]\nKABUK_HAZIR\n'.encode()
        wait_for(p, lambda: b'HATA ' + tur.upper().encode() + b' ' in c.output()
                 and c.output().endswith(c.expected.splitlines(keepends=True)[-2] + b'KABUK_HAZIR\n'))
    print(f'{tur.upper()} Pillow ve GOP: {len(goruntuler)} görüntü ve kısa dosya doğrulandı')


if __name__ == '__main__':
    tur = sys.argv[2]
    kos(Path(sys.argv[1]).resolve(), tur, {'gif': gifler, 'jpeg': jpegler}[tur]())
