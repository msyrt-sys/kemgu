"""Dışarıdan sağlanan yerel ARM64 Image ve eşleşen NLS modülü."""
from pathlib import Path
from denetle import denetle
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from bekle import bekle, qmp_baglan
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac
from olcum import IS, disk, hazirla, say, D, dizin_isleri, Sayac


def linux(w, cekirdek, modul, dizin=False):
    isler = dizin_isleri(IS) if dizin else IS
    iz = Sayac(w) if dizin else None
    v = disk(w, hazirla(w,True), dizin)
    (w/'vfat').mkdir()
    r = w/'vfat'
    (r/'dev').mkdir()
    (r/'v').mkdir()
    subprocess.run(['cc','-O2','-Wall','-Werror','-static',D/'linux.c','-o',r/'init'],check=True)
    with (r/'nls.ko').open('wb') as f:
        subprocess.run(['zstd','-dc',modul],stdout=f,check=True)
    with (w/'ram').open('wb') as f:
        subprocess.run(['cpio','-o','-H','newc'],cwd=r,input=b'dev\nv\ninit\nnls.ko\n',stdout=f,check=True)
    s = w/'seri'
    cmd = komut(['-kernel',str(cekirdek),'-initrd',str(w/'ram'),'-append','console=ttyAMA0 quiet',
                 '-m','256M','-serial','stdio','-monitor','none','-display','none','-nic','none','-no-reboot',
                 '-qmp',f'unix:{w}/qmp,server=on,wait=off','-global','virtio-mmio.force-legacy=false',
                 '-drive',f'file={v.disk},if=none,format=raw,id=d0','-device','virtio-blk-device,drive=d0',
                 *(iz.ek if iz else [])],hiz='tcg' if iz else 'kvm')
    with s.open('wb') as out, qemu_ac(cmd,stdin=subprocess.PIPE,stdout=out) as p, \
            qmp_baglan(w/'qmp',p) as sock, sock.makefile('rwb',buffering=0) as f:
        q = Qmp(f,f)
        def oku(son):
            return bekle('Linux vfat',s.read_bytes,lambda b:b.strip().endswith(son) or b'HATA' in b,
                         sure=90, surec=p,bildirim=s)
        assert b'HATA' not in (b:=oku(b'HAZIR')), b
        for i,(ad,n) in enumerate(isler.items()):
            ilk = say(q,'d0')
            if iz:
                bas = iz.oku()
            p.stdin.write(f'{n}\n'.encode())
            p.stdin.flush()
            b = bekle(ad,s.read_bytes,lambda b:b.count(b'NS ' )>i or b'HATA' in b,sure=240,surec=p,bildirim=s)
            b = oku(b'BITTI' if i+1==len(isler) else b'HAZIR')
            assert b'HATA' not in b,b
            if iz:
                print(ad,n,sum(iz.fark(bas).values()),dict(say(q,'d0')-ilk),flush=True)
                continue
            print(ad,n,int(re.findall(rb'NS (\d+)',b)[i]),dict(say(q,'d0')-ilk),flush=True)
    return v


if __name__ == '__main__':
    with TemporaryDirectory(dir='build',prefix='l209-') as td:
        dizin = sys.argv[3:] == ['--dizin212']
        v = linux(Path(td).resolve(),*sys.argv[1:3],dizin)
        denetle(v, dict(IS,akis=0) if dizin else IS)
