"""ARM virt H5 girişini gerçek VirtIO kuyruğu ve bağımsız GPT imajlarıyla ölç."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import os
import shutil
import socket
import subprocess

if __name__ == '__main__' and (os.name == 'nt' or not find_spec('PIL')
        or not all(shutil.which(a) for a in ('qemu-system-aarch64', 'sgdisk', 'mkfs.fat', 'fsck.fat'))):
    print('ATLANDI (QEMU, PIL, disk araçları veya POSIX yok): ARM H5')
    raise SystemExit(0)

from arm_deney_derle import deney_derle
from bekle import qmp_baglan
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac
from ortak80 import imaj, boz, kisitla, korunan, fat_oku, ist, Fat


def dene(w, cekirdek, p, l, r, neden=''):
    w.mkdir()
    qmp = w/'qmp'
    once = korunan(p, l, r)
    boyut = ',logical_block_size=4096,physical_block_size=4096' if neden == '4096' else ''
    s, u = socket.socketpair()
    with s, u:
        fd = u.fileno()
        cmd = komut(['-kernel', str(cekirdek), '-m', '256M', '-display', 'none', '-nic', 'none',
                     '-no-reboot', '-monitor', 'none', '-global', 'virtio-mmio.force-legacy=false',
                     '-chardev', f'socket,id=seri,fd={fd}', '-serial', 'chardev:seri',
                     '-qmp', f'unix:{qmp},server=on,wait=off',
                     '-drive', f'file={p},format=raw,if=none,id=d0,cache=writeback',
                     '-device', 'virtio-blk-device,drive=d0'+boyut], hiz='tcg')
        s.settimeout(25)
        with qemu_ac(cmd, pass_fds=(fd,)) as proc, qmp_baglan(qmp, proc) as bag, \
                bag.makefile('rwb', buffering=0) as f, s.makefile('rb') as giris:
            u.close()
            q = Qmp(f, f)
            def satir():
                v = giris.readline(512).strip()
                assert v, 'PL011 kapandı'
                return v

            if neden:
                v = satir()
                assert v.startswith(b'H5 RED ') and b'H5 izin' not in v, (neden, v)
                if neden == '4096':
                    assert b'sektor boyu' in v
                say = ist(q, 'd0')
                assert say['wr_operations'] == say['wr_bytes'] == 0, (neden, say)
            else:
                for bek in ('SINIR', 'YAZ', 'SIL', 'DOSYA', 'DOSYA', 'DOSYA', 'TAMAM'):
                    v = satir()
                    assert v == ('H5 '+bek).encode(), (v, bek)
                    assert korunan(p, l, r) == once
                    if bek == 'SINIR':
                        assert ist(q, 'd0')['wr_operations'] == 0
                    if bek in ('YAZ', 'SIL'):
                        fat = Fat(fat_oku(p, l, r))
                        assert ('sil.txt' in fat.directory(fat.root)) == (bek == 'YAZ')
                    if bek != 'TAMAM':
                        s.sendall(b'x')
                say = ist(q, 'd0')
                assert say['wr_operations'] > 0 and say['flush_operations'] > 0
            q.call('quit')
            proc.wait(5)
    assert korunan(p, l, r) == once


def kos(w, c, cekirdek=None):
    w.mkdir(exist_ok=True)
    if cekirdek is None:
        cekirdek = deney_derle(w, 'arm_h580_konuk.kem', derleyici=Path('build')/c)
    p, l, r = imaj(w)
    kaynak = w/'kaynak.img'
    shutil.copyfile(p, kaynak)
    kisitla(p, l, r, 3)
    dene(w/'olumlu', cekirdek, p, l, r)
    fs = w/'son.fat'
    fs.write_bytes(fat_oku(p, l, r))
    subprocess.run(['fsck.fat', '-n', fs], check=True)
    fat = Fat(fs.read_bytes())
    assert all(fat.get(a+'.txt') == b'xyz' for a in 'abc')
    assert 'd.txt' not in fat.directory(fat.root)
    nedenler = ('ortusme', 'iki', 'asma', 'crc', 'yedek', 'kopya', '4096',
                'imza', 'kimlik', 'sinir', 'saglama', 'tur')
    for neden in nedenler:
        shutil.copyfile(kaynak, p)
        boz(p, l, r, neden)
        once = sha256(p.read_bytes()).digest()
        dene(w/neden, cekirdek, p, l, r, neden)
        assert sha256(p.read_bytes()).digest() == once
    print('ARM H5 OK', c, len(nedenler), 'ret, yaz/sil/dolu', flush=True)


if __name__ == '__main__':
    t = monotonic()
    with TemporaryDirectory(dir='build', prefix='arm80-') as d, ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(kos, Path(d).resolve()/c, c) for c in ('kemgu', 'codegen')]
        for islem in isler:
            islem.result()
    print('ARM H5 SURE', round(monotonic()-t, 2))
