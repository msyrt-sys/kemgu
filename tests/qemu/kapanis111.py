"""G244 ve G246. Gerçek seri hat ve yalnız yerel QEMU kullanıcı ağı."""
import argparse
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from ag104 import CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, derle, imajlar, kabuk_ac, seri_komut
from arm_kabuk_parite import ISTEM
from hizmet111 import baglan
from http111 import VERI, iste, kesitler, yanit


def kisa(q, n):
    # Açık bir akış korunurken kapananların yuvaları yeniden kullanılabilmeli.
    with baglan(q, 8080) as kalici:
        iste(kalici)
        yanit(kalici, False)
        for i in range(n):
            try:
                with baglan(q, 8080) as c:
                    c.sendall(b'GET /A.BIN HTTP/1.1\r\nHost: a\r\nConnection: close\r\n\r\n')
                    yanit(c)
            except (OSError, AssertionError) as hata:
                raise AssertionError(f'{i+1}. kısa bağlantı, bir kalıcı açık') from hata
        iste(kalici)
        yanit(kalici, False)


def tel_denetle(tel, n):
    paketler = kesitler(tel)
    rst = [p for p in paketler if p[2] & 4]
    assert not rst, rst[:5]
    assert sum(k and bool(b & 2) for _, k, b, *_ in paketler) == n+1
    assert sum(k and bool(b & 1) for _, k, b, *_ in paketler) >= n
    print(f'G244 {n} kısa, 1 kalıcı, {len(paketler)} kesit, 0 RST', flush=True)


def x86_yaz(s, ham):
    for i, b in enumerate(ham, 1):
        s.gonder(bytes([b]))
        s.bekle(b'> '+ham[:i], 5)


def kes(s, arm):
    istem = ISTEM if arm else b'KABUK_HAZIR\n'
    yaz = s.yaz if arm else s.gonder
    komut = s.komut if arm else lambda metin: seri_komut(s, metin)

    def sonuc():
        v = komut('sonuc')
        assert b'130' in v.splitlines(), v

    if arm:
        yaz(b'echo cop')
        s.bekle(b'echo cop')
    else:
        x86_yaz(s, b'echo cop')
    yaz(b'\x03')
    s.bekle(b'^C\n'+istem)
    sonuc()
    assert b'temiz' in komut('echo temiz').splitlines()
    print('G246 satır iptali ve sonuç 130', flush=True)

    v = komut('baslat kesme111 sessiz &')
    pid = re.search(rb'pid=(\d+)', v)
    assert pid, v
    no = pid[1].decode()
    satir = ('bekle '+no).encode()
    if arm:
        yaz(satir+b'\n')
        s.bekle(satir+b'\n')
    else:
        x86_yaz(s, satir)
        yaz(b'\r')
        s.bekle(b'\n', 5)
    yaz(b'\x03')
    s.bekle(b'^C\n'+istem, sure=8)
    sonuc()
    # Beklemeyi kesmek arka plandaki işi öldürmez.
    assert re.search(rb'^'+pid[1]+rb' ', komut('ps'), re.M)
    komut('sonlandir '+no)
    v = komut('bekle '+no)
    assert b'SONLANDIRILDI' in v, v
    print('G246 bekle kesildi, sonuç 130, arka plan işi sürdü ve toplandı', flush=True)


def kos(w, arm, n, kip):
    tel = w/'tcp.pcap'
    cihaz = 'virtio-net-device' if arm else 'e1000'
    ag = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080',
          '-device', cihaz+',netdev=n0', '-object', f'filter-dump,id=f,netdev=n0,file={tel}')
    dosya = {}
    for ad in (['sunucu', 'kesme111'] if not kip else [kip]):
        elf = w/(ad+'.elf')
        kaynak = 'tests/qemu' if ad == 'kesme111' else 'test/kullanici'
        derle('build/codegen', Path(kaynak)/(ad+'.kem'), elf, arm=arm)
        dosya[elf.name] = elf.read_bytes()

    if arm:
        img = Path('build/kem_os.img').resolve()
        with kabuk_ac(w/'vm', img, dosyalar={'bin': dosya, 'veri': {'A.BIN': VERI}},
                      ag=ag, ek=('-no-reboot',)) as (s, q, _):
            if kip != 'sunucu':
                kes(s, True)
            if kip != 'kesme111':
                s.yaz(b'baslat sunucu http /ev/veri\n')
                s.bekle(b'HTTP dinliyor 8080\n')
                kisa(q, n)
            q.call('quit')
    else:
        cekirdek_derle(w, 'build/codegen', CEKIRDEK)
        usb, nvme, sata = imajlar(w, {**dosya, 'A.BIN': VERI})
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, ag_aygitlari=ag) as (q, p, ser):
            SurecConsole(w, q, p, ser)
            with ser.open('rb') as f:
                f.seek(0, 2)
                s = SeriAkis(p, f)
                assert b'DHCP OK' in seri_komut(s, 'ag dhcp')
                seri_komut(s, 'cd /diskler/usb0p2/bin')
                if kip != 'sunucu':
                    kes(s, False)
                if kip != 'kesme111':
                    x86_yaz(s, b'sunucu http /diskler/usb0p2/bin')
                    s.gonder(b'\r')
                    s.bekle(b'HTTP dinliyor 8080\n', 20)
                    kisa(q, n)
                q.call('quit')
    if kip != 'kesme111':
        tel_denetle(tel, n)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=['aarch64', 'x86_64'])
    ap.add_argument('--adet', type=int, default=500)
    ap.add_argument('--yalniz', choices=['sunucu', 'kesme111'])
    a = ap.parse_args()
    with TemporaryDirectory(dir='build', prefix='kpn111-') as td:
        kos(Path(td).resolve(), a.mimari == 'aarch64', a.adet, a.yalniz)
