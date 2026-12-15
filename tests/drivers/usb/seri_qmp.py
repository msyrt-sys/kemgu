"""Gerçek QEMU usb-serial FTDI ile iki yönlü seri aktarım."""
from pathlib import Path
import socket
import sys

from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w):
    yol = w / 'usb-seri.sock'
    usb, nvme, sata = imajlar(w, {})
    aygitlar = ('-nic', 'none',
                '-chardev', f'socket,id=ch-seri,path={yol},server=on,wait=off',
                '-device', 'usb-serial,id=seri,bus=x.0,port=4,chardev=ch-seri,always-plugged=on')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=aygitlar) as (q, p, seri):
        with socket.socket(socket.AF_UNIX) as es:
            es.settimeout(6)
            es.connect(str(yol))
            c = SurecConsole(w, q, p, seri)
            tampon = es.makefile('rb')
            baslangic = []
            while True:
                try:
                    satir = tampon.readline()
                except TimeoutError as e:
                    raise AssertionError(('Açılış sonu gelmedi',sum(map(len,baslangic)),baslangic[-12:])) from e
                assert satir, baslangic
                baslangic.append(satir)
                if satir == b'USB SERI GUNLUK HAZIR\n':
                    break
            assert b'ACILIS_TSC devir 0\n' in baslangic
            assert b'ACILIS_BOLUMU /diskler/usb0p1\n' in baslangic
            tampon.close()
            assert 'ch-seri' in {r['label'] for r in q.call('query-chardev')}
            c.run('seri', b'USB SERI FTDI\n')
            c.run('seri x', b'HATA seri [oku | yaz <metin>]\n')
            c.run('seri oku', b'HATA USB seri okuma zaman asimi\n')
            for komut, giris in [('seri yaz Merhaba seri', b'konak yaniti'),
                                 ('seri yaz ikinci yazma', 'ikinci çerçeve'.encode())]:
                c.run(komut)
                cikis = komut.removeprefix('seri yaz ')
                veri = bytearray()
                while len(veri) < len(cikis):
                    alinan = es.recv(256)
                    assert alinan
                    veri.extend(alinan)
                assert veri == cikis.encode(), veri
                es.sendall(giris)
                c.run('seri oku', giris+b'\n')
        c.shutdown()
    print('USB seri QEMU FTDI: iki yön, UTF-8, boş okuma ve hatalı komut geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
