"""OVMF + üç disk. ELF, bölüm kimliği, seri/GOP ve host disk baytları ölçülür."""
from bekle import bekle, qmp_baglan, tik_bekle, vcpu_saati
from contextlib import contextmanager
from datetime import datetime, timedelta
from hashlib import file_digest, sha256
from pathlib import Path
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import time

from dalga12_imaj import images, gpt, DATA, KEMGU
from fat_yazici import MERHABA
from hizlandirici import ayarla
from psf_kahin import screendump, kabuk_goruntu, karsilastir
from uefi_kabuk_kahin import keys

RTC = datetime(2026,7,14,9,42)


class QmpKapandi(AssertionError):
    pass


class Qmp:
    def __init__(self, f, reader):
        self.f = f
        self.reader = reader
        self.olaylar = []
        assert 'QMP' in self.response(greeting=True)
        self.call('qmp_capabilities')

    def response(self, greeting=False):
        while True:
            line = self.reader.readline()
            if not line:
                raise QmpKapandi('QMP kapandı')
            reply = json.loads(line)
            if 'event' in reply:
                self.olaylar.append(reply)
                continue
            assert 'error' not in reply, reply
            if greeting or 'return' in reply:
                return reply if greeting else reply['return']

    def call(self, command, arguments=None):
        self.f.write(json.dumps({'execute':command,'arguments':arguments or {}}).encode()+b'\n')
        return self.response()


def wait_for(proc, fn, seconds=15, **izle):
    kod = getattr(fn, '__code__', None)
    ad = getattr(fn, '__qualname__', repr(fn))
    if kod is not None: ad = f'{Path(kod.co_filename).name}:{kod.co_firstlineno} {ad}'
    return bekle(ad, fn, sure=seconds, surec=proc, **izle)


@contextmanager
def boot(w, usb, nvme, sata, usb2=None, *, klavye="usb", fare="ps2",
         acilis="usb", ram="256M", xhci=True, sata_takili=True, nvme_takili=True, nvme_ns=True, klavye_izi=False, i8042=True, pci_topolojisi="duz", disk_hatasi=None, hub_derinligi=0, debug_cikis=True, yalniz_firmware_diski=False, ag_aygitlari=(), smp=None,
         usb_denetleyici="qemu-xhci", usb_depo_kok=False, yeniden_ac=False, makine_turu=None,
         seri_var=True, gop_coz=None, firmware_yaninda_disk=False, rtc_baslangic=RTC,
         cpu_modeli=None, vars_kopyasi=None, boot_indeksi=True, kapaninca_dur=False, seri_baglanti=False, qemu_ek=(), baslatma=None, seri_stdio=False):
    path = w/'dalga12.sock'
    path.unlink(missing_ok=True)
    ser = w/'dalga12.seri'
    ser.unlink(missing_ok=True)
    seri_yolu=w/'dalga12-uart.sock'
    seri_yolu.unlink(missing_ok=True)
    if vars_kopyasi is None:
        vars_kopyasi = w/'dalga12-vars.fd'
        shutil.copy('/usr/share/OVMF/OVMF_VARS_4M.fd',vars_kopyasi)
    aygitlar = {"usb": usb.disk, "nvme": nvme.disk, "sata": sata.disk}
    aygitlar["usb"], aygitlar[acilis] = aygitlar[acilis], usb.disk
    if gop_coz:
        from ovmf_gop_kipi import gop_kipi
        gop_kipi(w/'dalga12-vars.fd',gop_coz)
    if makine_turu=='pc' and pci_topolojisi=='duz':
        pci_topolojisi='cf8'
    makine = 'pc' if pci_topolojisi == 'cf8' else 'q35'
    if not i8042:
        makine += ',i8042=off'
    cmd = ['qemu-system-x86_64','-M',makine,'-m',ram,'-vga','std','-display','none','-no-reboot',
           '-drive','if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd',
           '-drive',f'if=pflash,format=raw,file={vars_kopyasi}',
           '-qmp',f'unix:{path},server=on,wait=off',
           '-rtc',f'base={rtc_baslangic.isoformat()},clock=vm']
    if seri_stdio:
        cmd.extend(['-monitor', 'none', '-serial', 'stdio'])
    elif seri_baglanti:
        cmd.extend(['-chardev',f'socket,id=uart,path={seri_yolu},server=on,wait=off,logfile={ser}',
                    '-serial','chardev:uart'])
    else:
        cmd.extend(['-serial',f'file:{ser}' if seri_var else 'none'])
    if cpu_modeli:
        cmd.extend(['-cpu', cpu_modeli])
    if yeniden_ac:
        cmd.remove('-no-reboot')
    if kapaninca_dur:
        cmd.append('-no-shutdown')
    if smp is None:
        smp = int(os.environ.get('KEMGU_QEMU_SMP', '1'))
    if smp != 1:
        cmd.extend(['-smp', str(smp), '-accel', 'tcg,thread=multi'])
    _, cmd[1:] = ayarla('x86_64', cmd[1:])
    if debug_cikis:
        cmd.extend(['-device','isa-debug-exit,iobase=0xf4,iosize=0x04'])
    if klavye_izi:
        cmd.extend(['-trace', 'enable=ps2_set_ledstate',
                    '-trace', 'enable=ps2_write_keyboard'])
    if not sata_takili:
        cmd.append('-nodefaults')
    hub_yolu = '.'.join(['1']*hub_derinligi)
    def alt_port(n):
        return f',port={hub_yolu}.{n}' if hub_yolu else ''
    if xhci:
        cmd.extend(['-device',f'{usb_denetleyici},id=x'])
        for i in range(hub_derinligi):
            port = '.'.join(['1']*(i+1))
            cmd.extend(['-device',f'usb-hub,id=h{i+1},bus=x.0,port={port},ports=4,port-power=on'])
        if klavye == 'usb':
            aygit = 'usb-kbd,bus=x.0'+alt_port(1)
            if klavye_izi:
                aygit += f',pcap={w}/klavye.pcap'
            cmd.extend(['-device',aygit])
    nvme_aygiti = 'nvme,serial=dalga12'
    sata_aygiti = 'ide-hd,bus=ide.0'
    if pci_topolojisi == 'kok':
        cmd.extend(['-device', 'pcie-root-port,id=rp1,chassis=1',
                    '-device', 'pcie-root-port,id=rp2,chassis=2',
                    '-device', 'ich9-ahci,id=harici,bus=rp2'])
        nvme_aygiti += ',bus=rp1'
        sata_aygiti = 'ide-hd,bus=harici.0'
    elif pci_topolojisi == 'kopru':
        cmd.extend(['-device', 'pcie-pci-bridge,id=cevir',
                    '-device', 'pci-bridge,id=alt,chassis_nr=2,bus=cevir',
                    '-device', 'ich9-ahci,id=harici,bus=alt'])
        nvme_aygiti += ',bus=alt'
        sata_aygiti = 'ide-hd,bus=harici.0'
    elif pci_topolojisi == 'cf8':
        cmd.extend(['-device', 'ich9-ahci,id=harici'])
        sata_aygiti = 'ide-hd,bus=harici.0'
    elif pci_topolojisi != 'duz':
        raise ValueError(pci_topolojisi)
    cmd.extend(ag_aygitlari)
    cmd.extend(qemu_ek)
    if yalniz_firmware_diski:
        # OVMF çekirdeği SCSI'den yükler. Kabuk bu taşıyıcıya sürücü bağlamaz.
        cmd.extend(['-drive', f'if=none,id=ddevir,format=raw,file={usb.disk}',
                    '-device','virtio-scsi-pci,id=scsi',
                    '-device','scsi-hd,id=devir,drive=ddevir,bus=scsi.0,bootindex=1'])
    for ad, aygit in [('usb','usb-storage,id=bellek,bus=x.0'+(',port=2' if usb_depo_kok else alt_port(2))), ('nvme',nvme_aygiti), ('sata',sata_aygiti)]:
        if yalniz_firmware_diski and (not firmware_yaninda_disk or ad=='usb'):
            continue
        if (ad == 'usb' and not xhci) or (ad == 'sata' and not sata_takili):
            continue
        if ad == 'nvme' and not nvme_takili:
            continue
        if ad == 'nvme' and not nvme_ns:
            cmd.extend(['-device',aygit])
            continue
        ek = ',bootindex=1' if ad == acilis and boot_indeksi else ''
        surucu = f'if=none,id=d{ad},format=raw,file={aygitlar[ad]}'
        if disk_hatasi and disk_hatasi[0] == ad:
            surucu = f'if=none,id=d{ad},driver=blkdebug,config={disk_hatasi[1]},image.driver=file,image.filename={aygitlar[ad]}'
            if ad == 'usb':
                cmd.extend(['-trace','enable=scsi_req_parsed'])
        cmd.extend(['-drive',surucu,
                    '-device',f'{aygit},drive=d{ad}{ek}'])
    if fare == "usb":
        cmd.extend(["-device", "usb-mouse,bus=x.0"+alt_port(3)])
    if usb2:
        cmd.extend(['-drive',f'if=none,id=u2,format=raw,file={usb2.disk}',
                    '-device','usb-storage,bus=x.0,drive=u2'])
    with (w/'dalga12-qemu.log').open('w') as err:
        if baslatma is not None:
            baslatma()
        if seri_stdio:
            # QEMU, tüketicisi sıra bekleyen dolu Unix soketinde bayt düşürebilir.
            with ser.open('wb') as cikti:
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=cikti, stderr=err)
        else:
            proc = subprocess.Popen(cmd,stdout=err,stderr=err)
        try:
            with qmp_baglan(path,proc,sure=15) as sock:
                with sock.makefile('wb', buffering=0) as f, sock.makefile('rb') as reader:
                    q = Qmp(f, reader)
                    if smp != 1 or os.environ.get('KEMGU_QEMU_SMP'):
                        # Her seçilmiş koşumda sayıyı ve MTTCG iş parçacıklarını hosttan oku.
                        cpular = q.call('query-cpus-fast')
                        assert sorted(c['cpu-index'] for c in cpular) == list(range(smp))
                        tid = {c['thread-id'] for c in cpular}
                        assert len(tid) == smp and min(tid) > 0
                        print(f'QMP SMP={smp} thread-id={sorted(tid)}', flush=True)
                    yield q,proc,ser
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            if seri_stdio:
                proc.stdin.close()


def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def ovmf_yeniden_esle(w, veri):
    """Hub arkasındaki disk OVMF kabuğundan SONRA sayılırsa `startup.nsh` bulunmaz ve kabuk istemde kalır (KVM'de ölçüldü: 0/8).
    İstemdeki kabuğa haritayı yenilet ve aynı betiği çalıştır. Soket hemen kapanır: okunmayan dolu soket konuğu durdurur."""
    if not veri.rstrip().endswith((b'Shell>', b'Shell> \x1b[0m\x1b[37m\x1b[40m')):
        return False
    with socket.socket(socket.AF_UNIX) as uart:
        uart.settimeout(5)
        uart.connect(str(w/'dalga12-uart.sock'))
        for harf in b'map -r\rfs0:\\startup.nsh\r':
            uart.sendall(bytes([harf]))
            time.sleep(0.02)
    return True


class Console:
    def __init__(self, w, q, p, ser, *, disk="USB", acilis_cikti=b""):
        self.w, self.q, self.p, self.ser = w,q,p,ser
        try:
            self.acilis_saati = vcpu_saati(q)
            bas = time.monotonic()
            ilk_cpu = self.acilis_saati()
            boy=-1
            son=ilk_cpu
            esleme=-1
            def kabuk_hazir():
                nonlocal boy,son,esleme
                veri=ser.read_bytes() if ser.exists() else b''
                if len(veri)!=boy:
                    boy=len(veri)
                    son=self.acilis_saati()
                elif boy!=esleme and self.acilis_saati()-son>0.5 and (w/'dalga12-uart.sock').exists():
                    if ovmf_yeniden_esle(w,veri):
                        esleme=boy
                # [D-906] G37b: durma dedektörü seri BAŞLADIKTAN sonra işler (çekirdek koşuyor). İlk bayttan
                # önceki evre firmware'dir (OVMF seriye yazmaz); ölçüldü: yüksüz ilk bayt ~2,4 sn, 60 süreç/20
                # çekirdekte 7-12 sn → 15 sn penceresi boş evreyi de sayınca SAHTE kırmızı (`AssertionError('')`).
                # Duraklama vCPU süresidir. Duran VM için bekle ayrıca duvar saatini sınırlar.
                assert boy==0 or self.acilis_saati()-son<15, 'Açılışta seri 15 sn ilerlemedi'
                return b'KABUK_HAZIR\n' in veri
            start=wait_for(p,kabuk_hazir,45,saat=self.acilis_saati,bildirim=ser)
            print(f'KABUK_HAZIR konak={time.monotonic()-bas:.3f} vCPU={self.acilis_saati()-ilk_cpu:.3f} sn', flush=True)
        except AssertionError as exc:
            metin=ser.read_text(encoding='utf-8',errors='replace') if ser.exists() else ''
            # [D-906] boş seri = firmware/EFI evresi (çekirdek hiç yazmadı); eskiden `AssertionError('')` idi.
            raise AssertionError(metin or 'Açılışta seri çıktı YOK (firmware/EFI evresi; ilk bayt gelmedi): '+str(exc)) from exc
        assert start
        self.marker = b'KEMGU-OS kabuk v0\n'
        self.expected = self.marker+(f'DISK {disk}\n'.encode() if disk else b'')+acilis_cikti+b'KABUK_HAZIR\n'
        self.akis = self.expected.decode()
        assert self.output() == self.expected, self.output()
        schema = q.call('query-qmp-schema')
        self.qcodes = next({m['name'] for m in v['members']} for v in schema
                           if any(m.get('name')=='apostrophe' for m in v.get('members',[])))
        self.symbols = {l.split()[-1]:int(l.split()[0],16) for l in
                        subprocess.check_output(['nm','-n',str(w/'k.elf')],text=True).splitlines()
                        if len(l.split())==3}

    def output(self):
        s = self.ser.read_bytes()
        assert s.count(b'KEMGU-OS UEFI\n')==1
        return s[s.index(self.marker):]

    def mem(self,address,length):
        path = self.w/'dalga12-ram.bin'
        self.q.call('pmemsave',dict(val=address,size=length,filename=str(path)))
        return path.read_bytes()

    def heap(self):
        return int.from_bytes(self.mem(self.symbols['kem_bump'],8),'little')-self.symbols['__heap_start']

    def input(self,text):
        tr={'ü':('bracket_right',False),'ö':('comma',False),'-':('equal',False)}
        for c in text+'\n':
            k, shifted = tr[c] if c in tr else keys(c)
            assert k in self.qcodes,k
            self.vurus(k,'shift' if shifted else None)

    def tus_gonder(self, ad, bas):
        assert ad in self.qcodes, ad
        self.q.call('input-send-event', {'events': [dict(type='key', data=dict(
            down=bas, key=dict(type='qcode', data=ad)))]})

    def vurus(self, ad, *degistiriciler):
        # Birleşik tuşlarda bırakmayı QEMU sanal saatine kur. Yüklü konakta
        # iki QMP çağrısı arasındaki gecikme tekrarı tetikleyebiliyor.
        tuslar=[t for t in degistiriciler if t]+[ad]
        assert all(t in self.qcodes for t in tuslar)
        def say(ad,n=8):
            return int.from_bytes(self.mem(self.symbols[ad],n),'little')
        usb=say('kl_hid_indeksi',4)<0x80000000
        if usb:
            kayit=say('bh_kayitlar')
            def baslangic_raporu():
                rapor=self.mem(kayit+56,8)
                # Boot klavyesinin 0x28 kullanımı Enter. Önceki komutun
                # bırakmasını beklerken elle basılı tutulan AltGr vb. korunur.
                return rapor if 0x28 not in rapor[2:] else None
            once=bekle('Önceki Enter bırakıldı',baslangic_raporu,sure=8,surec=self.p,aralik=.002)
            sayac=say('kl_rapor_sayisi')
            def alindi():
                # Ön planda uzun CPU işi başlatan Enter'ın bırakma raporunu
                # kabuk ancak işi tamamladıktan sonra tüketebilir.
                artis=say('kl_rapor_sayisi')-sayac
                return artis>=1 if ad=='ret' else artis>=2 and self.mem(kayit+56,8)==once
        else:
            halka=say('ps2_irq_klavye')
            def konum():
                return struct.unpack('<QQ',self.mem(halka,16))
            ilk=konum()[1]
            def alindi():
                r,w=konum()
                # Enter komutu başlattıktan sonra tüketici bilerek bekleyebilir
                # (girdisay). Donanımın bırakma baytını yayımlaması yeterlidir.
                return (ad=='ret' or r==w) and (w-ilk)%1024>=2*len(tuslar)
        # Bırakmayı konak iki QMP isteği arasında beklerken de QEMU yapsın.
        # Tek HID karakterinde kısa darbe yeterli. Başarı için yine konukta
        # hem basma hem bırakma raporu ve ilk durumun dönüşü gerekli.
        sade = usb and len(tuslar)==1 and len(ad)==1 and once==bytes(8)
        self.q.call('send-key', {'keys': [dict(type='qcode', data=t) for t in tuslar],
                                 'hold-time': 2 if sade else 12})
        bekle('Tüketilen tuş '+ad,alindi,sure=8,surec=self.p,aralik=.002,saat=self.acilis_saati)

    def tik(self):
        return int.from_bytes(self.mem(self.symbols['kap_lapic_tik'], 8), 'little')

    def key(self, ad, bas):
        # USB ana bilgisayarı iki ayrı QMP olayını konuk HID raporunda
        # birleştirebilir. Önceki raporun fiziksel DMA tamponuna ulaşmasını bekle.
        secim = self.symbols.get('kl_hid_indeksi')
        if secim and int.from_bytes(self.mem(secim, 4), 'little', signed=True) >= 0:
            def tampon():
                kayit = int.from_bytes(self.mem(self.symbols['bh_kayitlar'], 8), 'little')
                if kayit:
                    baslik = self.mem(kayit+32, 32)
                    adres = int.from_bytes(baslik[:8], 'little')
                    if adres:
                        return kayit, adres, baslik[24:]
            kayit, adres, once = bekle('USB klavye DMA tamponu', tampon, sure=8, surec=self.p)
            self.tus_gonder(ad, bas)
            bekle(f"HID {ad} {'bas' if bas else 'bırak'}",
                  lambda: self.mem(kayit+56, 8),
                  lambda rapor: rapor != once and rapor == self.mem(adres, 8),
                  sure=8, aralik=.002, surec=self.p)
        else:
            self.tus_gonder(ad, bas)
            tik_bekle(self.tik, surec=self.p)

    def komut_bekle(self, dene):
        return wait_for(self.p, dene, bildirim=self.ser, ilerleme=lambda _: self.ser.stat().st_size,
                        saat=getattr(self, 'komut_saati', time.monotonic))

    def ayna_kaydet(self):
        taban=int.from_bytes(self.mem(self.symbols['EKRAN_AYNA_TABAN'],8),'little')
        ayna=self.mem(taban,4096).rstrip(b'\0')
        (self.w/'komut-ayna.bin').write_bytes(ayna)
        return ayna

    def run(self,text,out=b''):
        before = self.heap()
        self.input(text)
        prompt=b'KABUK_HAZIR\n'
        if callable(out):
            def measured():
                tail=self.output()[len(self.expected):]
                return tail if tail.endswith(prompt) else None
            tail=self.komut_bekle(measured)
            try:
                out(tail[:-len(prompt)])
            except AssertionError as hata:
                # Seri çıktı kabuğa gerçekten ulaşan komutu içermiyor.
                try:
                    self.ayna_kaydet()
                except (KeyError, OSError, EOFError, AssertionError) as neden:
                    hata.add_note(f'Komut aynası alınamadı: {neden}')
                raise
        else:
            tail=out+prompt
        self.expected += tail
        self.akis += '> '+text+'\n'+tail.decode()
        def matches():
            actual=self.output()
            if not self.expected.startswith(actual):
                ayna=self.ayna_kaydet()
                raise AssertionError((text, actual[-320:], self.expected[-320:], ayna[-320:]))
            return actual==self.expected
        self.komut_bekle(matches)
        after=self.heap()
        assert before<=after<28*1024**2, (text,before,after)
        print(f'HEAP {text!r} +{after-before} toplam={after}',flush=True)

    def shutdown(self):
        for harf in 'kapat':
            self.vurus(harf)
        # Bu basış S5'i başlatır. Aygıt sökülürken tuş bırakma veya pmemsave isteme.
        try:
            self.tus_gonder('ret', True)
        except (BrokenPipeError, ConnectionResetError, QmpKapandi):
            pass
        try:
            kod = self.p.wait(timeout=5)
        except subprocess.TimeoutExpired as hata:
            # Matris sonraki hücrede seri dosyasını yeniler. Hatanın ait olduğu açılışı kaydet.
            son = self.ser.read_bytes()[-230:].decode('utf-8', 'replace')
            raise AssertionError(f'S5 için 5 sn doldu. Son konuk çıktısı {son!r}') from hata
        assert kod == 0, ('S5 QEMU çıkışı', kod, self.output()[-400:])
        assert self.output()==self.expected+'Sistem kapatılıyor.\n'.encode(), (self.output()[-500:],self.expected[-500:])

    def screen(self):
        def exact():
            w,h,pixels=screendump(self.q.f,self.w/'dalga12.ppm',self.q.response)
            expected=kabuk_goruntu(self.akis,'',gen=w,yuk=h)
            exact.fark=karsilastir(pixels,expected,w)
            return exact.fark[0]==0
        try:
            wait_for(self.p,exact)
        except AssertionError as e:
            raise AssertionError(("kabuk ekranı farklı",getattr(exact,"fark",None))) from e


def check_identity(c,part):
    raw=c.ser.read_bytes()
    addr=int(re.search(rb'BILGI_ADRES (\d+)',raw)[1])
    info=c.mem(addr,248)
    assert struct.unpack_from('<QQ',info,8)==(192,1)
    assert struct.unpack_from('<QQQ',info,176)==(192,56,1),info[176:]
    typ,sub,len_,number,beg,count,sig,fmt,kind=struct.unpack_from('<BBHIQQ16sBB',info,200)
    assert (typ,sub,len_,number,beg,count,fmt,kind)==(4,1,42,part.no,part.start,part.count,part.kind,part.kind)
    assert sig[:len(part.sig)]==part.sig
    assert b'ACILIS_BOLUMU /diskler/usb0p1\n' in raw,raw[-500:]
    print('EFI_HD',kind,number,beg,count,sig.hex(),flush=True)


def run(w,mode):
    usb,nvme,sata=images(w,mode)
    from dalga12_imaj import veri_haricinde_ozet
    before={p.disk:sha(p.disk) for p in (nvme,sata)}
    korunan=veri_haricinde_ozet(usb[1]) if mode=='gpt' else None
    if mode == 'mbr':
        from dalga12_fat import Fat
        def dosyalar(fat, yol=''):
            sonuc = {}
            for ad, (_, _, dizin) in (fat.get(yol) if yol else fat.directory(fat.root)).items():
                tam = yol+'/'+ad
                if ad in ('.','..'):
                    continue
                if dizin:
                    sonuc.update(dosyalar(fat,tam))
                else:
                    sonuc[tam] = sha256(fat.get(tam)).digest()
            return sonuc
        ilk = dosyalar(Fat(usb[0].read()))
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=Console(w,q,p,ser)
        if mode == 'mbr':
            # Yazılabilir açılış kökünde tek ek dosya donanım raporudur.
            fat = Fat(usb[0].read())
            son = dosyalar(fat)
            assert son.pop('/donanim.txt') == sha256(fat.get('/donanim.txt')).digest()
            assert son == ilk and b'PCI ' in fat.get('/donanim.txt')
            fsck(w,usb[0],'donanim-acilis')
            before[usb[0].disk] = sha(usb[0].disk)
        check_identity(c,usb[0])
        c.run('cat /merhaba.txt',MERHABA+b'\n')
        c.run('cat /diskler/nvme0p1/merhaba.txt',MERHABA+b'\n')
        c.run('cat /diskler/sata0p1/merhaba.txt',MERHABA+b'\n')
        expected=b'/diskler/nvme0p1 salt okunur\n/diskler/sata0p1 salt okunur\n'
        expected+= b'/diskler/usb0p1 ESP salt okunur kok\n/diskler/usb0p2 yazilabilir\n' if mode=='gpt' else b'/diskler/usb0p1 yazilabilir kok\n'
        c.run('diskler',expected)
        if mode=='gpt':
            c.run('bagla --yazilabilir usb0p1',b'HATA ESP salt okunur\n')
        c.screen()
        q.call('quit')
        assert p.wait(timeout=5)==0
    assert before=={d:sha(d) for d in before}
    if korunan is not None:
        assert veri_haricinde_ozet(usb[1])==korunan
    print(f'DALGA12_BAG_OK {mode}: üç disk, EFI kimliği, tam seri/GOP, SHA256 aynı',flush=True)


def check_rtc(raw):
    dt=datetime.strptime(raw.decode(),'%Y-%m-%d %H:%M:%S\n')
    assert RTC<=dt<RTC+timedelta(minutes=3),dt
    print('RTC',dt.isoformat(),flush=True)


def check_stamp(fat,path):
    tenth,ctime,cdate,adate,mtime,mdate=fat.timestamp(path)
    assert mdate==cdate==adate
    assert mtime==ctime and tenth in (0,100)
    dt=datetime(1980+(cdate>>9),(cdate>>5)&15,cdate&31,
                ctime>>11,(ctime>>5)&63,(ctime&31)*2+tenth//100)
    assert RTC<=dt<RTC+timedelta(minutes=3),dt
    print('FAT_RTC',path,dt.isoformat(),flush=True)


def fsck(w,part,suffix,dirty=False):
    # [D-903] `fsck.fat` (dosfstools) her konakta yok (Windows CI: imaj kurulumu `usb14_imaj.py` bu yardımcıyı
    # QEMU'suz çağırır ve FileNotFoundError ile düşüyordu, #368). Yoksa AÇIKÇA bildir; sessiz geçme yok.
    if shutil.which('fsck.fat') is None:
        print(f'FSCK {suffix} ATLANDI (fsck.fat yok)',flush=True)
        return
    volume=w/f'dalga12-{suffix}.fat'
    volume.write_bytes(part.read())
    p=subprocess.run(['fsck.fat','-n',str(volume)],capture_output=True,text=True)
    (w/f'dalga12-{suffix}.fsck.log').write_text(p.stdout+p.stderr,encoding='utf-8')
    assert p.returncode==int(dirty), (suffix,p.returncode,p.stdout,p.stderr)
    if dirty:
        assert 'Dirty bit is set' in p.stdout,p.stdout
    print(f'FSCK {suffix} rc={p.returncode}',flush=True)
    volume.unlink()


def write_matrix(w,mode):
    from dalga12_fat import Fat
    usb,nvme,sata=images(w,mode)
    disk_hash={part.disk:sha(part.disk) for part in (nvme,sata)}
    esp_hash=sha256(usb[0].read()).digest() if mode=='gpt' else None
    written=usb[-1]
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=Console(w,q,p,ser)
        check_identity(c,usb[0])
        c.run('cat /merhaba.txt',MERHABA+b'\n')
        c.run('cat /diskler/nvme0p1/merhaba.txt',MERHABA+b'\n')
        c.run('cat /diskler/sata0p1/merhaba.txt',MERHABA+b'\n')
        expected=b'/diskler/nvme0p1 salt okunur\n/diskler/sata0p1 salt okunur\n'
        expected+=b'/diskler/usb0p1 ESP salt okunur kok\n/diskler/usb0p2 yazilabilir\n' if esp_hash else b'/diskler/usb0p1 yazilabilir kok\n'
        c.run('diskler',expected)
        if esp_hash:
            c.run('yaz /n.txt yasak',b'HATA ESP salt okunur\n')
            c.run('bagla --yazilabilir usb0p1',b'HATA ESP salt okunur\n')
        c.run('yaz /diskler/nvme0p1/x.txt yasak',b'HATA bolum salt okunur\n')
        if esp_hash:
            c.run('bagla --yazilabilir usb0p2')
            c.run('cd /diskler/usb0p2')
        c.run('mkdir çalışma')
        c.run('cd çalışma')
        c.run('saat',check_rtc)
        c.run('pwd',('/diskler/usb0p2/çalışma\n' if esp_hash else '/çalışma\n').encode())
        c.run('yaz günlük.txt Ağaç İş')
        c.run('cat günlük.txt','Ağaç İş\n'.encode())
        c.run('cp günlük.txt kopya.txt')
        c.run('mv kopya.txt taşınan.txt')
        c.run('cat taşınan.txt','Ağaç İş\n'.encode())
        c.run('sil taşınan.txt')
        c.run('cd ..')
        c.run('rmdir çalışma',b'HATA dizin bos degil\n')
        c.run('mkdir boş')
        c.run('rmdir boş')
        c.run('sync')
        assert disk_hash=={part.disk:sha(part.disk) for part in (nvme,sata)},'salt okunur disk değişti'
        if esp_hash:
            assert sha256(usb[0].read()).digest()==esp_hash,'ESP değişti'
        c.screen()
        c.run('bagla --yazilabilir nvme0p1',
              b'BOLUM RET nvme0 lba=2054 adet=1\nHATA ic disk salt okunur\n')
        q.call('quit')
        assert p.wait(timeout=5)==0
    assert sha(nvme.disk)==disk_hash[nvme.disk]
    # Olumlu iç disk yazımını aynı veriyle, ayrı ve izinli bir GPT'de sına.
    nvme, = gpt(w/'dalga12-kemgu.img', [(w/'dalga12-fs.fat',0,KEMGU)])
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=Console(w,q,p,ser)
        c.run('bagla --yazilabilir nvme0p1')
        c.run('yaz /diskler/nvme0p1/iç.txt Merhaba')
        c.run('sync')
        c.screen()
        q.call('quit')
        assert p.wait(timeout=5)==0
    assert sha(sata.disk)==disk_hash[sata.disk],'AHCI salt okunur disk değişti'
    if esp_hash:
        assert sha256(usb[0].read()).digest()==esp_hash,'ESP değişti'
    for i,part in enumerate([*usb,nvme,sata]):
        fsck(w,part,f'{mode}-{i}')
    outer=Fat(written.read())
    assert outer.get('/çalışma/günlük.txt')=='Ağaç İş'.encode()
    assert set(outer.get('/çalışma'))=={'.','..','günlük.txt'}
    assert 'boş' not in outer.directory(outer.root)
    assert outer.get('/merhaba.txt')==MERHABA
    check_stamp(outer,'/çalışma/günlük.txt')
    outer.verify_info()
    internal=Fat(nvme.read())
    assert internal.get('/iç.txt')==b'Merhaba'
    check_stamp(internal,'/iç.txt')
    internal.verify_info()
    assert Fat(sata.read()).get('/merhaba.txt')==MERHABA
    print(f'DALGA12_YAZ_OK {mode}: üç disk, koruma SHA256, tam seri/GOP, fsck, LFN ve baytlar',flush=True)


def interrupted(w):
    usb,nvme,sata=images(w,'mbr')
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=Console(w,q,p,ser)
        c.run('yaz kesik.txt kesinti')
        q.call('quit')
        assert p.wait(timeout=5)==0
    fsck(w,usb[0],'kesinti',dirty=True)
    # Aynı imaj yalnız kesinti ile yeniden açma arasındaki kanıt için korunur.
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=Console(w,q,p,ser)
        assert b'UYARI kirli FAT32 /diskler/usb0p1\n' in ser.read_bytes()
        c.run('cat kesik.txt',b'kesinti\n')
        c.run('sync')
        q.call('quit')
        assert p.wait(timeout=5)==0
    fsck(w,usb[0],'kesinti-sonra')
    print('DALGA12_KESINTI_OK: kirli uyarı, yeniden açılış ve sync',flush=True)


def multi_usb(w):
    from dalga12_fat import Fat
    usb,nvme,sata=images(w,'mbr')
    usb2,=gpt(w/'dalga12-usb2.img',[(w/'dalga12-fs.fat',0,DATA)])
    with boot(w,usb[0],nvme,sata,usb2) as (q,p,ser):
        c=Console(w,q,p,ser)
        check_identity(c,usb[0])
        c.run('cat /diskler/usb1p1/merhaba.txt',MERHABA+b'\n')
        def surum():
            return int.from_bytes(c.mem(c.symbols['kd_icerik_surumu'],8),'little')
        once=surum()
        c.run('bagla --yazilabilir usb1p1')
        assert surum()==once+1
        c.run('bagla --yazilabilir usb1p1')
        assert surum()==once+1
        print(f'x86 yazılabilir bağlama QMP nesli {once} → {surum()}, ikinci istek sabit')
        c.run('yaz /diskler/usb1p1/ikinci.txt ikinci')
        c.run('yaz ilk.txt birinci')
        c.run('cat /diskler/usb1p1/ikinci.txt',b'ikinci\n')
        c.screen()
        c.shutdown()
    fsck(w,usb[0],'cok-usb-ilk')
    fsck(w,usb2,'cok-usb-ikinci')
    assert Fat(usb[0].read()).get('/ilk.txt')==b'birinci'
    assert Fat(usb2.read()).get('/ikinci.txt')==b'ikinci'
    print('DALGA12_COK_USB_OK: iki BOT ve USB HID aynı xHCI halkasında',flush=True)


def prove(w,kind):
    if kind=='multi':
        multi_usb(w)
        print('DALGA12_KANIT OK multi',flush=True)
        return
    from dalga12_fat import Fat
    mode='gpt' if kind in ('identity','esp') else 'mbr'
    usb,nvme,sata=images(w,mode)
    head=usb[0]
    initial=sha256(head.read()).hexdigest()
    with boot(w,head,nvme,sata) as (q,p,ser):
        if kind=='identity':
            wait_for(p,lambda: ser.exists() and b'KABUK_HAZIR\n' in ser.read_bytes())
            raw=ser.read_bytes()
            assert b'ACILIS_BOLUMU /diskler/usb0p1\n' in raw, ('kimlik eşleşmedi',raw[-350:])
        c=Console(w,q,p,ser)
        check_identity(c,head)
        if kind=='esp':
            try:
                c.run('yaz /n.txt yasak',b'HATA ESP salt okunur\n')
            finally:
                current=sha256(head.read()).hexdigest()
                assert current==initial, ('ESP SHA256 değişti',initial,current)
        else:
            c.run('yaz günlük.txt denetim')
            c.run('sync')
        q.call('quit')
        assert p.wait(timeout=5)==0
    if mode=='mbr':
        errors=[]
        try:
            fsck(w,head,'islem')
        except AssertionError as exc:
            errors.append(('fsck',str(exc)))
        try:
            result=Fat(head.read())
            assert result.get('/günlük.txt')==b'denetim'
            if kind=='clock':
                try:
                    check_stamp(result,'/günlük.txt')
                except AssertionError as exc:
                    raise AssertionError(('FAT RTC damgası',str(exc))) from exc
        except (AssertionError,KeyError) as exc:
            errors.append(('Python FAT okuyucu',str(exc)))
        assert not errors,errors
    print(f'DALGA12_KANIT OK {kind}',flush=True)


if __name__=='__main__':
    w=Path(sys.argv[1]).resolve()
    if os.getenv('DALGA12_YALNIZ_COK_USB')=='1':
        multi_usb(w)
        sys.exit(0)
    if proof:=os.getenv('DALGA12_KANIT'):
        prove(w,proof)
        sys.exit(0)
    suite=write_matrix if os.getenv('DALGA12_YAZ')=='1' else run
    for _ in range(int(os.getenv('DALGA12_TEKRAR','1'))):
        for mode in os.getenv('DALGA12_TURLER','gpt mbr').split():
            suite(w,mode)
    if os.getenv('DALGA12_KESINTI')=='1':
        interrupted(w)
    if os.getenv('DALGA12_COK_USB')=='1':
        multi_usb(w)
