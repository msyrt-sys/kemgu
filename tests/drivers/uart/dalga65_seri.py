"""Klavye olmadan seri soketten kabuk düzenleme ve çıktı denetimi."""
from pathlib import Path
import subprocess
import sys

from dalga36_seri_qemu import HAZIR
from seri_akis import SeriAkis
from dalga36_pty_qemu import uefi_komutu, usb_hazirla
from dalga12_fat import Fat
from calisma_dizini import calisma_dizini
from dalga43_surec import CEKIRDEK, cekirdek_derle


def seri_dene(w):
    # 65536 bayt, en uzun satır 65529 bayt. CRLF ikinci kez çevrilmemeli.
    uzun = bytes(33 + i % 90 for i in range(65529)) + b'\r\nson!\n'
    assert len(uzun) == 65536
    esp, disk = usb_hazirla(w, {}, dosyalar={'uzun.txt': uzun})
    komut = ['qemu-system-x86_64', *uefi_komutu(w), '-no-reboot', '-nic', 'none',
             '-device', 'qemu-xhci,id=x', '-drive', f'file={esp.disk},if=none,id=boot,format=raw',
             '-device', 'usb-storage,bus=x.0,drive=boot,bootindex=1',
             '-audiodev', 'none,id=s', '-device', 'intel-hda', '-device', 'hda-output,audiodev=s',
             '-monitor', 'none', '-serial', 'stdio']
    with (w/'sol.log').open('wb') as log, (w/'sol-qemu.log').open('wb') as hata:
        p = subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=log, stderr=hata)
        try:
            with (w/'sol.log').open('rb') as cikti:
                bag = SeriAkis(p, cikti)
                bag.bekle(HAZIR)

                def gonder(veri, beklenen):
                    bag.gonder(veri)
                    r = bag.bekle(HAZIR, 12)
                    assert beklenen in r and b'HATA ' not in r, r[-300:]
                    return r

                gonder(b'echo XY\x08\x7fiki\r', b'\niki\n')
                gonder(b'echo sil\x15echo kalan\r', b'\nkalan\n')
                assert b'\nsil\n' not in gonder(b'echo sil\x03', b'^C')
                gonder(b'\x1b[A\r', b'\nkalan\n')
                gonder(b'echo yeni\x1b[A\x1b[B\r', b'\nyeni\n')
                gonder(b'echo ac\x1b[Db\x1b[C!\r', b'\nabc!\n')
                r = gonder(b'ech\t sekme\r', b'\nsekme\n')
                assert b'\x1b[2K> echo\r' in r, r
                print('SOL tuşları OK', flush=True)
                son = b'KABUK_HAZIR\r\n'
                bag.gonder(b'seri crlf\r')
                assert b'SERI crlf\r\n' in bag.bekle(son)
                bag.gonder(b'cat /diskler/usb0p2/veri/uzun.txt\r')
                veri = bag.bekle(son)
                ham = veri.split(b'\r\n', 1)[1][:-len(son)]
                assert ham == uzun[:-1] + b'\r\n', (len(ham), ham[:40], ham[-40:])
                gonder(b'seri lf\r', b'SERI lf\n')
                print('SOL 65536 bayt ve CRLF OK', flush=True)

                def rapor(ad):
                    r = gonder(ad+b'\r', b'HDA_CODEC ')
                    return r.split(b'\n', 1)[1][:-len(HAZIR)]

                ses = rapor(b'ses rapor')
                assert ses.startswith(b'HDA_ADRES 0 ') and ses.endswith(b'HDA_SEVIYE 60\n'), ses
                assert b'HDA_CIKIS 3 2\nHDA_PIN 3 EAPD yok\n' in ses, ses
                tam = rapor(b'donanim rapor')
                assert ses in tam and b'PCI_BAR ' in tam
        finally:
            p.terminate()
            p.wait(timeout=10)
            p.stdin.close()
    fat = Fat(disk.read())
    assert fat.get('/donanim.txt') == tam, 'seri rapor FAT kopyasından farklı'
    fat.verify_info()
    print('SOL raporlar', len(ses), len(tam), flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='sol65-') as tmp:
        w = Path(tmp)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        seri_dene(w)
