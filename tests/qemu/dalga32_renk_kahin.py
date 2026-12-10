"""Düzenleyicinin renklendirmesini QMP ekranından piksel piksel ölç."""
import os
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from duzenle_kahin import ARKA, piksel, tamam, tus
from surec_elf import derle
from surec_imaj import imajlar

BEYAZ, ANAHTAR, YORUM, METIN, DEGISKEN, SAYI = (
    0xFFFFFF, 0x00FFD7, 0x82AC94, 0x99FF66, 0xD6BAFF, 0xFFBD5C
)
KAYNAK = [
    [('işlev', ANAHTAR), (' f() { ', BEYAZ), ('ver', ANAHTAR), (' ', BEYAZ),
     ('32', SAYI), ('; } ', BEYAZ), ('// işlev', YORUM)],
    [('/* ver', YORUM)],
    [('iç /* işlev */ yorum */', YORUM), (' ', BEYAZ), ('ver', ANAHTAR), (' ', BEYAZ),
     ('"eğer \\"ver\\""', METIN), (';', BEYAZ)],
    [('r#"ver', METIN)],
    [('iç // ver"#', METIN), (' ', BEYAZ), ('doğru', ANAHTAR)],
]
KABUK = [
    [('eğer', ANAHTAR), (' echo ', BEYAZ), ('${#ad[@]}', DEGISKEN), (' ', BEYAZ),
     ('2', SAYI), (' ', BEYAZ), ('"son"', METIN)],
    [(' # kaynak', YORUM)],
    [('son', ANAHTAR)],
]
DOSYALAR = {
    f'renk.{uzanti}': '\n'.join(''.join(m for m, _ in satir) for satir in kaynak).encode()
    for uzanti, kaynak in [('kem', KAYNAK), ('ks', KABUK), ('txt', KAYNAK)]
}


def renk_kos(c, ilk_pid=1):
    ornekler = [
        ('duzenle /ev/veri/renk.kem', KAYNAK),
        ('duzenle /ev/veri/renk.ks', KABUK),
        ('duzenle /ev/veri/renk.txt', KAYNAK),
    ]
    for pid, (komut, satirlar) in enumerate(ornekler, ilk_pid):
        c.input(komut)
        kesitler = []
        for y, satir in enumerate(satirlar):
            x = 0
            for metin, renk in satir:
                kesitler.append((y, x, metin, BEYAZ if komut.endswith('.txt') else renk, ARKA))
                x += len(metin)
        kesitler.append((-1, 0, komut.split()[1] + '  1:1', 0, BEYAZ))
        piksel(c, kesitler, (0, 0))
        tus(c, 'q', ctrl=True)
        tamam(c, 'duzenle', pid)
    print('DUZENLE RENK OK .kem, .ks ve düz .txt ekranı', flush=True)


def kos(w):
    elf = w / 'duzenle.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/duzenle.kem'), elf)
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()}, dosyalar=DOSYALAR)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        renk_kos(c)
        c.shutdown()


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
