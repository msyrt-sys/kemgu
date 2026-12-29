"""İşin vadesi kem_tik ile, koşumun tavanı konak saatiyle ölçülür."""
from pathlib import Path
import sys
import time

from bekle import konak_bekle
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def baslangic(c):
    return time.monotonic(), c.sayi('kem_tik')


def zamanli_isi_bekle(c, veri, ilk, alt_tik, ust=4):
    duvar, tik = ilk
    c.expected += veri
    konak_bekle('Zamanlanan işin çıktısı', c.output, lambda b: b == c.expected,
                sure=ust, surec=c.p, bildirim=c.ser)
    gecen = c.sayi('kem_tik') - tik
    sure = time.monotonic() - duvar
    assert alt_tik <= gecen < ust*100 and sure < ust, (gecen, sure, veri)
    print(f'Zamanlanan iş {gecen} konuk tiki, konak {sure:.3f} sn')


def kos(w):
    u, n, s = imajlar(w, {})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('zamanla 0.01 echo vakit', b'ZAMANLA kayit 1\n')
        zamanli_isi_bekle(c, b'ZAMANLA calisti 1\nvakit\n', baslangic(c), 30)
        c.run('zamanla 1 echo ulasma', b'ZAMANLA kayit 2\n')
        c.run('zamanla listele', b'ZAMANLA 2 echo ulasma\n')
        c.run('zamanla iptal 2', b'ZAMANLA iptal 2\n')
        c.run('zamanla listele')
        c.run('zamanla iptal 2', b'HATA zamanla is bulunamadi\n')
        c.run('zamanla 0 echo yanlis',
              b'HATA zamanla <dakika> <komut> | listele | iptal <no>\n')
        c.run('cd /ev')
        c.run('ayarla AD=son')
        c.run('zamanla 0.05 yaz zaman.txt $AD', b'ZAMANLA kayit 3\n')
        ilk = baslangic(c)
        c.run('cd /ram')
        c.run('ayarla AD=yeni')
        zamanli_isi_bekle(c, b'ZAMANLA calisti 3\n', ilk, 240, ust=6)
        c.run('pwd', b'/ram\n')
        c.run('cat /ev/zaman.txt', b'yeni\n')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
