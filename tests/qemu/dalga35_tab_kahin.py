"""Gerçek klavyeyle komut, betik işlevi ve yol tamamlamasını doğrular."""
import argparse
from pathlib import Path

from bekle import tam_seri
from boru_kahin import BoruConsole
from calisma_dizini import calisma_dizini
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from duzenle_kahin import yaz
from surec_imaj import imajlar


BETIK = b"""islev d52say {
  echo say:$1
}
islev d52satir {
  echo satir:$1
}
"""


def kos(w):
    usb, nvme, sata = imajlar(w, {}, dosyalar={"d52sekme.ks": BETIK})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)

        def bekle(veri):
            c.expected += veri
            tam_seri('Dalga 35 Tab', c.output, c.expected, p, 12)

        def tamamla(satir, sonraki, cikti, *, sagda=0, liste=None):
            yaz(c, satir)
            for _ in range(sagda):
                c.vurus('left')
            c.vurus('tab')
            if liste:
                bekle(liste)
            yaz(c, sonraki)
            c.vurus('ret')
            bekle(cikti + b'KABUK_HAZIR\n')

        tamamla('ec', ' merhaba', b'merhaba\n')
        tamamla('echo ikinci', '', b'ikinci\n', sagda=len('ho ikinci'))
        c.run('mkdir /ev/tab', b'')
        c.run('mkdir /ev/tab/dizin', b'')
        c.run('yaz /ev/tab/dizin/ic.txt icerik', b'')
        c.run('yaz /ev/tab/alfa.txt ilk', b'')
        c.run('yaz /ev/tab/alfa2.txt ikinci', b'')
        tamamla('cat /ev/tab/al', '.txt', b'ilk\n', liste=b'alfa.txt\nalfa2.txt\n')
        tamamla('cat /ev/tab/dizi/ic.txt', '', b'icerik\n', sagda=len('zi/ic.txt'))
        tamamla('cat /ev/tab/olmayan', '.txt', b'HATA bulunamadi\n')
        c.run("calistir /ev/veri/d52sekme.ks")
        tamamla("d52s", " bir", b"HATA bilinmeyen komut\n")
        c.run("kaynak /ev/veri/d52sekme.ks")
        tamamla("d52s", "y bir", b"say:bir\n", liste=b"d52say\nd52satir\n")
        tamamla("d52sat iki", "", b"satir:iki\n", sagda=len(" iki"))
        c.shutdown()
    print('TAB OK komut, yol, betik işlevi, aday listesi, imleç ortası ve eşleşme yok')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", nargs="?", type=Path)
    p.add_argument("--derleyici")
    p.add_argument("--kaynak", type=Path, default=CEKIRDEK)
    a = p.parse_args()
    if a.derleyici:
        with calisma_dizini(prefix="d52-tab-") as gecici:
            w = Path(gecici)
            cekirdek_derle(w, a.derleyici, a.kaynak)
            kos(w)
    elif a.dizin:
        kos(a.dizin.resolve())
    else:
        p.error("dizin veya --derleyici gerekli")
