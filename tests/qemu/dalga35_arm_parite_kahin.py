"""ARM seri kabuğunu ZIP, ext2, GNU find ve yerel DNS/TCP ile doğrular."""
import argparse
from pathlib import Path
import socketserver
import subprocess
import threading
from zipfile import ZIP_DEFLATED

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, FAT_LEN, gpt
from dalga12_kahin import fsck
from dalga35_bag_kahin import LINUX, UZUN, VERI
from dalga35_bul_kahin import BUL, DOSYALAR
from dalga35_dns_kahin import CACHE, EKSIK, YOK, DnsSunucu, ek_kayitlar
from dalga35_zip_kahin import KAYNAKLAR, TEKRAR, UYELER, girdi_zip, sikisan_zip, yazilan_zip
from ext2_meta_kahin import debugfs
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


def zip_dene(c):
    c.komut('zip /ev/yerel.zip /ev/veri/tek.txt /ev/veri/bos.bin', b'')
    c.komut('zip /ev/yanlis.tar /ev/veri/tek.txt', b'HATA zip <arsiv.zip> <kaynak> ...\n')
    c.komut('mkdir /ev/acilan', b'')
    c.komut('cd /ev/acilan', b'')
    c.komut('unzip /ev/veri/crc.zip', b'HATA ZIP CRC32\n')
    c.komut('cat sakli.txt', b'HATA bulunamadi\n')
    c.komut('unzip /ev/veri/girdi.zip', b'')
    c.komut('unzip /ev/yerel.zip', b'')
    sikisan_zip(c.komut)


def bul_dene(c, agac):
    for satir, secenekler in BUL:
        bulunan = subprocess.check_output(['find', '.', *secenekler], cwd=agac)
        beklenen = sorted(b'/mnt/agac' + yol[1:] for yol in bulunan.splitlines())
        cikti = c.komut(satir)
        assert sorted(cikti.splitlines()) == beklenen, (satir, cikti, beklenen)
    c.komut('bul /mnt/agac -tur x', b'HATA bul -tur f|d\n')
    c.komut('bul /mnt/agac -ad', b'HATA bul suzgec degeri eksik\n')


def bag_dene(c):
    c.komut('cd /mnt/agac', b'')
    c.komut('bag -s alt/veri.txt kisa', b'')
    c.komut('okubag kisa', b'alt/veri.txt\n')
    c.komut('cat kisa', VERI)
    c.komut(f'bag -s {UZUN} uzun', b'')
    c.komut('okubag uzun', UZUN.encode() + b'\n')
    c.komut('cat uzun', VERI)
    c.komut('bag -s ikinci birinci', b'')
    c.komut('bag -s birinci ikinci', b'')
    c.komut('cat birinci', b'HATA ELOOP\n')
    c.komut('okubag alt/veri.txt', b'HATA sembolik bag degil\n')


def dns_dene(c, sunucu):
    c.komut('ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK\n')
    c.komut('ag dns tcp 224.0.0.1', b'HATA ag dns tcp <IPv4|kapat>\n')
    c.komut('ag dns tcp 10.0.2.100', b'DNS TCP 10.0.2.100\n')
    c.komut('cozumle Cache.TEST.', b'DNS 192.0.2.17\n')
    c.komut('cozumle cache.test', b'DNS 192.0.2.17\n')
    assert sunucu.sorgular == [CACHE], sunucu.sorgular
    assert c.komut('ag dns').startswith(b'DNS ONBELLEK 192.0.2.17 ')
    bekle('DNS TTL', lambda: c.komut('ag dns'), lambda b: b == b'DNS ONBELLEK BOS\n',
          sure=8, aralik=0.1, surec=c.surec)
    for _ in range(2):
        c.komut('cozumle cache.test', b'DNS 192.0.2.19\n')
    c.komut('cozumle yok.test', b'HATA DNS kaydi bulunamadi\n')
    c.komut('cozumle eksik.test', b'HATA DNS TCP eksik yanit\n')
    ek_kayitlar(c.komut, sunucu)
    c.komut('ag dns tcp kapat', b'DNS TCP KAPALI\n')
    c.komut('ag dns', b'DNS ONBELLEK BOS\n')
    assert sunucu.sorgular == [CACHE, CACHE, CACHE, YOK, EKSIK], sunucu.sorgular


def is_dene(c):
    c.komut('echo is-hazir &', b'IS %1\n')
    c.komut('bekle 1', b'HATA is numarasi %N\n')
    c.komut('bekle %1', b'is-hazir\n')
    c.komut('echo $?', b'0\n')
    c.komut('bekle %1', b'HATA is bulunamadi\n')
    c.komut('cat /ev/yok.txt &', b'IS %2\n')
    c.komut('bekle %2', b'HATA bulunamadi\n')
    c.komut('echo $?', b'1\n')


def dosya_imajlari(w):
    iyi, bozuk = girdi_zip()
    esp, fat, ext = (w / ad for ad in ('esp.fat', 'veri.fat', 'ext2.img'))
    dosyali_fat(esp, {})
    dosyali_fat(fat, {'veri': {**KAYNAKLAR, **TEKRAR, 'girdi.zip': iyi, 'crc.zip': bozuk}})
    agac = w / 'agac'
    for ad, veri in {**DOSYALAR, 'alt/veri.txt': VERI}.items():
        yol = agac / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(veri)
    (agac / 'alt/bag.txt').symlink_to('buyuk.txt')
    with ext.open('wb') as f:
        f.truncate(FAT_LEN * 512)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', agac, ext], check=True)
    return esp, fat, ext, agac


def kos(w, cekirdek, kipler):
    w.mkdir()
    esp, fat, ext, agac = dosya_imajlari(w)
    disk = w / 'disk.img'
    _, veri, ext2 = gpt(disk, [(esp, 0, ESP), (fat, 0, DATA), (ext, 0, LINUX)])
    seri = w / 'seri'
    with socketserver.TCPServer(('127.0.0.1', 0), DnsSunucu) as s:
        s.sorgular = []
        s.kayitlar = []
        port = s.server_address[1]
        ag = ['-nic', 'none']
        if 'dns' in kipler:
            ag = ['-netdev', f'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.100:53-cmd:nc 127.0.0.1 {port}',
                  '-device', 'virtio-net-device,netdev=n0']
        isci = threading.Thread(target=s.serve_forever)
        isci.start()
        try:
            argv = komut(['-display', 'none', '-no-reboot', '-kernel', str(cekirdek), '-monitor', 'none',
                          *ag, '-global', 'virtio-mmio.force-legacy=false',
                          '-drive', f'file={disk},format=raw,if=none,id=d0',
                          '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio'])
            with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
                c = ArmKabuk(seri, p)
                c.bekle(ISTEM)
                if 'zip' in kipler:
                    zip_dene(c)
                if 'bul' in kipler or 'bag' in kipler:
                    c.komut('bagla ext2-rw virtio0p3 /mnt/agac', b'')
                if 'bul' in kipler:
                    bul_dene(c, agac)
                if 'bag' in kipler:
                    bag_dene(c)
                if 'dns' in kipler:
                    dns_dene(c, s)
                if 'is' in kipler:
                    is_dene(c)
                c.komut('sync', b'')
        finally:
            s.shutdown()
            isci.join()
    if 'zip' in kipler:
        bolum = Fat(veri.read())
        yazilan_zip(bolum.get('/yerel.zip'))
        yazilan_zip(bolum.get('/sikisan.zip'), TEKRAR, tur=ZIP_DEFLATED)
        for ad, beklenen in {**KAYNAKLAR, **UYELER, **TEKRAR}.items():
            assert bolum.get('/acilan/' + ad) == beklenen, ad
        fsck(w, veri, 'arm-parite35')
    if 'bag' in kipler:
        ext.write_bytes(ext2.read())
        subprocess.run(['e2fsck', '-fn', ext], check=True, capture_output=True)
        bilgi = debugfs(ext, 'stat /kisa')
        assert 'Type: symlink' in bilgi and 'Fast link dest: "alt/veri.txt"' in bilgi, bilgi
        assert subprocess.check_output(['debugfs', '-R', 'cat /uzun', ext]) == UZUN.encode()
    print(f'ARM parite OK {w.name}: {", ".join(kipler)}', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', choices=('kemgu', 'codegen'))
    p.add_argument('--cekirdek', type=Path, default=Path('build/kem_os_comb.kem'))
    p.add_argument('--kip', choices=('zip', 'bul', 'bag', 'dns', 'is'), action='append')
    a = p.parse_args()
    with calisma_dizini(prefix='arm-parite35-') as td:
        for ad in (a.derleyici,) if a.derleyici else ('kemgu', 'codegen'):
            w = Path(td)
            cekirdek = derle(w / (ad + '-derleme'), Path('build') / ad, a.cekirdek)
            kos(w / ad, cekirdek, a.kip or ('zip', 'bul', 'bag', 'dns', 'is'))
