"""ARM virtio-blk yazma, QMP flush ve host FAT32 baytları."""
import argparse
from hashlib import file_digest
from pathlib import Path
import shutil
import subprocess
import struct

from arm_blok_kahin import disk_yap, host_liste
from arm_deney_derle import deney_derle
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import Qmp
from surec_imaj import dosyali_fat
from qemu_arm import hizlandirici, komut, qemu_ac


def host_fat(disk,lba):
    with disk.open('rb') as f:
        f.seek(lba*512+32)
        sektor,=struct.unpack('<I',f.read(4))
        f.seek(lba*512)
        return Fat(f.read(sektor*512))


def mcopy(disk,lba,src,dst):
    if shutil.which('mcopy'):
        subprocess.run(['mcopy','-o','-i',f'{disk}@@{lba*512}',src,dst],check=True)
    else:
        assert isinstance(src,str) and src.startswith('::')
        Path(dst).write_bytes(host_fat(disk,lba).get(src[2:]))


def qemu(w,imaj,hiz,disk,ro):
    soket = w/'qmp'
    seri = w/'seri'
    seri.touch()
    arg = komut(['-kernel',str(imaj),'-display','none','-no-reboot','-nic','none','-monitor','none',
                 '-serial',f'file:{seri}','-qmp',f'unix:{soket},server=on,wait=off',
                 '-global','virtio-mmio.force-legacy=false',
                 '-drive',f'file={disk},format=raw,if=none,id=d0,cache=writeback,readonly={"on" if ro else "off"}',
                 '-device','virtio-blk-device,drive=d0'],hiz=hiz)
    with qemu_ac(arg) as p,qmp_baglan(soket,p) as s,s.makefile('rwb',buffering=0) as f:
        q = Qmp(f,f)
        basarili = b'ARM FAT YAZILDI'
        yanlis = b'ARM FAT HATA'
        ham = bekle('ARM FAT çıktı',seri.read_bytes,lambda b: basarili in b or yanlis in b,
                    sure=25,surec=p)
        istat = next(k['stats'] for k in q.call('query-blockstats') if k.get('device')=='d0')
        if ro:
            assert yanlis in ham and b'bolum salt okunur' in ham,ham[-400:]
            assert istat['wr_operations']==istat['flush_operations']==0,istat
        else:
            assert basarili in ham,ham[-400:]
            assert istat['wr_operations']>0 and istat['flush_operations']>0,istat
        q.call('quit')
        p.wait(5)
        return istat


def ozet(yol):
    with yol.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def dene(w,imaj,hiz):
    veri = bytes((i*29+7)&255 for i in range(8193))
    if shutil.which('mcopy'):
        disk = disk_yap(w,'gpt')
        lba = host_liste(disk)[0][1]
        girdi = w/'host.bin'
        girdi.write_bytes(veri)
        subprocess.run(['mmd','-i',f'{disk}@@{lba*512}','::GIRDI'],check=True)
        mcopy(disk,lba,girdi,'::GIRDI/HOST.BIN')
    else:
        bolum = w/'bolum.fat'
        dosyali_fat(bolum,{'GIRDI':{'HOST.BIN':veri}})
        disk = w/'gpt.img'
        gpt(disk,[(bolum,0,DATA)])
        lba = host_liste(disk)[0][1]
    once = ozet(disk)
    qemu(w,imaj,hiz,disk,True)
    assert ozet(disk)==once
    (w/'qmp').unlink(missing_ok=True)
    st = qemu(w,imaj,hiz,disk,False)
    cikti = w/'geri.bin'
    mcopy(disk,lba,'::KONUK.BIN',cikti)
    assert cikti.read_bytes()==bytes(v^85 for v in veri)
    mcopy(disk,lba,'::GIRDI/HOST.BIN',cikti)
    assert cikti.read_bytes()==veri
    fat = host_fat(disk,lba)
    fat.verify_info()
    print(f'{hiz} ARM FAT32 {len(veri)} bayt, QMP {st["wr_operations"]} yazma ve {st["flush_operations"]} flush')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--iki-derleyici',action='store_true')
    a = p.parse_args()
    derleyiciler = ('kemgu','codegen') if a.iki_derleyici else ('kemgu',)
    for derleyici in derleyiciler:
        with calisma_dizini(prefix='arm-fat-derle-') as td:
            imaj=deney_derle(Path(td),'arm_fat_konuk.kem',derleyici=Path('build')/derleyici)
            for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
                with calisma_dizini(prefix='arm-fat-') as w:
                    dene(Path(w),imaj,hiz)
