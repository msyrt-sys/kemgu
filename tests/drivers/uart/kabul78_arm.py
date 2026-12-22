"""H5 kabul satırlarını geçici RAM bölümü ve VirtIO ağıyla ölç."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import shutil
if __name__ == '__main__' and not (shutil.which('qemu-system-aarch64')):   # CI koşucusunda yok; öbür QEMU kâhinleriyle aynı bildirim
    print('ATLANDI (qemu-system-aarch64 yok): kabul78_arm')
    raise SystemExit(0)

from ag_arm_derle import derle
from dalga73_pxe import karma
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import qmp_baglan
from dalga12_imaj import DATA, gpt
from dalga12_kahin import Qmp
from dalga78 import dns, CACHE
from kabul import arm_prova
from ramdisk import olustur
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


def kos(w, imaj):
    fat, disk, seri, soket = (w/ad for ad in ('fat.img','disk.img','seri','qmp'))
    dosyali_fat(fat, {})
    (w/'bos').mkdir()
    (w/'ram.fat').write_bytes(olustur(w/'bos', arm=True))
    gpt(disk, [(fat, 0, DATA), (w/'ram.fat', 0, DATA)])
    once = karma(disk)
    with dns() as sunucu, seri.open('wb') as f:
        argv = komut(['-display','none','-monitor','none','-kernel',str(imaj),'-serial','stdio',
            '-global','virtio-mmio.force-legacy=false',
            '-qmp',f'unix:{soket},server=on,wait=off',
            '-drive',f'file={disk},format=raw,if=none,id=d0','-device','virtio-blk-device,drive=d0',
            '-netdev','user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:9001,'
            f'guestfwd=tcp:10.0.2.100:53-cmd:nc 127.0.0.1 {sunucu.server_address[1]}',
            '-device','virtio-net-device,netdev=n0,mac=52:54:00:12:34:56'])
        with qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
            with qmp_baglan(soket, p) as s, s.makefile('rwb', buffering=0) as veri:
                q = Qmp(veri, veri)
                ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
                port, = re.findall(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9001\b', ag)
                c = ArmKabuk(seri,p)
                assert arm_prova(c, c.bekle(ISTEM), int(port), '10.0.2.100',
                                 'cache.test', '192.0.2.17') == 0
                assert sunucu.sorgular == [CACHE], sunucu.sorgular
                ist, = [b['stats'] for b in q.call('query-blockstats') if b['device'] == 'd0']
                assert ist['wr_operations'] == ist['wr_bytes'] == 0, ist
    assert karma(disk) == once
    print('ARM KABUL OK', imaj, 'kaynağa sıfır yazma', flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='kabul78-arm-') as td:
        w = Path(td)
        for ad, imaj in (('kemgu', Path('build/kem_os.img')),
                         ('codegen', derle(w/'derleme', Path('build/codegen'), Path('build/kem_os_comb.kem')))):
            (w/ad).mkdir()
            kos(w/ad, imaj)
