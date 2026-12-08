"""Kabuktaki ps satırını gerçek süreç kaydıyla karşılaştırır."""

from pathlib import Path
import re
import struct
import sys

from bekle import bekle
from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w):
    usb, nvme, sata = imajlar(w, {'hesap.elf': (w / 'hesap.elf').read_bytes()})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        tablo = c.symbols['kdl_dilim_tablo']

        def kayit():
            # KXS_KAYIT_BOYU, KXS_DURUM_OFS ve ardışık PID/çıkış/dilim alanları.
            ham = c.mem(tablo, 8*272)
            return next((r for i in range(8)
                         if (r := struct.unpack_from('<4Q', ham, 272*i+160))[1] == 1), (0, 0, 0, 0))

        c.run('baslat hesap uzun &', b'pid=1\n')
        bekle('ilk süreç dilimi', kayit, lambda r: r[3] > 0, sure=10, surec=p)
        c.run('sonlandir 1')
        durum, pid, _, dilim = kayit()
        assert durum == 4 and dilim > 0, kayit()

        def sonuc(s):
            m = re.fullmatch(rb'1 sonlandi (?:.*/)?hesap\.elf (\d+)\n', s)
            assert m and int(m[1]) == dilim, (s, pid, durum, dilim)

        c.run('ps', sonuc)
        c.run('bekle 1', b'[hesap.elf pid=1 SONLANDIRILDI: sonlandir (kullanici)]\n')
        assert kayit() == (0, 0, 0, 0), kayit()
        c.run('ps')
        c.shutdown()
    print(f'PS/QMP PID={pid} durum={durum} dilim={dilim}, bekle sonrasında kayıt boş')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
