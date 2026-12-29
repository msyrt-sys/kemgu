"""İmzalı PXE sistemi, yalnız seri konsol, e1000e ve iki yazma sayacı."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from time import monotonic

from bekle import bekle
from dalga76 import hazirla, gpt, DATA, ESP, oku, ram_paketi, pxe, gop_kipi, oturum
from yuk import masa107
from gorunum139 import pencere
from yuk.pxe107 import hazirla as sistem
from yuk.uzun107 import baslat, durdur, komut, istek, kos, karar, yuk


def yazma(q):
    kayit = {a['device']: a['stats'] for a in q.call('query-blockstats')}
    for ad in ('n', 'u'):
        r = kayit[ad]
        assert r['rd_operations'] > 0 and not any(r.get(k, 0) for k in (
            'wr_operations', 'wr_bytes', 'failed_wr_operations', 'invalid_wr_operations',
            'unmap_operations', 'wr_merged')), (ad, r)
        print(ad, 'okuma', r['rd_operations'], 'yazma', r['wr_operations'])


@contextmanager
def konuk(w, c='codegen', *, kip=(1280, 800), oturum_ac=oturum, ekle=None):
    hazirla(w, c)
    d = w/'pxe'
    d.mkdir()
    sistem(d/'rd', w/'masa.elf', 'build/'+c)
    if ekle is not None:
        ekle(d/'rd')
    for ad in ('KEMGU.EFI', 'KEMGU.KGU'):
        shutil.copyfile(w/ad, d/ad)
    rd = d/'KEMGU.RD'
    rd.write_bytes(ram_paketi(d/'rd', w/'test.key', 3))
    bos, veri = d/'bos.fat', d/'veri.fat'
    bos.write_bytes(oku(w/'bos-rd'))
    veri.write_bytes(oku(d/'rd'))
    gpt(d/'usb.img', [(bos, 0, ESP), (veri, 0, DATA)])
    gpt(d/'nvme.img', [(bos, 0, DATA)])
    cmd = pxe(d, d)+['-no-reboot',
        '-drive', f'if=none,file={d}/nvme.img,format=raw,id=n',
        '-device', 'nvme,drive=n,serial=K107',
        '-drive', f'if=none,file={d}/usb.img,format=raw,id=u',
        '-device', 'usb-storage,bus=x.0,drive=u,bootindex=2']
    cmd[cmd.index('q35')] = 'q35,i8042=off'
    cmd[cmd.index('-netdev')+1] += ',hostfwd=tcp:127.0.0.1:0-:8080'
    cmd[cmd.index('-device')+1] = 'e1000e,netdev=lan,bootindex=1'
    cmd[cmd.index('-vga')+1] = 'std'
    gop_kipi(d/'vars.fd', kip)
    with oturum_ac(d, cmd, True) as (q, s):
        t = monotonic()
        q.call('cont')
        v = s.bekle(sure=150)
        print('KEMGU.RD', rd.stat().st_size, 'bayt, kabuk', round(monotonic()-t, 3), 'sn')
        assert v.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in v
        assert b'RAMDISK kok /ev salt okunur' in v and b'DISK RAM' in v, v[-500:]
        for disk in (b'DISK usb0', b'DISK nvme0'):
            assert disk in v
        bilgi = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+\S+\s+8080', bilgi)[1])
        komut(s, 'ag', b'NIC e1000e')
        komut(s, 'ag dhcp', b'DHCP OK')
        bekle('DHCP', lambda: komut(s, 'ag durum'),
              lambda r: b'DHCP 3 ip 10.0.2.15 ' in r and b'AG DURUM bagli' in r)
        yield s, ('127.0.0.1', port)
        yazma(q)


def sizinti(kayit):
    bozuk = [dict(r, heap=r['heap']+1024*(r['tur']//10)) for r in kayit]
    sonuc = karar(bozuk, len(bozuk))
    assert 'heap' in sonuc['sorun'], sonuc
    print('Yapay 1 KiB/iş', sonuc['durum'], sonuc['egilim']['heap'])


def salt_okunur(s, satir):
    v = s.komut(satir)
    assert b'\nHATA ' in v and b'salt okunur' in v, (satir, v[-170:])


def hizmet(s, adres):
    komut(s, 'diskler', b'/mnt/agram salt okunur')
    komut(s, 'ls /ev/bin', b'SUNUCU.ELF')
    for satir in ('yaz /ev/deneme.txt x', 'sil /bin/sunucu.elf', 'bagla yaz /mnt/agram',
                  'yaz /mnt/agram/deneme.txt x'):
        salt_okunur(s, satir)
    for satir, n in (('/diskler/usb0p2/BIN/sunucu.elf http /ram &', 1),
                     ('sunucu http /ram &', 200), ('calistir /ev/ayarlar/http.ks', 1)):
        pid = baslat(s, satir)
        print(satir, 'pid', pid)
        for i in range(n):
            # 32 kayıtlı TCP tablosunda son FIN sonrasında TIME_WAIT sürer.
            # Hiçbir isteği yeniden denemeden her 25 bağlantıda iadeyi gözle.
            if i and i % 25 == 0:
                bekle('TCP iadesi', lambda: komut(s, 'ag tcp liste'),
                      lambda v: b'TCP baglanti yok' in v, aralik=.2)
            try:
                istek(adres)
            except Exception:
                print('İstek', i+1, s.komut('ps -kaynak')[-450:], s.komut('sistem durum')[-290:])
                raise
        durdur(s, pid)
        print(n, 'yanıt birebir, port iade edildi')
    yuk(s, 1)
    sizinti([dict(tur=i, sn=i*60, ms=i*60000, heap=1024, cerceve=11, fd=1, soket=1)
             for i in range(1, 61)])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dakika', type=int)
    p.add_argument('--girdi', choices=['seri'], default='seri')
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='p107-') as td:
        with konuk(Path(td).resolve()/'w') as (s, adres):
            if a.dakika:
                sizinti(kos(s, adres, a.dakika))
            else:
                hizmet(s, adres)
                if a.girdi == 'seri':
                    # Seri protokol aynı, bu GOP kipinin iki pencere alanını ver.
                    from unittest.mock import patch
                    with patch.multiple(masa107, ILK=pencere(1280, 800), IKI=pencere(1280, 800, 2)):
                        masa107.oturum(s, 2)
    print('PXE107 OK')
