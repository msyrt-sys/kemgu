"""Sökme sırasında diski, klavyeyi ve hub alt ağacını gerçek QMP ile izle."""
from surec_elf import CODEGEN
from pathlib import Path
import os
import re
import struct
import subprocess
import sys
from time import monotonic

from ag_iki_konuk import hazir
from bekle import BeklemeAsimi, bekle
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from uefi_kabuk_kahin import keys
from usb_hub_kahin import envanter, hmp_agaci, kaldir, yuva_bekle
from yuklu_kahin import x86_kos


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


def veri_tak(c, disk):
    c.q.call('blockdev-add', {'node-name':'geri','driver':'raw','file':{'driver':'file','filename':str(disk)}})
    c.q.call('device_add', {'driver':'usb-storage','id':'depo2','drive':'geri','bus':'x.0','port':'1.2'})
    yuva_bekle(c)


def hazir_mi(tak, durum):
    hid, r, w, _ = durum
    return hid >= 0 if tak else hid < 0 and r is not None and r == w


def klavye_gecisi(c, tak, agac, aygit):
    """QEMU portunu, konuk seçimini ve ilk komutu ayrı ayrı gözle."""
    q = c.q
    bas = monotonic()
    if tak:
        q.call('device_add', {'driver':'usb-kbd', 'id':aygit, 'bus':'x.0', 'port':'1.1'})
    else:
        q.call('device_del', {'id':aygit})
    komut_sonu = monotonic()

    def port():
        if not tak and not any(e['event'] == 'DEVICE_DELETED' and
                               e['data'].get('device') == aygit for e in q.olaylar):
            if aygit in q.call('human-monitor-command', {'command-line':'info qtree'}):
                return 'sökülüyor'
        return hmp_agaci(q).get((1, 1))

    bekle('USB klavye portu 1.1', port, lambda tip: tip == (3 if tak else None),
          surec=c.p)
    port_sonu = monotonic()

    def durum():
        hid, = struct.unpack('<i', c.mem(c.symbols['kl_hid_indeksi'], 4))
        halka = c.sayi('ps2_irq_klavye')
        r, w = struct.unpack('<QQ', c.mem(halka, 16)) if halka else (None, None)
        return hid, r, w, c.tik()

    def hazir(d):
        return hazir_mi(tak, d)

    # Seçim değiştikten sonra da ilerleme gör. PS/2'de önceki olaylar
    # tüketilmeden ilk 'd' tuşunun halka tabanını alma.
    ilk = bekle('Konuk klavye seçimi', durum, hazir, surec=c.p)
    once = bekle('Klavye geçişinden sonra tık', durum,
                 lambda d: hazir(d) and d[3] > ilk[3], surec=c.p)
    konuk_sonu = monotonic()
    print(f'G56 tak={int(tak)} qmp={komut_sonu-bas:.4f} port={port_sonu-komut_sonu:.4f} '
          f'konuk={konuk_sonu-port_sonu:.4f} önce={once}', flush=True)
    try:
        rapor = agac()
    except BeklemeAsimi as hata:
        if c.p.poll() is None:
            print(f'G56 adım={hata.ad} önce={once} sonra={durum()}', flush=True)
        raise
    assert rapor.get((1, 1)) == (3 if tak else None), rapor
    print(f'G56 tak={int(tak)} donanim={monotonic()-konuk_sonu:.4f} sonra={durum()}', flush=True)


def acik_dosya(kok, dosyalar):
    w = hazir(kok, 'fd')
    usb,nvme,sata = imajlar(w, dosyalar)
    with boot(w,usb[0],nvme,sata,acilis='nvme',hub_derinligi=1,
              ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = SurecConsole(w,q,p,ser,disk='NVMe')
        ofs = ser.stat().st_size

        def fd_geldi(etiket):
            ham = ser.read_bytes()[ofs:]
            if etiket in ham:
                return True
            assert not ham.endswith(b'KABUK_HAZIR\n'), ham
            return False

        c.input('calistir /ev/bin/usbfd.elf usb0p1 usb1p1')
        wait_for(p,lambda:fd_geldi(b'USB FD ACIK\n'))
        kaldir(c,'bellek')
        c.vurus('r')
        wait_for(p,lambda:fd_geldi(b'USB FD SOKULDU EIO\n'))
        veri_tak(c,nvme.disk)
        c.vurus('n')
        wait_for(p,lambda:ser.read_bytes()[ofs:].endswith(b'KABUK_HAZIR\n'))
        fd_sonucu = ser.read_bytes()[ofs:]
        assert b'USB FD YENI OK\n' in fd_sonucu, fd_sonucu
        assert re.search(rb'^\[usbfd\.elf pid=\d+ cikis=0\]$',fd_sonucu,re.M), fd_sonucu
        print('USB_CIK açık fd: çıkarma EIO, eski fd yeniden takmada EIO, yeni fd başarılı',flush=True)
        c.expected = c.output()
        c.shutdown()


def kos(kok):
    w=hazir(kok,'cik')
    konuk = w/'usbfd.elf'
    subprocess.run(['python3', 'tests/qemu/surec_elf.py', str(konuk), '--kaynak',
                    'tests/drivers/usb/usb_fd_konuk.kem', '--derleyici',
                    CODEGEN], check=True)
    dosyalar = {'sok.txt':b'usb veri\n'*4096, 'usbfd.elf':konuk.read_bytes()}
    usb,nvme,sata=imajlar(w,dosyalar)
    with boot(w,usb[0],nvme,sata,acilis='nvme',hub_derinligi=1,klavye='ps2',
              ag_aygitlari=['-nic','none','-device','usb-kbd,id=ikinci,bus=x.0,port=1.1']) as (q,p,ser):
        c=SurecConsole(w,q,p,ser,disk='NVMe')
        def agac():
            c.expected=c.output()
            rapor=envanter(c)
            assert rapor==hmp_agaci(q),rapor
            return rapor
        komut(c,'bagla --yazilabilir usb0p1',b'KABUK_HAZIR')
        komut(c,'yaz /diskler/usb0p1/iz.txt iz',b'KABUK_HAZIR')
        once=nvme.read()[65]&1
        kaldir(c,'bellek')
        assert once==1 and nvme.read()[65]&1==once
        komut(c,'cat /diskler/usb0p1/iz.txt',b'usb bellek cikarildi')
        print('USB_CIK 1 boşta depo, kirli bit korundu',once,flush=True)
        veri_tak(c,nvme.disk)
        komut(c,'cat /diskler/usb1p1/iz.txt',b'iz\n')
        print('USB_CIK 2 aynı depo yeniden bulundu',flush=True)
        aygit = 'ikinci'
        adet = int(os.environ.get('KEMGU_USB_TUR', '1'))
        if adet < 1:
            raise ValueError('En az bir klavye ve fare turu gerekli')
        for tur in range(1, adet+1):
            c.key('shift',True)
            klavye_gecisi(c, False, agac, aygit)
            c.key('shift',False)
            print('USB_CIK 3 USB klavye çıkarıldı, PS/2 kullanılabilir',flush=True)
            aygit = f'klavye{tur}x'
            klavye_gecisi(c, True, agac, aygit)
            assert int.from_bytes(c.mem(c.symbols['kl_hid_indeksi'],4),'little',signed=True)>=0
            sayac=c.sayi('kl_rapor_sayisi')
            cevap = komut(c,'pwd',b'/ev\n')
            assert cevap.count(b'/ev\n') == 1, cevap
            wait_for(p,lambda:c.sayi('kl_rapor_sayisi')>=sayac+8)
            print('USB_CIK 4 yeniden takılan klavyeden komut',flush=True)

            fare = f'fare{tur}x'
            q.call('device_add', {'driver':'usb-mouse','id':fare,'bus':'x.0','port':'1.3'})
            wait_for(p, lambda: hmp_agaci(q).get((1,3)) == 3 and
                     struct.unpack('<i', c.mem(c.symbols['bh_fare_indeks'], 4))[0] >= 0)
            assert agac()[(1,3)]==3
            ofs = ser.stat().st_size
            c.input('calistir /ev/bin/usbfd.elf')
            wait_for(p,lambda:b'USB FARE BEKLIYOR\n' in ser.read_bytes()[ofs:])
            q.call('input-send-event',{'events':[{'type':'rel','data':{'axis':'x','value':12}}]})
            wait_for(p,lambda:ser.read_bytes()[ofs:].endswith(b'KABUK_HAZIR\n'))
            hareket = ser.read_bytes()[ofs:]
            assert b'USB FARE HAREKET\n' in hareket, hareket
            kaldir(c,fare)
            assert (1,3) not in agac()
            print('USB_CIK fare: takma, hareket, çıkarma',flush=True)

            print(f'USB109 {tur}/{adet} PS/2, HID ve fare OK', flush=True)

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
        kaldir(c,'h1')
        assert agac()=={}
        print('USB_CIK 6 hub ve alt aygıtları ayrıldı',flush=True)
        c.expected=c.output()
        c.shutdown()
        # Açılış diskinin sıradan veri bölümü salt okunur kalmalı.
        assert b'BOLUM RET ' not in ser.read_bytes()
    acik_dosya(kok,dosyalar)


def tus_bekleme_asimi(hata):
    return (isinstance(hata, BeklemeAsimi) and hata.kod is None
            and hata.ad.startswith('Tüketilen tuş '))


if __name__=='__main__':
    x86_kos(Path(sys.argv[1]).resolve(), kos, tus_bekleme_asimi)
