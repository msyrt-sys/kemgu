"""İki gerçek çekirdek. Konak yalnız disk girdisini üretir ve sonucu okur."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import socket
import sys
import threading

from qemu66 import (arm, x86, kabuk, HAZIR, calisma_dizini, cekirdek_derle, CEKIRDEK, derle,
                    usb_hazirla)
from defter_uret import uret
from tel import dogrula
from surec_imaj import dosyali_fat
from dalga12_imaj import DATA, gpt
from dalga12_fat import Fat


def iki(w, imaj):
    uret(w / 'anahtar', 4)
    psk = os.urandom(48)
    veri = bytes((i * 37 + i // 101) % 256 for i in range(1048576))
    ters = veri[::-1]
    sol = {'A.kgd': (w/'anahtar/A.kgd').read_bytes(), 'hat.psk': psk}
    sag = {'B.kgd': (w/'anahtar/B.kgd').read_bytes(), 'hat.psk': psk,
           'alindi.bin': bytes(len(veri))}
    esp, disk = usb_hazirla(w, {}, dosyalar={'ornek.bin': veri, 'ters.bin': ters}, ek_dizinler={'gizli': sol})
    dosyali_fat(w/'sag.fat', {'gizli': sag})
    hedef, = gpt(w/'sag.img', [(w/'sag.fat', 0, DATA)])
    u, v = socket.socketpair()
    with u, v:
        def ag(s, model, no):
            return ['-netdev', f'socket,id=n,fd={s.fileno()}', '-device',
                    f'{model},netdev=n,mac=52:54:00:66:00:0{no}']
        x = x86(w, esp.disk, 'max') + ag(u, 'e1000', 1) + ['-object', f'filter-dump,id=tel,netdev=n,file={w}/ag.pcap']
        y = arm(imaj, hedef.disk, 'max') + ag(v, 'virtio-net-device', 2)
        with kabuk(w, 'sol', x, HAZIR, (u.fileno(),)) as g, kabuk(
                w, 'sag', y, b'kemgu> ', (v.fileno(),)) as a, ThreadPoolExecutor(1) as havuz:
            g('ag ayarla 192.0.2.1/24 192.0.2.2', 'AG AYAR OK')
            a('ag ayarla 192.0.2.2/24 192.0.2.1', 'AG AYAR OK')
            g('bagla --yazilabilir usb0p2', 'KABUK_HAZIR')
            for kip in ('otp', 'psk'):
                g('gizli sec ' + kip + ' a', 'GIZLI secildi')
                a('gizli sec ' + kip + ' b', 'GIZLI secildi')
                if kip == 'otp':
                    a('gizli kabuk dinle 6600 durum', 'GIZLI sorgu PSK gerektirir')
                isim = 'ornek.bin' if kip == 'otp' else 'ters.bin'
                mesaj = 'Merhaba' if kip == 'otp' else 'Selam'
                for ad, kaynak, n in [('gonder', mesaj, len(mesaj)), ('dosya', '/diskler/usb0p2/veri/'+isim, len(veri))]:
                    hazir = threading.Event()
                    gelecek = havuz.submit(a, 'gizli dinle 6600', f'GIZLI alindi {n}', 180, hazir)
                    assert hazir.wait(15), 'ARM dinlemeye başlamadı'
                    g(f'gizli {ad} 192.0.2.2 6600 {kaynak}', f'GIZLI gonderildi {n}', 180)
                    gelecek.result()
                    for uc in (a, g):
                        sira = 1+(n+1023)//1024
                        durum = uc('gizli durum', f'GIZLI sira ret neden {sira} 0 0')
                        if kip == 'otp':
                            kalan = 2097076 if ad == 'gonder' else 1015695
                            assert f'GIZLI kalan AB BA {kalan} 2097152'.encode() in durum
                    fat = Fat(hedef.read())
                    if ad == 'gonder':
                        assert fat.get('/GIZLI/mesaj.txt') == kaynak.encode()
                    else:
                        assert fat.get('/GIZLI/alindi.bin') == (veri if kip == 'otp' else ters)
                    print(kip, ad, 'FAT OK', n, flush=True)
            a('gizli kabuk dinle 6600 dosya', 'GIZLI izin yok')
            g('gizli kabuk 192.0.2.2 6600 durum ek', 'GIZLI izin yok')
            hazir = threading.Event()
            gelecek = havuz.submit(a, 'gizli kabuk dinle 6600 durum', 'GIZLI durum paylasildi', 45, hazir)
            assert hazir.wait(15)
            g('gizli kabuk 192.0.2.2 6600 durum', 'GIZLI es sira ret neden 1025 0 0')
            gelecek.result()
    dogrula(w/'ag.pcap', sol['A.kgd'], psk, veri)
    a = Fat(disk.read()).get('/GIZLI/A.kgd')
    b = Fat(hedef.read()).get('/GIZLI/B.kgd')
    kullanilan = 37*2 + 39 + len(veri) + 32*1024
    for k in (a, b):
        assert int.from_bytes(k[40:48], 'little') == kullanilan
        assert not any(k[512:512+kullanilan])
        assert k[512+kullanilan:] == sol['A.kgd'][512+kullanilan:]
    print('OTP imleç ve silme OK', kullanilan, flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='iki66-') as tmp:
        w = Path(tmp)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        imaj = derle(w / 'arm', Path(sys.argv[1]), Path('build/kem_os_comb.kem'))
        iki(w, imaj)
