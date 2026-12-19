"""ARM virt + gerçek QEMU NVMe PCI/DMA bağımsız disk kâhini."""
from hashlib import sha256
from pathlib import Path
import re

from arm_deney_derle import deney_derle
from arm_usb_kahin import fnv
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac


def dene(w, imaj, aygit, yuksek=False):
    w.mkdir()
    disk = w/'nvme.img'
    seri = w/'seri'
    seri.touch()
    soket = w/'qmp'
    veri = bytes((i*13+i//17)&255 for i in range(1024))
    with disk.open('wb') as f:
        f.truncate(4*1024**2)
        f.seek(17*512)
        f.write(veri)
    ozet = sha256(disk.read_bytes()).digest()
    args = ['-display','none','-nic','none','-monitor','none','-no-reboot',
            '-kernel',str(imaj),'-serial',f'file:{seri}','-qmp',f'unix:{soket},server=on,wait=off']
    if aygit:
        args += ['-drive',f'file={disk},id=d0,if=none,format=raw',
                 '-device',f'nvme,id=n0,serial=KEMGU,drive=d0,addr={2 if yuksek else 1}']
    argv = komut(args)
    argv[argv.index('-M')+1] += ',highmem-ecam=off'
    with qemu_ac(argv) as p, qmp_baglan(soket,p) as s, s.makefile('rwb',buffering=0) as f:
        q = Qmp(f,f)
        ham = bekle('ARM NVMe',seri.read_bytes,
                    lambda b: re.search(rb'ARM NVME (?:OK|HATA) [^\r\n]+\r?\n',b),sure=20,surec=p)
        if aygit:
            assert re.search(rb'ARM NVME OK (\d+)',ham)[1] == str(fnv(veri)).encode(),ham
            pci = next(d for b in q.call('query-pci') for d in b['devices'] if d.get('qdev_id')=='n0')
            assert [(r['address'],r['size']) for r in pci['regions'] if r['bar']==0] == [(0x8000004000 if yuksek else 0x10000000,16384)],pci
            blok = next(b['stats'] for b in q.call('query-blockstats') if b.get('device')=='d0')
            assert blok['rd_bytes'] == 1024 and blok['wr_bytes']==0,blok
        else:
            assert b'ARM NVME HATA nvme PCI aygiti yok' in ham,ham
    assert sha256(disk.read_bytes()).digest()==ozet
    print(f'ARM NVMe PCI BAR yüksek={yuksek} ve 1024 bayt OK' if aygit else 'ARM NVMe aygıtsız şekil OK')


if __name__=='__main__':
    with calisma_dizini(prefix='arm-nvme-') as tmp:
        w = Path(tmp)
        for ad in ('kemgu','codegen'):
            kok = w/ad
            kok.mkdir()
            imaj = deney_derle(kok,'arm_nvme_konuk.kem',derleyici=Path('build')/ad)
            dene(kok/'nvme',imaj,True)
            dene(kok/'yuksek',imaj,True,True)
            dene(kok/'olmayan',imaj,False)
