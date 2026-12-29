"""RTC tarihi, zamanlayıcı sırası ve metin olarak kalan hatırlatmayı sınar."""
from datetime import datetime, timedelta
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from dalga31_zaman_kahin import baslangic, zamanli_isi_bekle
from surec_imaj import imajlar


def kos(w):
    u, n, s = imajlar(w, {})
    rtc = datetime(2024, 2, 29, 9, 42)
    with boot(w, u[0], n, s, klavye='ps2', ag_aygitlari=('-nic', 'none'),
              rtc_baslangic=rtc) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('takvim etkinlik listele')
        c.run('takvim etkinlik ekle 2100-02-29 09:42:00 Olmaz',
              b'HATA takvim etkinlik tarihi gecersiz\n')
        c.run('takvim etkinlik ekle 2024-02-28 09:42:00 Gecmis',
              b'HATA takvim etkinlik zamani gecmis\n')
        c.run('takvim etkinlik ekle 2024-03-01 08:00:00 Ders',
              b'ETKINLIK kayit 1\n')
        c.run('zamanla 1 echo komut', b'ZAMANLA kayit 2\n')
        c.run('takvim etkinlik listele', b'ETKINLIK 1 2024-03-01 08:00:00 Ders\n')
        c.run('zamanla listele', b'ETKINLIK 1 2024-03-01 08:00:00 Ders\nZAMANLA 2 echo komut\n')
        c.run('zamanla iptal 2', b'ZAMANLA iptal 2\n')

        tarihler = []

        def tarih_al(b):
            tarihler.append(datetime.fromisoformat(b.decode().strip()))

        c.run('tarih', tarih_al)
        hedef = (tarihler[0] + timedelta(seconds=8)).isoformat(' ')
        baslik = 'yaz /ram/hatali bunu'
        ilk = baslangic(c)
        c.run(f'takvim etkinlik ekle {hedef} {baslik}', b'ETKINLIK kayit 3\n')
        zamanli_isi_bekle(c, f'HATIRLATMA 3 {hedef} {baslik}\n'.encode(), ilk, 500, ust=16)
        c.run('cat /ram/hatali', b'HATA bulunamadi\n')
        c.run('takvim etkinlik listele', b'ETKINLIK 1 2024-03-01 08:00:00 Ders\n')
        c.run('zamanla iptal 1', b'ZAMANLA iptal 1\n')
        c.run('takvim etkinlik listele')
        c.shutdown()
    print('TAKVIM OK artık gün, saat, etkinlik kuyruğu ve tek seferlik hatırlatma', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
