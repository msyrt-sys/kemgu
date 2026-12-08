"""Gerçek QEMU FAT32 yazmaları, kısa ad çakışması ve UTF-16 girdileri."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, sha
from surec_imaj import imajlar


ADLAR = {
    'abcdef~4.txt': (b'ABCDEF~2TXT', 'ayrı'),
    'çalışma_günlüğü.txt': (b'_AL__M~1TXT', 'bir'),
    'çalışma_günlüğü_ek.txt': (b'_AL__M~2TXT', 'iki'),
    'çalışma_günlüğü_uzun.txt': (b'_AL__M~3TXT', 'üç'),
    'abcdef_çalışma.txt': (b'ABCDEF~3TXT', 'dört'),
    'abcdef_çalışma_ek.txt': (b'ABCDEF~5TXT', 'beş'),
}
KISA = 'ABCDEF~1.TXT'


def disk_denetle(w,part):
    veri=part.read()
    fat=Fat(veri)
    k,_,_=fat.directory(fat.root)['LFN']
    ham=fat.chain(k)
    assert len(ham)>512, 'dizin ikinci kümeye uzamadı'
    gruplar={}
    uzun=[]
    for i in range(0,len(ham),32):
        g=ham[i:i+32]
        if g[0]==0:
            break
        if g[0]==229:
            uzun.clear()
        elif g[11]==15:
            uzun.append((i,g))
        else:
            assert g[:11] not in gruplar, ('ikiz kısa ad',g[:11])
            gruplar[g[:11]]=(uzun,i)
            uzun=[]
    gecis=False
    for ad,(takma,icerik) in ADLAR.items():
        assert fat.get('/LFN/'+ad)==icerik.encode(),ad
        satirlar,kisa_o=gruplar[takma]
        kodlar=b''.join(g[1:11]+g[14:26]+g[28:32] for _,g in reversed(satirlar))
        bek=ad.encode('utf-16le')
        assert kodlar[:len(bek)]==bek, (ad,kodlar)
        dolgu=kodlar[len(bek):]
        assert dolgu in (b'',b'\x00\x00'+b'\xff\xff'*max(0,len(dolgu)//2-1)), (ad,dolgu)
        gecis |= bool(satirlar and satirlar[0][0]//512 != kisa_o//512)
    assert gecis, 'LFN ve kısa girdi küme sınırını geçmedi'
    assert fat.get('/LFN/'+KISA)==b'kisa'
    assert set(fat.directory(k))=={'.','..',KISA,*ADLAR}, fat.directory(k).keys()
    fat.verify_info()
    imaj=w/'lfn-host.fat'
    imaj.write_bytes(veri)
    try:
        denetim=subprocess.run(['fsck.fat','-n','-l',imaj],capture_output=True,check=True,
                               env={**os.environ,'LC_ALL':'C.UTF-8'})
        (w/'lfn-fsck.log').write_bytes(denetim.stdout+denetim.stderr)
        for ad in ADLAR:
            assert ('/LFN/'+ad).encode() in denetim.stdout, (ad,denetim.stdout)
        mdir=shutil.which('mdir')
        if mdir:
            m=subprocess.run([mdir,'-i',imaj,'::/LFN'],capture_output=True,check=True,
                             env={**os.environ,'LC_ALL':'C.UTF-8'})
            (w/'lfn-mdir.log').write_bytes(m.stdout+m.stderr)
            for ad in ADLAR:
                assert ad.encode() in m.stdout,(ad,m.stdout)
        else:
            print('LFN dış kâhin fsck.fat -nl, mdir kurulu değil',flush=True)
    finally:
        imaj.unlink()
    print('LFN FAT32 OK',*(f'{ad}={kisa.decode()}' for ad,(kisa,_) in ADLAR.items()),flush=True)


def lfn_kos(w):
    usb,nvme,sata=imajlar(w,{})
    ilkes=sha256(usb[0].read()).digest()
    diskler={p:sha(p) for p in (nvme.disk,sata.disk)}
    with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        c.run('mkdir /ev/LFN')
        c.run(f'yaz /ev/LFN/{KISA} kisa')
        for ad,(_,icerik) in ADLAR.items():
            c.run(f'yaz /ev/LFN/{ad} {icerik}')
        c.run('yaz /ev/LFN/geç?ersiz.txt zarar',b'HATA dosya adi veya boyu\n')
        c.run('yaz /ev/LFN/ABCDEF~2.TXT zarar',b'HATA var\n')
        c.shutdown()
    disk_denetle(w,usb[1])
    with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        for ad,(_,icerik) in ADLAR.items():
            c.run(f'cat /ev/LFN/{ad}',(icerik+'\n').encode())
        c.run(f'cat /ev/LFN/{KISA}',b'kisa\n')
        c.run('cat /ev/LFN/yok.txt',b'HATA bulunamadi\n')
        c.shutdown()
    assert sha256(usb[0].read()).digest()==ilkes
    assert all(sha(p)==ozet for p,ozet in diskler.items())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    lfn_kos(p.parse_args().dizin.resolve())
