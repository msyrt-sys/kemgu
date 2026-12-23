"""H5 ortak disk. KEMGU aralığı dışındaki tüm baytların kâhini konaktır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from hashlib import sha256
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import os
import shutil
import struct
import subprocess
import stat
from unittest.mock import patch
import zlib

if __name__ == '__main__' and (os.name == 'nt' or not find_spec('PIL')
        or not all(shutil.which(x) for x in ('qemu-system-x86_64', 'mkfs.fat', 'sgdisk', 'fsck.fat'))
        or not all(Path('/usr/share/OVMF/OVMF_'+k+'_4M.fd').exists() for k in ('CODE','VARS'))):
    print('ATLANDI (QEMU, OVMF, PIL, disk araçları veya POSIX yok): H5')
    raise SystemExit(0)

from kemgu_bolum import ekle
from dalga36_pty_qemu import uefi_komutu
from dalga58_pxe import derle
from masa_soket import oturum
from dalga12_fat import Fat


def konak_red(d):
    p = d/'eksik.img'
    p.write_bytes(bytes(512*40))
    bag = d/'bag'
    bag.symlink_to(p.name)
    for yol in (d, bag, p):
        try:
            ekle(yol)
        except ValueError:
            continue
        raise AssertionError(yol)
    assert p.read_bytes() == bytes(512*40)
    # Gerçek aygıta erişmeden blok dosyasının açılmadığını da kanıtla.
    with patch.object(Path, 'lstat', return_value=os.stat_result((stat.S_IFBLK,)*10)), \
            patch('os.open', side_effect=AssertionError):
        try:
            ekle(p)
        except ValueError:
            return
        raise AssertionError('blok aygıtı kabul edildi')


def imaj(d):
    p = d/'ortak.img'
    with p.open('xb') as f:
        f.truncate(48 << 20)
    subprocess.run(['sgdisk', '-o', '-n', '1:2048:+2M', '-t', '1:ef00',
                    '-n', '2:8192:+2M', '-t', '2:8300',
                    '-n', '3:16384:+2M', '-t', '3:0700', p], check=True, stdout=subprocess.DEVNULL)
    esp = d/'esp80.fat'
    subprocess.run(['mkfs.fat', '-C', '-F', '12', esp, '2048'], check=True)
    with p.open('r+b') as f:
        f.seek(2048*512)
        f.write(esp.read_bytes())
        f.seek(8192*512+1024+56)
        f.write(bytes.fromhex('53ef'))
        f.seek(16384*512+3)
        f.write(b'NTFS    ')
    once = p.read_bytes()
    l, r = ekle(p)
    assert once[34*512:l*512] == p.read_bytes()[34*512:l*512]
    assert once[(r+1)*512:-33*512] == p.read_bytes()[(r+1)*512:-33*512]
    kontrol = subprocess.check_output(['sgdisk', '-v', p], env=dict(os.environ, LC_ALL='C'))
    assert b'No problems found' in kontrol, kontrol
    once = sha256(p.read_bytes()).digest()
    try:
        ekle(p)
    except ValueError as hata:
        assert 'yineleniyor' in str(hata), hata
    else:
        raise AssertionError('ikinci KEMGU bölümü')
    assert sha256(p.read_bytes()).digest() == once
    return p, l, r


def kisitla(p, l, r, bos):
    # Son boş kümeler yerine baştakileri bırak. FAT taraması ilk dosyaya hemen yer bulur.
    with p.open('r+b') as f:
        bas = (l+1)*512
        f.seek(bas)
        b = f.read(512)
        ayr, = struct.unpack_from('<H', b, 14)
        fs, = struct.unpack_from('<I', b, 36)
        ilk = ayr+2*fs
        n = r-l-ilk
        k = 3+bos
        f.seek(bas+ayr*512)
        fat = bytearray(f.read(fs*512))
        for j in range(k, n+2):
            struct.pack_into('<I', fat, 4*j, j+1 if j<n+1 else 0x0fffffff)
        for ofs in (ayr, ayr+fs):
            f.seek(bas+ofs*512)
            f.write(fat)
        for ofs in (1, 7):
            f.seek(bas+ofs*512+488)
            f.write(struct.pack('<II', bos, 3))
        f.seek(bas+ilk*512+32)
        f.write(struct.pack('<11sB14xHI', b'DOLGU   BIN', 32, k, (n-1-bos)*512))


def korunan(p, l, r):
    with p.open('rb') as f:
        h = sha256(f.read((l+1)*512))
        f.seek((r+1)*512)
        h.update(f.read())
    return h.digest()


def fat_oku(p, l, r):
    with p.open('rb') as f:
        f.seek((l+1)*512)
        return f.read((r-l)*512)


@contextmanager
def ac(w, d, diskler):
    d.mkdir()
    cmd = uefi_komutu(d, '512M') + ['-no-reboot', '-nic', 'none',
        '-drive', f'if=none,file=fat:rw:{w}/esp,format=raw,id=boot',
        '-device', 'virtio-blk-pci,drive=boot,bootindex=1', '-device', 'qemu-xhci,id=x']
    for ad, p, aygit in diskler:
        cmd.extend(['-drive', f'if=none,id={ad},format=raw,cache=writeback,file={p}',
                    '-device', f'{aygit},drive={ad}'])
    with oturum(d, cmd, True) as (q, s):
        q.call('cont')
        bas = s.bekle()
        assert bas.count(b'KABUK_HAZIR') == 1 and b'PANIK:' not in bas, bas[-400:]
        yield q, s, bas


def ist(q, ad):
    kayit, = [b['stats'] for b in q.call('query-blockstats') if b.get('device') == ad]
    return kayit



def boz(p, l, r, neden):
    with p.open('r+b') as f:
        son = p.stat().st_size//512-1
        if neden == '4096':
            return
        if neden in ('kopya', 'imza', 'kimlik', 'sinir', 'saglama'):
            f.seek(l*512)
            h = bytearray(f.read(512))
            h[{'kopya':8, 'imza':0, 'kimlik':24, 'sinir':40, 'saglama':508}[neden]] ^= 1
            if neden != 'saglama':
                struct.pack_into('<I', h, 508, zlib.crc32(h[:508]))
            f.seek(l*512)
            f.write(h)
            return
        for yer, tablo in ((1, 2), (son, son-32)):
            f.seek(yer*512)
            h = bytearray(f.read(512))
            f.seek(tablo*512)
            b = bytearray(f.read(16384))
            if neden == 'ortusme':
                struct.pack_into('<Q', b, 2*128+40, l+7)
            elif neden == 'iki':
                b[128:144] = b[384:400]
            elif neden == 'asma':
                struct.pack_into('<Q', b, 384+40, son+1)
            elif neden == 'tur':
                b[384:400] = b[128:144]
            struct.pack_into('<I', h, 88, zlib.crc32(b))
            struct.pack_into('<I', h, 16, 0)
            struct.pack_into('<I', h, 16, zlib.crc32(h[:92]))
            if (neden == 'yedek' and yer == 1) or (neden == 'crc' and yer == son):
                h[16] ^= 1
            f.seek(yer*512)
            f.write(h)
            f.seek(tablo*512)
            f.write(b)


def olumsuz(w, p, l, r):
    nedenler = ('ortusme', 'iki', 'asma', 'crc', 'yedek', 'kopya', '4096',
                'imza', 'kimlik', 'sinir', 'saglama', 'tur')
    for k in range(0, len(nedenler), 4):
        diskler, once = [], {}
        for neden in nedenler[k:k+4]:
            yol = w/(neden+'.img')
            shutil.copyfile(p, yol)
            boz(yol, l, r, neden)
            once[yol] = sha256(yol.read_bytes()).digest()
            kip = ',logical_block_size=4096,physical_block_size=4096' if neden == '4096' else ''
            diskler.append(('d'+neden, yol, 'nvme,serial=S'+neden+kip))
        with ac(w, w/('red'+str(k)), diskler) as (q, s, bas):
            assert b'KEMGU BAGLI' not in bas, bas[-800:]
            liste = s.komut('diskler')
            for i, (ad, yol, _) in enumerate(diskler):
                v = s.komut(f'bagla --yazilabilir nvme{i}p4')
                assert b'HATA ' in v and b'yazilabilir\n' not in liste, (ad, v)
                kayit = ist(q, ad)
                if ad == 'd4096':
                    # Identify sonrasında 512 dışı biçim ilk LBA okunmadan reddedilir.
                    assert b'blok sektor boyu desteklenmiyor' in bas, bas[-1050:]
                else:
                    assert kayit['rd_bytes'] > 0, (ad, kayit)
                assert kayit['wr_operations'] == kayit['wr_bytes'] == 0, (ad, kayit)
        for yol, ozet in once.items():
            assert sha256(yol.read_bytes()).digest() == ozet, yol
            yol.unlink()
    print('BOZUK OK', w.name, len(nedenler), flush=True)


def masa(w, c):
    from ag_arac_kahin import komut
    from dalga12_kahin import boot
    from dalga42_masaustu_kahin import tus_vur, uygulama_hucre, git, dugme_bekle
    from surec_elf import derle as elf_derle
    from surec_imaj import imajlar
    from surec_kahin import SurecConsole

    elf = w/'masaustu.elf'
    elf_derle('build/'+c, Path('test/kullanici/masaustu.kem'), elf)
    usb, nvme, sata = imajlar(w, {'masaustu.elf': elf.read_bytes()}, yazilacak=('nvme',))
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        konsol = SurecConsole(w, q, p, ser)
        komut(konsol, 'cd /ram')
        # Küme doluluğunu konuk FSInfo sayacından bağımsız, FAT üzerinden say.
        fat = Fat(nvme.read())
        dolu = sum(bool(struct.unpack_from('<I', fat.fat, k*4)[0] & 0xfffffff)
                   for k in range(2, fat.count+2))
        ad = 'KEMGU %'+str(dolu*100//fat.count)
        konsol.input('baslat masaustu oturum')
        uygulama_hucre(konsol, 72, 92, '> ')
        tus_vur(konsol, 'f1', 'alt')
        tus_vur(konsol, 'down')
        tus_vur(konsol, 'ret')
        uygulama_hucre(konsol, 88, 76, 'Dosyalar', arka=0x326fb2)
        for metin in ('sata0p1', 'usb0p2', ad):
            y, _ = uygulama_hucre(konsol, 88, 132, metin, arka=0x223249, satirlar=5)
        git(konsol, 100, y+8)
        dugme_bekle(konsol, True)
        dugme_bekle(konsol, False)
        git(konsol, 600, 400)
        uygulama_hucre(konsol, 168, 100, '/diskler/nvme0p1', arka=0x223249)
        q.call('quit')
        p.wait(5)
    print('MASA OK', c, ad, flush=True)


def calis(w, c):
    w.mkdir()
    konak_red(w)
    derle(w, c)
    p, l, r = imaj(w)
    kisitla(p, l, r, 3)
    for ad, aygit in [('nvme','nvme,serial=K80'), ('sata','ide-hd,bus=ide.0')]:
        yol = w/(ad+'.img')
        shutil.copyfile(p, yol)
        once = korunan(yol, l, r)
        with ac(w, w/ad, [(ad, yol, aygit)]) as (q, s, bas):
            kok = '/diskler/'+ad+'0p4/'
            assert (kok[:-1]+' yazilabilir').encode() in s.komut('diskler')
            assert ('KEMGU BAGLI '+kok[:-1]).encode() in bas, bas[-800:]
            assert korunan(yol, l, r) == once
            for komut in ['yaz @sil.txt abc', 'sil @sil.txt', 'yaz @a.txt xyz', 'yaz @b.txt xyz',
                          'yaz @c.txt xyz', 'yaz @d.txt xyz']:
                v = s.komut(komut.replace('@', kok))
                assert (b'HATA disk dolu' in v if 'd.txt' in komut else b'HATA' not in v), (komut, v)
                assert korunan(yol, l, r) == once
            assert ist(q, ad)['wr_bytes'] > 0
            s.gonder(b'kapat\r')
            s.bekle('Sistem kapatılıyor.'.encode())
        assert korunan(yol, l, r) == once
        veri = fat_oku(yol, l, r)
        fs = w/(ad+'.fat')
        fs.write_bytes(veri)
        subprocess.run(['fsck.fat', '-n', fs], check=True)
        fat = Fat(veri)
        for harf in 'abc':
            assert fat.get(harf+'.txt') == b'xyz', fat.get(harf+'.txt')
        print('ORTAK OK', c, ad, flush=True)

    olumsuz(w, p, l, r)
    masa(w, c)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='ortak80-') as td, ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(calis, Path(td).resolve()/c, c) for c in ('kemgu','codegen')]
        for islem in isler:
            islem.result()
