"""Kabul kâhinlerini tek değişkenli karşı örneklerle sına."""
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bekle import BeklemeAsimi
from sabotaj104 import degistir, imaj
from sabotaj107 import yakala


def konak(w):
    from sorun109 import iletiler, karsilastir
    from usb_cikar_tak import hazir_mi
    from masa109 import BOY, bolge
    from rpi_kuyruk import karsilastir as ikiz
    from rpi109 import uret

    for satir in iletiler():
        tam = b'KEMGU EFI GIRIS\r\n'+satir+b'\r\n'
        karsilastir('ileti', tam, [satir])
        yakala('Eksik yönlendirme', AssertionError, 'ileti',
               lambda: karsilastir('ileti', tam[:-3]+b'\n', [satir]))
    assert hazir_mi(False, (-1, 1, 1, 1))
    assert not hazir_mi(False, (-1, 1, 2, 1))
    assert not hazir_mi(False, (0, 1, 1, 1))
    assert hazir_mi(True, (0, 1, 1, 1))
    assert not hazir_mi(True, (-1, 1, 1, 1))
    veri = bytearray(BOY[0]*BOY[1]*3)
    alan = b'EKRAN OZET icerik 80 96 160 32 -'
    eski = bolge(veri, alan)
    veri[3*(127*BOY[0]+239)+2] ^= 1
    assert eski != bolge(veri, alan)
    print('HID sırası ve son piksel farkı yakalandı')
    if not shutil.which('llvm-objdump'):
        print('ATLANDI (llvm-objdump yok): Pi imaj farkı')
        return
    (w/'paket').mkdir()
    urun, deney = uret(w, w/'paket')
    b = bytearray(deney.read_bytes())
    b[-1] ^= 1
    deney.write_bytes(b)
    yakala('Pi ek bayt', ValueError, 'İmaj farkı', lambda: ikiz(urun, deney, w/'urun/pi.elf'))


def x86(w):
    import dalga76
    import hata109
    from surec_elf import derle

    normal = Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8')
    masa = w/'masaustu.kem'
    ileti = 'Yer açıp Ctrl+S ile kaydedin'
    masa.write_text(degistir(normal, ileti, 'Kaydetme hatası -28'), encoding='utf-8')
    with patch.object(dalga76, 'elf', lambda d, _, yol: derle(d, masa, yol)):
        yakala('Dolu disk', BeklemeAsimi, ileti, lambda: hata109.kos(w))


def arm(w):
    import ag109
    import yanki109

    # Eski AP beklemesini ve yeni yolu aynı yükte karşılaştır.
    yanki109.dene(w)
    kaynak = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    eski = degistir(kaynak, 'eğer a.ar.bagli ve değil bagli {', 'eğer yanlış {')
    d = w/'kira'
    d.mkdir()
    img = imaj(d, eski, 'build/codegen')
    yakala('Eski DHCP kirası', BeklemeAsimi, 'Eski kira bırakıldı',
           lambda: ag109.sanal(d, 'virtio-net-device', True, 1, img))


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='sab109-') as td:
        {'konak': konak, 'x86_64': x86, 'aarch64': arm}[sys.argv[1]](Path(td).resolve())
