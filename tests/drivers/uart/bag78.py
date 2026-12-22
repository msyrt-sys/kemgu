"""I219 ile ortak e1000e taşıyıcı yolunu QMP ve geri döngü yankısıyla sına."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import socket
import struct
from tempfile import TemporaryDirectory
from time import monotonic

import shutil
if __name__ == '__main__' and not (shutil.which('qemu-system-x86_64') and Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists()):   # CI koşucusunda yok; öbür QEMU kâhinleriyle aynı bildirim
    print('ATLANDI (QEMU veya OVMF yok): bag78')
    raise SystemExit(0)

from dalga75 import Bellek, derle
from dalga36_pty_qemu import uefi_komutu, usb_hazirla
from masa_soket import oturum
from masa_dayanim import olc
from surec_kahin import fiziksel_cerceve_haritasi
from bekle import bekle


def say(m, adres, boy=8):
    return int.from_bytes(m.oku(adres, boy), 'little')


def tampon(m):
    # ag_l3_kur, dört ARP bekleme yuvasının ikinci sözcüğü çerçeve boyudur.
    adres, n, _, boy = struct.unpack('<QiiI', m.oku(m.sayi('ag_l3_alan')+352, 20))
    assert (n, boy) == (16, 8)
    return sum(v != 0 for v in struct.unpack('<16Q', m.oku(adres, n*boy))[1::4])


def dolu_yuva(m):
    # sekiz temel TCP yuvası, k+576 kullanım işareti (ag_tcp_adim).
    a = m.sayi('ag_tcp_alan')
    ek = m.sayi('ag_tcp_ek_alan')
    assert a and not ek, (a, ek)
    yuvalar = [a+i*1052672 for i in range(8)]
    return sum(say(m, k+576, 4) != 0 for k in yuvalar)


def anlik(m):
    o = olc(m)
    _, bos = fiziksel_cerceve_haritasi(m.oku, m.sayi('uefi_surec_ayirici'))
    dolu = dolu_yuva(m)
    assert o.tcp_acik == dolu == m.sayi('ag_bekleyen', 4) == tampon(m) == 0
    return dolu, tampon(m), bos, o.cekirdek_heap, o.kullanici_heap


def olcum(m):
    # İstem, komutun geçici bölgesi bırakılmadan önce seri hatta çıkabiliyor.
    # Farklı konuk tıklarında iki aynı boşta örnek iste. Başlangıç değeri
    # burada bilinmez. Kalıcı bir artış dışarıdaki eşitlikte yine kırmızıdır.
    once = None

    def ornek():
        nonlocal once
        tik = m.sayi('kem_tik')
        if once and tik < once[0]+2:
            return None
        tur = m.sayi('kabuk_canli')
        durum = (tur, anlik(m))
        if once and durum == once[1]:
            return durum[1]
        once = (tik, durum)
        return None

    return bekle('kabuk boşta iki aynı örnek', ornek, sure=5)


def kopar(s, m, port, i):
    q = m.q
    kira = m.sayi('ag_l5')
    xid = say(m, kira+8)
    hata = m.sayi('ag_tcp_rst')
    with socket.create_connection(('127.0.0.1', port), timeout=10) as c:
        veri = f'tur{i:04d}'.encode()
        c.sendall(veri)
        alinan = bytearray()
        while len(alinan) < len(veri):
            parca = c.recv(len(veri)-len(alinan))
            assert parca, (i, alinan)
            alinan.extend(parca)
        assert alinan == veri
        assert m.sayi('ag_tcp_etkin', 4) == dolu_yuva(m) == 1
        # Yalıtılmış SLiRP ağında atanmamış bir adres. ARP cevabı
        # gelmediği için gönderim kuyrukta kalır, UDP dışarı çıkmaz.
        s.gonder(b'ag ntp 10.0.2.99\r')
        bekle('ARP bekliyor', lambda: m.sayi('ag_bekleyen', 4) == 1, aralik=.005)
        assert tampon(m) == 1
        q.call('set_link', {'name':'nic', 'up':False})
        bekle('kira silindi', lambda: say(m, kira, 4) == 0, sure=5)
        assert say(m, kira+16) == 0
        bekle('dış TCP kapandı', lambda: m.sayi('ag_tcp_etkin', 4) == 0, sure=5)
        bekle('TCP hata sayacı', lambda: m.sayi('ag_tcp_rst') == hata+1, sure=5)
        assert m.sayi('ag_bekleyen', 4) == tampon(m) == 0
    q.call('set_link', {'name':'nic', 'up':True})
    bekle('yeni kira', lambda: say(m, kira, 4) == 3, sure=25)
    assert say(m, kira+8) != xid and say(m, kira+16) == int.from_bytes(socket.inet_aton('10.0.2.15'), 'big')
    v = s.bekle(sure=15)
    assert b'HATA NTP zaman asimi veya RTC hatasi' in v, v[-200:]


def deney(w, c, adet=50):
    bas = monotonic()
    w.mkdir(parents=True)
    derle(w, c)
    disk = usb_hazirla(w, {})[0].disk
    cmd = uefi_komutu(w, '512M')+['-no-reboot', '-drive', f'file={disk},if=none,id=d0,format=raw',
           '-device', 'ide-hd,drive=d0,bus=ide.0,bootindex=1', '-device', 'qemu-xhci,id=x',
           '-device', 'usb-kbd,bus=x.0', '-netdev', 'user,id=lan,restrict=on,hostfwd=tcp:127.0.0.1:0-:9001',
           '-device', 'e1000e,id=nic,netdev=lan']
    with oturum(w, cmd, False) as (q, s):
        m = Bellek(w, q)
        ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port, = re.findall(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9001\b', ag)
        q.call('cont')
        v = s.bekle(sure=80)
        assert v.count(b'KEMGU EFI GIRIS') == 1 and m.sayi('ag_model', 4) == 2, v[-250:]
        assert b'DHCP 3 ip 10.0.2.15 ' in s.komut('ag durum')
        assert b'TCP dinle 9001' in s.komut('ag tcp dinle')
        kopar(s, m, int(port), 0)
        ilk = olcum(m)
        print(c, 'ısınma', ilk, flush=True)
        for i in range(1, adet+1):
            kopar(s, m, int(port), i)
            if i % 10 == 0 or i == adet:
                son = olcum(m)
                print(c, i, son, round(monotonic()-bas, 2), flush=True)
                assert son == ilk, (i, ilk, son)
        assert b'AG DURUM bagli' in s.komut('ag durum')
        print('E1000E KOPMA OK', c, adet, flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='bag78-') as td, ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(deney, Path(td).resolve()/c, c) for c in ('kemgu','codegen')]
        for islem in isler:
            islem.result()
