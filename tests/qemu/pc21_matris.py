"""Seri kablo olmasa da kgun, bellek haritası ve GOP bağımsız QMP gözlemleridir."""
import os
from pathlib import Path
import struct
import sys
import time

from ag_iki_konuk import hazir
from dalga12_kahin import boot, wait_for
from smp_kahin import bellek,sayac,semboller
from surec_imaj import imajlar

# Makine, RAM, vCPU, GOP, COM1, i8042. Büyük hücreler aynı anda çalıştırılmaz.
HUCRELER=(
 ('q35','6G',1,(800,600),True,True), ('q35','6G',2,(1024,768),True,False),
 ('q35','512M',8,(1280,800),True,True), ('pc','512M',1,(1024,768),True,True),
 ('pc','1G',2,(800,600),True,True), ('q35','512M',1,(1024,768),False,False),
 ('q35','512M',2,(800,600),False,True), ('pc','1G',1,(1280,800),False,True),
 ('q35','6G',1,(1280,800),False,False), ('q35','1G',4,(1024,768),True,False),
)


def hucre(w,i):
    m,ram,cpu,coz,seri,ps2=HUCRELER[i]
    bas=time.monotonic()
    usb,nvme,sata=imajlar(w,{})
    sim=semboller(w/'k.elf')
    with boot(w,usb[0],nvme,sata,ram=ram,smp=cpu,i8042=ps2,makine_turu=m,
              seri_var=seri,gop_coz=coz) as (q,p,ser):
        def oku(ad,n=8):
            return sayac(q,w,sim[ad],n)
        def gunluk():
            a=oku('kgun_adres')
            if not a:
                return b''
            b=oku('kgun_bas')
            n=oku('kgun_adet')
            if b>=8192 or n>8192:
                return b''
            v=bellek(q,w,a,8192)
            return (v[b:]+v[:b])[:n]
        wait_for(p,lambda:b'KABUK_HAZIR\n' in gunluk(),seconds=45)
        assert oku('smp_cevrimici',4)==cpu,(i,cpu,oku('smp_cevrimici',4))
        assert len(q.call('query-cpus-fast'))==cpu
        assert oku('kem_uart_durum',4)==(1 if seri else 2)
        adr=oku('kdl_pvh_bilgi')
        alan=struct.unpack('<24Q',bellek(q,w,adr,192))
        assert tuple(alan[5:7])==coz,(i,coz,alan[5:7])
        ppm=w/'matris.ppm';q.call('screendump',{'filename':str(ppm)})
        with ppm.open('rb') as f:
            assert f.readline()==b'P6\n'
            assert tuple(map(int,f.readline().split()))==coz
        data=bellek(q,w,alan[9],alan[10])
        harita=[struct.unpack_from('<IIQQQQ',data,j) for j in range(0,len(data),alan[11])]
        if ram=='6G':
            assert any(t==7 and a+n*4096>2**32 for t,_,a,_,n,_ in harita)
        elf=(w/'k.elf').read_bytes()
        tab=struct.unpack_from('<Q',elf,32)[0]
        adim,adet=struct.unpack_from('<HH',elf,54)
        for j in range(adet):
            t,_,_,_,a,_,boy,_=struct.unpack_from('<II6Q',elf,tab+j*adim)
            if t==1:
                assert any(tur==2 and lo<=a and a+boy<=lo+n*4096 for tur,_,lo,_,n,_ in harita),(i,hex(a),boy)
        assert oku('kl_hid_indeksi',4)<0x80000000
        for key in ('p','w','d','ret'):
            once=oku('kl_rapor_sayisi')
            q.call('send-key',{'keys':[dict(type='qcode',data=key)],'hold-time':12})
            adet=1 if key=='ret' else 2
            wait_for(p,lambda:oku('kl_rapor_sayisi')>=once+adet)
        wait_for(p,lambda:b'\n/ev\nKABUK_HAZIR\n' in gunluk())
        q.call('quit');assert p.wait(timeout=5)==0
    print(f'PC21 {i} {m} {ram} cpu={cpu} GOP={coz} COM1={int(seri)} i8042={int(ps2)} harita={len(harita)} ELF={alan[14]:x}-{alan[15]:x} {time.monotonic()-bas:.2f}s',flush=True)


if __name__=='__main__':
    kok=Path(sys.argv[1]).resolve()
    sec=os.getenv('KEMGU_PC21_HUCRE')
    for i in ([int(sec)] if sec is not None else range(len(HUCRELER))):
        hucre(hazir(kok,'pc'+str(i)),i)
