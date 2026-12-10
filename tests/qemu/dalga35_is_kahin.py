"""Seri çıktıda durdurma, sürdürme ve yuva yeniden kullanıldığında iş sonucu."""
from pathlib import Path
import sys

from bekle import tam_seri
from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def kos(w):
    usb, nvme, sata = imajlar(w, {'isden35.elf': (w/'isden35.elf').read_bytes()})
    yol = '/ev/bin/isden35.elf'
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)

        def cikti(veri):
            c.expected += veri
            tam_seri('Dalga 35 iş denetimi', c.output, c.expected, p, 15)

        c.input(f'calistir {yol} tus')
        cikti(b'IS TUS HAZIR\n')
        c.vurus('z', 'ctrl')
        cikti(b'[1] durdu\nKABUK_HAZIR\n')
        c.run('isler', b'[1] isden35.elf durdu pid=1\n')
        c.run('arka 1', b'')
        c.run('arka 1', b'HATA is durmuyor\n')
        c.input('on 1')
        wait_for(p, lambda: c.sayi('kxs_on_pid') == 1)
        c.vurus('k')
        cikti(b'[isden35.elf pid=1 cikis=0]\nKABUK_HAZIR\n')
        c.run('isler', b'')

        c.input(f'calistir {yol} 7 &')
        cikti(b'pid=2\nKABUK_HAZIR\n[2] isden35.elf bitti cikis=7\n')
        taban = c.symbols['kdl_dilim_tablo']
        def kayitli_pidler():
            alan = c.mem(taban, 8*272)
            return {int.from_bytes(alan[i+168:i+176], 'little') for i in range(0, len(alan), 272)}
        assert 2 in kayitli_pidler()
        # PID tabanlı sekiz yuvalı seçim tam bir tur atana kadar başlat.
        for pid in range(3, 11):
            c.run(f'calistir {yol} 0', f'[isden35.elf pid={pid} cikis=0]\n'.encode())
        assert 2 not in kayitli_pidler(), kayitli_pidler()
        c.run('isler', b'[2] isden35.elf bitti pid=2\n')
        c.run('arka 2', b'HATA is durmuyor\n')
        c.run('on 2', b'[isden35.elf pid=2 cikis=7]\n')
        c.run('echo $?', b'7\n')
        c.run('on 2', b'HATA is bulunamadi\n')
        c.run('isler', b'')

        c.input(f'calistir {yol} 9 &')
        cikti(b'pid=11\nKABUK_HAZIR\n[3] isden35.elf bitti cikis=9\n')
        c.run('bekle %3', b'[isden35.elf pid=11 cikis=9]\n')
        c.run('echo $?', b'9\n')
        c.run('bekle %3', b'HATA is bulunamadi\n')
        c.shutdown()
    print('IS OK Ctrl+Z, arka/on, bekle %N, yuva yeniden kullanımı ve çıkış kodu')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
