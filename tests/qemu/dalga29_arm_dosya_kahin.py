"""ARM ext2 yazma, gzip ve USTAR çıktılarını bağımsız konak araçlarıyla denetler."""
import gzip
from io import BytesIO
from pathlib import Path
import subprocess
import tarfile
from uuid import UUID

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM, komut, qemu_ac
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from surec_imaj import dosyali_fat

LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')
VERI = 'Ağaç, İş ve dalga 29\n'.encode()


def arsiv():
    buf = BytesIO()
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as t:
        bilgi = tarfile.TarInfo('ornek.txt')
        bilgi.size = len(VERI)
        t.addfile(bilgi, BytesIO(VERI))
    return buf.getvalue()


def kos(w, cekirdek):
    w.mkdir()
    esp, veri, disk, imaj = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img', 'ext2.img'))
    dosyali_fat(esp, {})
    girdi = gzip.compress(VERI, mtime=0)
    # Yalnız CRC32 değişir, ISIZE alanı geçerli kalır.
    bozuk = girdi[:-8] + bytes((girdi[-8] ^ 1,)) + girdi[-7:]
    dosyali_fat(veri, {'veri': {'girdi.gz': girdi,
                              'girdi.tar.gz': gzip.compress(arsiv(), mtime=0),
                              'bozuk.gz': bozuk}})
    with imaj.open('wb') as f:
        f.truncate(64 * 1024 ** 2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', str(imaj)], check=True)
    _, fat, ext = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA), (imaj, 0, LINUX)])
    seri = w / 'seri'
    argv = komut(['-display', 'none', '-kernel', str(cekirdek), '-monitor', 'none',
                  '-nic', 'none', '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0',
                  '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio'])
    with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM)
        c.komut('bagla ext2-rw virtio0p3 /mnt/yaz', b'')
        c.komut('bagla ext2 virtio0p3 /mnt/ayni', b'HATA ext2 bolum zaten bagli\n')
        c.komut('mkdir /mnt/yaz/alt', b'')
        c.komut('yaz /mnt/yaz/alt/yeni.txt kalici', b'')
        c.komut('cat /mnt/yaz/alt/yeni.txt', b'kalici\n')
        c.komut('yaz /mnt/yaz/alt/gecici.txt sil', b'')
        c.komut('sil /mnt/yaz/alt/gecici.txt', b'')
        c.komut('cd /ev/veri', b'')
        c.komut('gzip_ac girdi.gz /mnt/yaz/alt/veri.txt', b'')
        c.komut('cat /mnt/yaz/alt/veri.txt', VERI)
        c.komut('gzip /mnt/yaz/alt/veri.txt cikti.gz', b'')
        c.komut('arsiv liste girdi.tar.gz', f'dosya {len(VERI)} ornek.txt\n'.encode())
        c.komut('arsiv ac girdi.tar.gz', b'')
        c.komut('arsiv olustur cikti.tar /mnt/yaz/alt/veri.txt', b'')
        c.komut('gzip_ac bozuk.gz bozuk.txt', b'HATA gzip CRC32\n')
    imaj.write_bytes(ext.read())
    fsck = subprocess.run(['e2fsck', '-fn', str(imaj)], capture_output=True, text=True)
    assert fsck.returncode == 0, fsck.stdout + fsck.stderr
    def oku(ad):
        return subprocess.check_output(['debugfs', '-R', f'cat {ad}', imaj], stderr=subprocess.DEVNULL)
    assert oku('/alt/yeni.txt') == b'kalici'
    assert oku('/alt/veri.txt') == VERI
    adlar = subprocess.check_output(['debugfs', '-R', 'ls /alt', imaj], stderr=subprocess.DEVNULL)
    assert b'gecici.txt' not in adlar
    f = Fat(fat.read())
    assert gzip.decompress(f.get('/VERI/cikti.gz')) == VERI
    assert f.get('/VERI/ornek.txt') == VERI
    assert 'bozuk.txt' not in f.get('/VERI')
    with tarfile.open(fileobj=BytesIO(f.get('/VERI/cikti.tar'))) as t:
        assert t.getnames() == ['veri.txt']
        assert t.extractfile('veri.txt').read() == VERI
    print('ARM ext2 e2fsck, gzip CRC ve USTAR baytları doğrulandı', flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='d29-arm-dosya-') as td:
        w = Path(td)
        hatalar = []
        for ad in ('kemgu', 'codegen'):
            try:
                kos(w / (ad + '-qemu'), derle(w / ad, Path('build') / ad, Path('build/kem_os_comb.kem')))
            except AssertionError as e:
                print(f'{ad} AssertionError: {e}', flush=True)
                hatalar.append(e)
        assert not hatalar, hatalar
