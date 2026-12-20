"""KEMGU yer istasyonu için gerçek COM2 hattı."""
from contextlib import contextmanager
import subprocess
from kahin import bekle, qmp_baglan
from qemu66 import HAZIR, usb_hazirla, x86


@contextmanager
def istasyon(w, dosyalar):
    esp, disk = usb_hazirla(w, {}, ek_dizinler={'gizli': dosyalar})
    komut = x86(w, esp.disk, 'max') + ['-nic', 'none', '-no-reboot',
        '-serial', f'unix:{w}/yer,server=on,wait=on',
        '-serial', f'unix:{w}/hat,server=on,wait=off']
    with (w/'yer.log').open('wb') as log, (w/'yer.err').open('wb') as hata:
        p = subprocess.Popen(komut, stdout=hata, stderr=hata)
        try:
            with qmp_baglan(w/'yer', p) as c:
                bekle(c, log, HAZIR, 90)
                with qmp_baglan(w/'hat', p) as r:
                    r.settimeout(15)
                    c.sendall(b'bagla --yazilabilir usb0p2\r')
                    bekle(c, log, HAZIR, 15)
                    c.sendall(b'mavlink komut 511 30\r')
                    assert b'mavlink kopru <ucus>' in bekle(c, log, HAZIR, 10)
                    yield c, r, log, disk
        finally:
            p.terminate()
            p.wait(timeout=10)


def komut(w):
    import os
    import struct
    import time
    from kahin import oku, oturum, kg, sar, paket, hkdf, ChaCha20Poly1305

    psk, k = os.urandom(48), os.urandom(32)
    with istasyon(w, {'hat.psk': psk, 'mav.key': k}) as (c, r, log, disk):
        c.sendall(b'mavlink komut 512 30\r')
        bekle(c, log, b'MAV UART HAZIR', 12)
        selam = oku(r)
        assert selam[:20] == b'MV1\0'+psk[:16]
        son = os.urandom(32)
        r.sendall(sar(b'MV1\1'+psk[:16]+son))
        kok = oturum(psk, selam[20:], son)
        assert oku(r) == kg(psk, kok, 0, 1, 0, b'MVCAN')
        r.sendall(sar(kg(psk, kok, 1, 1, 0, b'MVCAN')))
        t = oku(r)
        kk = hkdf(kok, b'KG1-DATA'+bytes(5))
        b = ChaCha20Poly1305(kk).decrypt(struct.pack('<IQ', 0, 1), t[40:], t[:40])
        an = int.from_bytes(b[-12:-6], 'little')
        assert abs(time.time()-1420070400-an/100000) < 60
        y = struct.pack('<7fHBBB', 30, 0, 0, 0, 0, 0, 0, 512, 1, 1, 0)
        assert b == paket(76, y, 0, 255, 190, k, an)
        assert t == kg(psk, kok, 0, 3, 1, b)
        r.sendall(sar(kg(psk, kok, 1, 2, 1, paket(77, struct.pack('<HB', 512, 0)))))
        assert b'COMMAND_ACK 512 0 1 1' in bekle(c, log, HAZIR, 15)
        print('COM2 imzalı REQUEST_MESSAGE ve yanıt OK', flush=True)


if __name__ == '__main__':
    import sys
    from pathlib import Path
    from qemu66 import calisma_dizini, cekirdek_derle, CEKIRDEK
    with calisma_dizini('yer69-') as dizin:
        w = Path(dizin)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        komut(w)
