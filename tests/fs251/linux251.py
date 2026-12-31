"""Yerel ARM64 Linux çekirdeği ve onun NLS modülüyle VFS karşılaştırması."""
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from olc251 import D, SATIR, sayac238, komut, qemu_ac, bekle, ext2, fat32, denetle


def linux(w, kernel, nls):
    assert kernel.resolve().is_relative_to(Path('build').resolve())
    ex, fa = ext2(w), fat32(w)
    ram = w/'ram'
    ram.mkdir()
    for d in ('dev','e','f'):
        (ram/d).mkdir()
    sp.run(['cc','-O2','-Wall','-Werror','-static',D/'linux.c','-o',ram/'init'],check=True)
    (ram/'nls.ko').write_bytes(sp.check_output(['zstd','-dc',nls]))
    with (w/'initrd').open('wb') as f:
        sp.run(['cpio','-o','-H','newc'],cwd=ram,input=b'dev\ne\nf\ninit\nnls.ko\n',stdout=f,check=True)
    nm = sp.check_output(['nm','-S',ram/'init'],text=True)
    a, boy, _, _ = next(l.split() for l in nm.splitlines() if l.endswith(' ayrac251'))
    tablo = {0:'kullanici',1<<63:'cekirdek'}
    sayac238.sayac(w,tablo,(int(a,16),int(a,16)+int(boy,16)))
    sayac238.sifirla(w,tablo,len(SATIR))
    argv = komut(['-kernel',kernel,'-initrd',w/'initrd','-append','console=ttyAMA0 quiet rdinit=/init',
                  '-m','512M','-smp','1','-serial','stdio','-monitor','none','-display','none',
                  '-nic','none','-no-reboot','-global','virtio-mmio.force-legacy=false',
                  '-drive',f'file={ex},if=none,format=raw,id=e','-device','virtio-blk-device,drive=e,bus=virtio-mmio-bus.0',
                  '-drive',f'file={fa},if=none,format=raw,id=f','-device','virtio-blk-device,drive=f,bus=virtio-mmio-bus.1',
                  '-plugin',f'{w}/say.so,yol={w}/say'],hiz='tcg')
    seri = w/'seri'
    with seri.open('wb') as f, qemu_ac(argv,stdout=f,stdin=sp.DEVNULL) as p:
        b = bekle('linux251', seri.read_bytes, lambda b: any(x in b for x in (b'OK251',b'HATA251',b'Kernel panic')),
                  sure=60,surec=p,bildirim=seri)
        assert b'OK251' in b, b[-900:]
    denetle(ex,False)
    denetle(fa,True)
    for ad, x in zip(SATIR,sayac238.oku_sayac(w,tablo,len(SATIR)),strict=True):
        assert x['cekirdek'] and x['kullanici']
        print(json.dumps([ad,sum(x.values()),x]))


if __name__=='__main__':
    with TemporaryDirectory(dir='build',prefix='linux251-') as td:
        linux(Path(td),Path(sys.argv[1]),sys.argv[2])
