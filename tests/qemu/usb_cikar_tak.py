"""Sökme sırasında diski, klavyeyi ve hub alt ağacını gerçek QMP ile izle."""
from pathlib import Path
import sys

from ag_iki_konuk import hazir
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from uefi_kabuk_kahin import keys
from usb_hub_kahin import envanter, hmp_agaci


def komut(c,metin,parca):
    once=c.ser.stat().st_size
    c.input(metin)
    def sonuc():
        ham=c.ser.read_bytes()[once:]
        return ham if ham.endswith(b'KABUK_HAZIR\n') else None
    ham=wait_for(c.p,sonuc,25)
    assert parca in ham,(metin,ham[-400:])
    c.expected=c.output()
    return ham


def kos(kok):
    w=hazir(kok,'cik')
    usb,nvme,sata=imajlar(w,{'sok.txt':b'usb veri\n'*4096})
    with boot(w,usb[0],nvme,sata,acilis='nvme',hub_derinligi=1,klavye='ps2',
              ag_aygitlari=['-device','usb-kbd,id=ikinci,bus=x.0,port=1.1']) as (q,p,ser):
        c=SurecConsole(w,q,p,ser,disk='NVMe')
        def agac():
            c.expected=c.output()
            rapor=envanter(c)
            assert rapor==hmp_agaci(q),rapor
            return rapor
        def kaldir(ad):
            q.call('device_del',{'id':ad})
            wait_for(p,lambda:any(e['event']=='DEVICE_DELETED' and e['data'].get('device')==ad for e in q.olaylar) or
                     ad not in q.call('human-monitor-command',{'command-line':'info qtree'}))
            ilk=c.tik()
            wait_for(p,lambda:c.tik()-ilk>=80,15)
        def veri_tak():
            q.call('blockdev-add',{'node-name':'geri','driver':'raw','file':{'driver':'file','filename':str(nvme.disk)}})
            q.call('device_add',{'driver':'usb-storage','id':'depo2','drive':'geri','bus':'x.0','port':'1.2'})
            ilk=c.tik();wait_for(p,lambda:c.tik()-ilk>=80)
        komut(c,'bagla --yazilabilir usb0p1',b'KABUK_HAZIR')
        komut(c,'yaz /diskler/usb0p1/iz.txt iz',b'KABUK_HAZIR')
        once=nvme.read()[65]&1
        kaldir('bellek')
        assert once==1 and nvme.read()[65]&1==once
        komut(c,'cat /diskler/usb0p1/iz.txt',b'usb bellek cikarildi')
        print('USB_CIK 1 boşta depo, kirli bit korundu',once,flush=True)
        veri_tak()
        komut(c,'cat /diskler/usb1p1/iz.txt',b'iz\n')
        print('USB_CIK 2 aynı depo yeniden bulundu',flush=True)
        c.key('shift',True)
        kaldir('ikinci')
        assert (1,1) not in agac()
        c.key('shift',False)
        print('USB_CIK 3 USB klavye çıkarıldı, PS/2 kullanılabilir',flush=True)
        q.call('device_add',{'driver':'usb-kbd','id':'kl2','bus':'x.0','port':'1.1'})
        ilk=c.tik();wait_for(p,lambda:c.tik()-ilk>=80)
        assert agac()[(1,1)]==3
        assert int.from_bytes(c.mem(c.symbols['kl_hid_indeksi'],4),'little',signed=True)>=0
        sayac=c.sayi('kl_rapor_sayisi')
        komut(c,'pwd',b'/ev\n')
        wait_for(p,lambda:c.sayi('kl_rapor_sayisi')>=sayac+8)
        print('USB_CIK 4 yeniden takılan klavyeden komut',flush=True)
        # Büyük dosya okunurken QEMU blok katmanında gerçek G/Ç tamamlanmasını bekle.
        surucu=next(a for a in q.call('query-block') if a.get('inserted',{}).get('node-name')=='geri')
        kimlik=surucu.get('qdev') or surucu['device']
        q.call('block_set_io_throttle',{'id':kimlik,'bps':0,'bps_rd':0,'bps_wr':0,'iops':0,'iops_rd':2,'iops_wr':0})
        q.call('trace-event-set-state',{'name':'scsi_req_parsed','enable':True})
        iz=w/'dalga12-qemu.log'
        text='cat /diskler/usb1p1/bin/sok.txt'
        for ch in text:
            name,shift=keys(ch)
            c.vurus(name,'shift' if shift else None)
        bas=iz.stat().st_size;ofs=ser.stat().st_size
        c.tus_gonder('ret',True)
        wait_for(p,lambda:b' command 40 dir ' in iz.read_bytes()[bas:],15)
        assert b'KABUK_HAZIR' not in ser.read_bytes()[ofs:]
        q.call('device_del',{'id':'depo2'})
        c.tus_gonder('ret',False)
        wait_for(p,lambda:b'KABUK_HAZIR' in ser.read_bytes()[ofs:],30)
        assert b'HATA' in ser.read_bytes()[ofs:],ser.read_bytes()[ofs:][-180:]
        print('USB_CIK 5 dosya okunurken çıkarıldı, kabuk geri geldi',flush=True)
        kaldir('h1')
        assert agac()=={}
        print('USB_CIK 6 hub ve alt aygıtları ayrıldı',flush=True)
        c.expected=c.output()
        c.shutdown()


if __name__=='__main__':kos(Path(sys.argv[1]).resolve())
