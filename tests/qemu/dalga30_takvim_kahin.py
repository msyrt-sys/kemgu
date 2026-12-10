"""RTC tarih biçimi ve Gregoryen ay görünümünü Python ile karşılaştırır."""
import calendar
from datetime import datetime
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def ay(y, m, rtc):
    rows = [f'{y:04}-{m:02}', ' Pzt Sal Çar Per Cum Cmt Paz']
    for week in calendar.Calendar().monthdayscalendar(y, m):
        rows.append(''.join('    ' if x == 0 else f'[{x:02}]' if (y, m, x) ==
                            (rtc.year, rtc.month, rtc.day) else f' {x:02} ' for x in week))
    return ('\n'.join(rows) + '\n').encode()


def kos(w):
    rtc = datetime(2024, 2, 29, 9, 42)
    u, n, s = imajlar(w, {}, dosyalar={'fmt.ks': b'tarih +%d/%m/%Y %%\n', 'yanlis.ks': b'tarih +%z\n'})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none'), rtc_baslangic=rtc) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('takvim', ay(2024, 2, rtc))
        c.run('takvim 2 2100', ay(2100, 2, rtc))
        c.run('takvim 13 2024', b'HATA takvim ay/yil araligi\n')
        c.run('tarih -I', (rtc.date().isoformat() + '\n').encode())
        c.run('calistir -e /diskler/usb0p2/veri/fmt.ks', (rtc.strftime('%d/%m/%Y %%') + '\n').encode())
        c.run('calistir -e /diskler/usb0p2/veri/yanlis.ks', b'HATA betik satir 1: tarih bilinmeyen bicim\n')
    print('RTC bugünü, Şubat 2024/2100 ve tarih biçimi Python ile eşleşti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
