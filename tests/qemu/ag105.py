"""Dört ayrı dinleyicinin kuyruklarını aynı konukta birlikte doldur."""
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import shutil
import socket
import sys

from ag104 import (CEKIRDEK, cekirdek_derle, boot, imajlar, SurecConsole,
                   SeriAkis, seri_komut, kabuk_ac, derle)
from arm_kabuk_parite import ISTEM
from smp_kahin import arm_soket_bos, sayac, semboller
from bekle import bekle


def istemciler(q, say):
    bilgi = q.call('human-monitor-command', {'command-line': 'info usernet'})
    portlar = {int(p): int(h) for h, p in re.findall(
        r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+\S+\s+(910[0-3])', bilgi)}
    assert len(portlar) == 4, bilgi
    with ExitStack() as kaynak:
        akis = []
        def ac(i):
            s = kaynak.enter_context(socket.create_connection(
                ('127.0.0.1', portlar[9100+i%4]), timeout=15))
            s.sendall(bytes([65+i]))
            akis.append(s)

        for i in range(15):
            ac(i)
        for i, s in enumerate(akis):
            cevap = s.recv(1)
            assert cevap == bytes([65+i]), (i, cevap)
        # QEMU farklı soketlerin SYN paketlerini sırayla göndermek zorunda değil.
        # Son bağlantı, aynı dinleyicinin önceki üç kabulünün önüne geçmesin.
        ac(15)
        cevap = akis[-1].recv(1)
        assert cevap == b'P', ('ek kayıt', cevap)
        print('İkinci yarıda açılan dinleyici kayıt listesinde bir kez görüldü')
        print('4 dinleyici, 16 açık TCP akışı')
        assert say() == 20
        # Dört kabulden sonra süreçler ikinci baytı bekliyor. Kuyruktan
        # kimse almadığı için beş SYN en çok dört yeni kayıt açmalı.
        for _ in range(5):
            s = kaynak.enter_context(socket.create_connection(
                ('127.0.0.1', portlar[9100]), timeout=15))
            s.sendall(b'Q')
        n = bekle('Kabul kuyruğu', say, lambda n: n >= 24)
        n = max(n, say())
        assert n == 24, ('kuyruk', n)
        print('Beş istek, dört bekleyen çocuk')
        akis[0].shutdown(socket.SHUT_WR)
        for i, s in enumerate(akis[1:], 1):
            s.sendall(bytes([97+i]))
        for i, s in enumerate(akis[1:], 1):
            assert s.recv(1) == bytes([97+i]), i
        print('Bir akış yarıda kapandı, diğer 15 yanıt doğru')


def kos(w, derleyici, arm, img):
    elf = w/'ag105.elf'
    derle(derleyici, Path('tests/qemu/ag105.kem'), elf, arm=arm)
    program = {elf.name: elf.read_bytes()}
    aygit = 'virtio-net-device' if arm else 'e1000'
    yon = ''.join(f',hostfwd=tcp:127.0.0.1:0-:{p}' for p in range(9100, 9104))
    ag = ('-netdev', 'user,id=n0,restrict=on'+yon, '-device', aygit+',netdev=n0')
    if arm:
        with kabuk_ac(w/'vm', img, dosyalar={'bin': program}, ag=ag,
                      ek=('-no-reboot',)) as (c, q, _):
            c.yaz(b'baslat ag105\n')
            c.bekle(b'AG105 HAZIR\n')
            adres = sayac(q, w, semboller(img.with_suffix('.elf'))['sk_alan'])
            def say():
                return sum(bool(sayac(q, w, adres+i*1024)) for i in range(32))
            istemciler(q, say)
            # İade satırı ve kabuk istemi aynı seri okumada gelebilir.
            son = c.bekle(ISTEM)
            assert son == b'AG105 IADE\n'+ISTEM, son
            c.komut('sonuc', b'0\n')
            arm_soket_bos(q, w, semboller(img.with_suffix('.elf')), c.surec)
            assert say() == 0
    else:
        cekirdek_derle(w, derleyici, CEKIRDEK)
        usb, nvme, sata = imajlar(w, program)
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                  ag_aygitlari=ag, smp=1) as (q, p, ser):
            c = SurecConsole(w, q, p, ser)
            with ser.open('rb') as f:
                f.seek(0, 2)
                seri = SeriAkis(p, f)
                assert b'DHCP OK' in seri_komut(seri, 'ag dhcp')
                ham = b'baslat ag105'
                for i, tus in enumerate(ham, 1):
                    seri.gonder(bytes([tus]))
                    seri.bekle(b'> '+ham[:i], 5)
                seri.gonder(b'\r')
                seri.bekle(b'AG105 HAZIR\n', 20)
                adres = c.sayi('sk_alan')
                def say():
                    return sum(any(c.mem(adres+i*53248, 8)) for i in range(32))
                istemciler(q, say)
                seri.bekle(b'AG105 IADE\n', 20)
                seri.bekle(b' cikis=0]', 20)
                assert say() == 0
    print('Çocukların bıraktığı portlar yeniden bağlandı')


if __name__ == '__main__':
    for mimari in sys.argv[2:] or ('aarch64', 'x86_64'):
        if not shutil.which('qemu-system-'+mimari):
            print('ATLANDI (qemu-system-'+mimari+' yok)')
            continue
        with TemporaryDirectory(dir='build', prefix='ag105-') as tmp:
            kos(Path(tmp).resolve(), sys.argv[1], mimari == 'aarch64',
                Path('build/kem_os.img').resolve())
