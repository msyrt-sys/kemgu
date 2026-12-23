"""İki gerçek QEMU HID aygıtı. PORTSC yalnız yerel qtest soketinden sürülür."""
from concurrent.futures import ThreadPoolExecutor
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import os
import shutil
import socket
import struct

if __name__ == '__main__' and (os.name == 'nt' or not find_spec('PIL')
        or not shutil.which('qemu-system-x86_64')
        or not all(Path('/usr/share/OVMF/OVMF_'+k+'_4M.fd').exists() for k in ('CODE', 'VARS'))):
    print('ATLANDI (QEMU, OVMF, PIL veya POSIX yok): USB')
    raise SystemExit(0)

from dalga58_pxe import derle, uefi_komutu
from masa_soket import oturum
from masa_dayanim import Bellek, canli
from bekle import bekle


def aski(q, f):
    def komut(s):
        f.write((s+'\n').encode())
        r = f.readline().split()
        assert r and r[0] == b'OK', (s, r)
        if len(r) == 2:
            return int(r[1], 0)

    bar = next(a['regions'][0]['address'] for a in q.call('query-pci')[0]['devices']
               if a.get('qdev_id') == 'x')
    q.call('stop')
    try:
        op = bar+(komut(f'readl {bar}') & 255)
        portlar = {}
        for i in range(komut(f'readl {bar+4}') >> 24):
            adres = op+1024+i*16
            v = komut(f'readl {adres}')
            if v & 1:
                assert v & 0x1e3 == 3
                portlar[adres] = v
        assert len(portlar) == 2
        # PP ve PIC korunsun, W1C bitleri yazılmasın. LWS ile U3, ardından U0.
        for pls in (3, 0):
            for adres, v in portlar.items():
                komut(f'writel {adres} {(v & 0xe00) | 65536 | (pls << 5)}')
            for adres in portlar:
                assert komut(f'readl {adres}') & 0x1e3 == 3 | (pls << 5)
    finally:
        q.call('cont')


def taban(m):
    m.q.call('stop')
    try:
        return m.sayi('kem_tahliye_sayisi'), canli(m, m.adres)
    finally:
        m.q.call('cont')


def durgun(m):
    ornekler = []

    def oku():
        ornekler.append(taban(m))
        return ornekler[-3:]

    return bekle('Kabuk boşta', oku, lambda a: len(a) == 3 and len(set(a)) == 1,
                 aralik=.025, sure=5)[-1]


def tur(m, f, i):
    def durum():
        return tuple(struct.unpack('<i', m.oku(m.adres[x], 4))[0]
                     for x in ('kl_hid_indeksi', 'bh_fare_indeks'))

    def kayit():
        return struct.unpack('<16Q', m.oku(m.sayi('bh_kayitlar'), 128))

    def tus(bas):
        return dict(type='key', data={'down': bas, 'key': {'type': 'qcode', 'data': 'backspace'}})

    q = m.q
    assert durum() == (-1, -1) and not any(kayit())
    for port, ay in enumerate(('usb-kbd', 'usb-mouse'), 1):
        q.call('device_add', {'driver': ay, 'id': ay+str(i), 'bus': 'x.0', 'port': str(port)})
    indeks = bekle('HID seçimi', durum, lambda v: min(v) >= 0)
    r = bekle('İki bekleyen TRB', kayit, lambda a: a[0] == a[8] == 1)
    assert r[2] >> 24 != r[10] >> 24 and r[1] != r[9] and r[4] != r[12]
    aski(q, f)
    once = m.sayi('kl_rapor_sayisi')
    dongu = m.oku(r[9]+12, 1)[0] & 1
    q.call('input-send-event', {'events': [tus(True), {'type': 'rel', 'data': {'axis': 'x', 'value': 7}}]})
    bekle('Geri sil basılı', lambda: m.sayi('kt_kod', 4), lambda v: v == 14)
    assert m.sayi('kl_rapor_sayisi') > once
    bekle('Fare yeniden kuruldu', lambda: m.oku(r[9]+12, 1)[0] & 1, lambda v: v != dongu)
    assert m.oku(r[12], 3) == bytes([0, 7, 0])
    for ay in ('usb-kbd', 'usb-mouse'):
        q.call('device_del', {'id': ay+str(i)})
    bekle('HID ayrıldı', durum, lambda v: v == (-1, -1))
    bekle('Tuş ve halkalar temiz', lambda: (m.sayi('kt_kod', 4), *kayit()), lambda v: not any(v), sure=3)
    q.call('input-send-event', {'events': [tus(False)]})
    return sorted(indeks), sorted((r[2] >> 24, r[10] >> 24)), sorted((r[1], r[9]))


def dene(w, c, n):
    w.mkdir(exist_ok=True)
    derle(w, c)
    cmd = uefi_komutu(w, '512M')+['-no-reboot', '-nic', 'none',
           '-qtest', f'unix:{w}/qt,server=on,wait=off', '-qtest-log', str(w/'qt.log'),
           '-drive', f'if=none,file=fat:rw:{w}/esp,format=raw,id=boot',
           '-device', 'virtio-blk-pci,drive=boot,bootindex=1', '-device', 'qemu-xhci,id=x']
    cmd[cmd.index('-vga')+1] = 'std'
    with oturum(w, cmd, True) as (q, s), socket.socket(socket.AF_UNIX) as sk:
        sk.settimeout(10)
        sk.connect(str(w/'qt'))
        m = Bellek(w, q)
        q.call('cont')
        s.bekle()
        with sk.makefile('rwb', buffering=0) as f:
            # İlk tahliyeden sonra geçici alanlar aynı evrede karşılaştırılır.
            kaynak = tur(m, f, 0)
            for i in range(1, 20):
                sonuc = tur(m, f, i)
                assert sonuc == kaynak, (i, sonuc, kaynak)
                if m.sayi('kem_tahliye_sayisi'):
                    break
            ilk = durgun(m)
            assert ilk[0] > 0
            for j in range(i+1, i+1+n):
                sonuc = tur(m, f, j)
                assert sonuc == kaynak, (j, sonuc, kaynak)
            son = durgun(m)
            assert son[1] == ilk[1] and son[0] > ilk[0], (ilk, son)
            print('USB OK', c, n, 'U3/U0, klavye + fare, bellek', ilk, son, kaynak, flush=True)


if __name__ == '__main__':
    t = monotonic()
    with TemporaryDirectory(dir='build', prefix='hid80-') as d, ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(dene, Path(d).resolve()/c, c, 100) for c in ('codegen', 'kemgu')]
        for islem in isler:
            islem.result()
    print('USB SURE', round(monotonic()-t, 2))
