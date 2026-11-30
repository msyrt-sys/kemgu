"""Aynı dizin önbelleğini iki farklı FAT bölümüne taşıyan gerçek konuk ölçümü."""
import os
from pathlib import Path
import struct
from arm_deney_derle import deney_derle
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_smp_kahin import qemu_ac, komut, hizlandirici
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from dalga12_kahin import Qmp
from smp_kahin import bellek,sayac,semboller
from surec_imaj import dosyali_fat


def dene(w, imaj, hiz):
    for ad in ('ESKI','YENI'):
        dosyali_fat(w/(ad+'.fat'),{ad:{}})
    disk=w/'bag.img'
    gpt(disk,[(w/(ad+'.fat'),0,DATA) for ad in ('ESKI','YENI')])
    bolumler=host_liste(disk)
    assert len(bolumler)==2
    for (_,lba,_), ad in zip(bolumler,('ESKI','YENI')):
        fat=host_fat(disk,lba)
        adlar={str(isim).upper() for isim in fat.directory(fat.root)}
        assert (adlar & {'ESKI','YENI'}) == {ad}, adlar
    seri=w/'seri'
    seri.touch()
    soket=Path(os.path.relpath(w/'qmp'))
    sim=semboller(imaj.with_suffix('.elf'))
    sec=['-display','none','-serial',f'file:{seri}','-qmp',f'unix:{soket},server=on,wait=off',
         '-kernel',str(imaj),'-global','virtio-mmio.force-legacy=false','-drive',
         f'file={disk},format=raw,if=none,id=d0','-device','virtio-blk-device,drive=d0']
    with qemu_ac(komut(sec,hiz=hiz)) as p, qmp_baglan(soket,p) as sock, sock.makefile('rwb',buffering=0) as f:
        q=Qmp(f,f)
        bekle('ARM bağlama nesli',seri.read_bytes,lambda b:b'ARM BAG NESLI SON' in b,sure=20,surec=p)
        q.call('stop')
        adres=sayac(q,w,sim['avv_rapor'])
        once,eski,c1,sonra,yeni,c2,ayri,kok=struct.unpack('<8Q',bellek(q,w,adres,64))
        print(f'{hiz} QMP nesiller {once}/{sonra}/{ayri}, dizin maskeleri {eski}/{yeni}, çözüm {c1}/{c2}',flush=True)
        assert (eski,yeni)==(1,2) and c2>c1 and sonra==once+1 and ayri==sonra+1 and kok==2**64-1


if __name__=='__main__':
    with calisma_dizini(prefix='arm-bag-derle-') as td:
        imaj=deney_derle(Path(td),'arm_bag_nesli_konuk.kem')
        for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
            with calisma_dizini(prefix='arm-bag-') as w:
                dene(Path(w),imaj,hiz)
