"""QMP set_link sırasında yerel eşe yapılan HTTP, DHCP ve ping ölçümü."""
from pathlib import Path
import os
import struct
import sys

from ag_arac_kahin import komut
from ag_es import ES_IP, KONUK_IP
from ag_http_ham_es import ham_depo
from ag_http_kahin import HttpKonsol
from ag_paket_kahin import fat_oku
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from pcap_oku import pcap_kayitlari
from surec_imaj import imajlar


def usb_istekleri(pcap):
    with pcap.open('rb') as f:
        magic=f.read(4)
        yon='<' if magic==bytes.fromhex('d4c3b2a1') else '>'
        f.read(20)
        while h:=f.read(16):
            size=struct.unpack(yon+'4I',h)[2]
            veri=f.read(size)
            assert len(veri)==size
            # usbmon mmap başlığındaki setup alanı ve URB_SUBMIT.
            if len(veri)>=64 and veri[8:10]==b'S'+bytes([2]) and veri[14]==0:
                yield struct.unpack_from('<BBHHH',veri,40)


def kos(w,model):
    dosyalar={a+'.elf':(w/(a+'.elf')).read_bytes() for a in ('ping','indir')}
    usb,nvme,sata=imajlar(w,dosyalar)
    depo=w/'depo';depo.mkdir(exist_ok=True)
    veri=bytes(range(256))*4096
    for ad,b in [('veri.bin',veri),('paketler.txt',b'yerel'),('hesapla.elf',b'')]:
        (depo/ad).write_bytes(b)
    mac='52:54:00:17:00:16'
    usbmu=model=='usb-net'
    gercek=bytes.fromhex('405400170016' if usbmu else '525400170016')
    pcap=w/(model+'.pcap')
    usbcap=w/'usb-istek.pcap'
    with ham_depo(depo,gercek) as (hat,istek):
        aygit=model+(',bus=x.0,port=4,pcap='+str(usbcap) if usbmu else '')
        net=('-netdev',hat.qemu_netdev(),'-device',aygit+',id=nic,netdev=n0,mac='+mac,
             '-object',f'filter-dump,id=filtre,netdev=n0,file={pcap}')
        with boot(w,usb[0],nvme,sata,ag_aygitlari=net) as (q,p,ser):
            c=HttpKonsol(w,q,p,ser)
            def kira():
                return int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')
            wait_for(p,lambda:kira()==3,seconds=25)
            assert b'PING alinan 1 / 1' in komut(c,'ping 192.0.2.1 1 0 1000')
            bas=ser.stat().st_size
            c.input('indir http://192.0.2.1:8016/veri.bin /ev/bag.txt')
            wait_for(p,lambda:'/veri.bin' in istek)
            q.call('set_link',{'name':'nic','up':False})
            hat.yeniden.clear()
            if not usbmu:
                wait_for(p,lambda:kira()==0,seconds=5)
            def bitti():
                data=ser.read_bytes()[bas:]
                return data if data.endswith(b'KABUK_HAZIR\n') else None
            # Taşıyıcı kaybı işlemi bitirir veya yerel eş yanıtsız veriyi tekrar yollar.
            wait_for(p,lambda:hat.yeniden.is_set() or bitti(),seconds=5)
            q.call('set_link',{'name':'nic','up':True})
            cik=wait_for(p,bitti,seconds=45)
            assert b'indir tamam' in cik or b'indir hata' in cik or b'indir:' in cik,cik
            if usbmu:
                # QEMU usb-net set_link taşıyıcıyı keser, ECM NETWORK_CONNECTION
                # bildirimi sürüme bağlıdır. Kullanıcının DHCP yenilemesini de kapıla.
                assert b'DHCP OK' in komut(c,'ag dhcp')
            wait_for(p,lambda:kira()==3,seconds=25)
            assert b'PING alinan 1 / 1' in komut(c,'ping 192.0.2.1 1 0 1000')
            komut(c,'sync');c.expected=c.output();c.shutdown()
            if b'indir tamam' in cik:
                assert fat_oku(Fat(usb[1].read()),'bag.txt')==veri
    with pcap.open('rb') as f:
        paketler=list(pcap_kayitlari(f))
    assert sum(p.kaynak==gercek and p.hedef_port==67 for p in paketler)>=4
    assert all(not p.ip_hedef or p.ip_hedef in (ES_IP,KONUK_IP,bytes([255])*4) for p in paketler)
    if usbmu:
        k=list(usb_istekleri(usbcap))
        cfg=[v for t,b,v,_,_ in k if t==0 and b==9]
        assert any(t==128 and b==6 and v==513 for t,b,v,_,_ in k) and cfg and cfg[-1]==1,(k,cfg)
    print('AG_DAYANIKLILIK',model,len(paketler),'çerçeve','TCP',cik.splitlines()[0],'DHCP ve ping geçti',flush=True)


if __name__=='__main__':
    for m in ([os.environ['KEMGU_NIC21']] if 'KEMGU_NIC21' in os.environ else ('e1000e','igb','usb-net')):
        kos(Path(sys.argv[1]).resolve(),m)
