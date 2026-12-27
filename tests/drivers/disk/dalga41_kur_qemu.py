"""Boş NVMe'ye konuk kurulumu, bağımsız GPT/FAT kâhini ve USB'siz açılış."""

import argparse
from hashlib import file_digest, sha256
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import uuid
import zlib

sys.path.insert(0, 'tests/qemu')
sys.path.insert(0, 'tests/drivers/fs')
from dalga12_imaj import DATA, ESP, Parti, SECTOR
from dalga12_kahin import QmpKapandi, boot, fsck, screendump, wait_for
from dalga12_fat import Fat
from surec_imaj import dosyali_fat, kurulu_imaj, usb_hazirla
from surec_elf import derle
from surec_kahin import SurecConsole
from guckes_kahin import durum, kurulu_kesintiler
from uefi_kabuk_kahin import keys


SISTEM = uuid.UUID('2b353ad2-8718-4b40-84dd-7a5ed8c43cec')
YEDEK = uuid.UUID('2b353ad3-8718-4b40-84dd-7a5ed8c43cec')
HEDEF_SEKTOR = 160*2048
EFI_GLOBAL = uuid.UUID('8be4df61-93ca-11d2-aa0d-00e098032b8c').bytes_le


def bolumler(disk, *, veri_turu=DATA):
    with disk.open('rb') as f:
        kapasite = disk.stat().st_size // SECTOR

        def oku(lba, adet=1):
            f.seek(lba * SECTOR)
            data = f.read(adet * SECTOR)
            assert len(data) == adet * SECTOR
            return data

        mbr = oku(0)
        assert mbr[510:] == b'\x55\xaa' and mbr[450] == 0xEE
        tablolar = []
        for lba, diger in ((1, kapasite-1), (kapasite-1, 1)):
            h = bytearray(oku(lba))
            assert h[:8] == b'EFI PART'
            boy, crc = struct.unpack_from('<II', h, 12)
            assert boy == 92
            struct.pack_into('<I', h, 16, 0)
            assert zlib.crc32(h[:boy]) == crc
            assert struct.unpack_from('<QQ', h, 24) == (lba, diger)
            bas, adet, girdi_boyu, crc = struct.unpack_from('<QIII', h, 72)
            assert (adet, girdi_boyu) == (128, 128)
            tablo = oku(bas, 32)
            assert zlib.crc32(tablo) == crc
            tablolar.append(tablo)
        assert tablolar[0] == tablolar[1]
        sonuc = []
        for i, tur in enumerate((ESP, SISTEM, YEDEK, veri_turu)):
            kod, kimlik, ilk, son = struct.unpack_from('<16s16sQQ', tablolar[0], i * 128)
            assert kod == tur.bytes_le and kimlik != bytes(16)
            assert ilk % 2048 == 0 and ilk <= son < kapasite - 33
            assert not sonuc or sonuc[-1].start+sonuc[-1].count <= ilk
            sonuc.append(Parti(disk, i+1, ilk, son-ilk+1, kimlik, 2))
        assert not any(tablolar[0][4*128:])
        return sonuc


def imaj(w, ad, sektor):
    yol = w / ad
    with yol.open('xb') as f:
        f.truncate(sektor*SECTOR)
    return Parti(yol, 0, 0, sektor, b'', 0)


def komut(c, satir):
    ilk = c.ser.stat().st_size
    try:
        c.input(satir)
        return wait_for(c.p, lambda: cikti(c.ser, ilk), seconds=120)
    except AssertionError as e:
        veri=c.ser.read_bytes()[ilk:]
        raise AssertionError((satir,veri[:1000],veri[-1000:])) from e


def cikti(ser, ilk):
    veri = ser.read_bytes()[ilk:]
    return veri if veri.endswith(b'KABUK_HAZIR\n') else None


def acilis_konsolu(w, q, p, ser):
    wait_for(p, lambda: ser.exists() and ser.read_bytes().endswith(b'KABUK_HAZIR\n'), seconds=70)
    marka = b'KEMGU-OS kabuk v0\n'
    bas = ser.read_bytes().split(marka, 1)[1]
    return SurecConsole(w, q, p, ser, disk='', acilis_cikti=bas.removesuffix(b'KABUK_HAZIR\n'))


def ozet(yol):
    with yol.open('rb') as f:
        return file_digest(f, 'sha256').digest()


def kesinti(w, usb, sata):
    for asama in (b'SISTEM', b'ESP', b'VERI'):
        hedef = imaj(w, asama.decode() + '.img', HEDEF_SEKTOR)
        with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
            c = acilis_konsolu(w,q,p,ser)
            c.input('kur nvme0 --evet')
            wait_for(p, lambda: b'KUR ASAMA '+asama+b'\n' in ser.read_bytes(), seconds=120)
            try:
                q.call('quit')
            except QmpKapandi:
                pass
            assert p.wait(timeout=10) == 0
        with hedef.disk.open('rb') as f:
            assert f.read(512) == bytes(512), asama
            f.seek(34*512)
            kayit = f.read(512)
            assert kayit[:8] == b'KEMKUR41' and zlib.crc32(kayit[:508]) == struct.unpack_from('<I',kayit,508)[0], asama
        with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
            girdi = ser.read_bytes() if ser.exists() else b''
            assert b'KUR TAMAM' not in girdi
            c = acilis_konsolu(w,q,p,ser)
            sonuc = komut(c,'kur nvme0 --evet')
            assert b'KUR TAMAM\n' in sonuc, sonuc
        esp,sistem,yedek,veri = bolumler(hedef.disk)
        assert Fat(esp.read()).get('/KEMGU/CEKIRDEK.ELF') == (w/'k.elf').read_bytes()
        assert sistem.read()[:4] == b'\x7fELF'
        Fat(veri.read()).verify_info()
        print(f'DALGA41 KESINTI OK {asama.decode()}', flush=True)


def hedef_hatalari(w,usb,sata):
    hedef = imaj(w, 'dolu.img', HEDEF_SEKTOR)
    with hedef.disk.open('r+b') as f:
        f.seek(hedef.count*512//2)
        f.write(b'korunacak veri')
    ilk = ozet(hedef.disk)
    with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'kur: dolu hedefte guvenli bos alan bulunamadi' in komut(c,'kur nvme0 --evet')
        assert b'kur: dolu hedefte guvenli bos alan bulunamadi' in komut(c,'kur --onayla nvme0')
    assert ozet(hedef.disk) == ilk

    with hedef.disk.open('r+b') as f:
        f.seek(450)
        f.write(b'\xee')
        f.seek(510)
        f.write(b'\x55\xaa')
    ilk = ozet(hedef.disk)
    with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'kur: bozuk GPT' in komut(c,'kur --onayla nvme0')
    assert ozet(hedef.disk) == ilk

    hedef = imaj(w, 'salt.img', HEDEF_SEKTOR)
    ayar = w/'salt.blkdebug'
    ayar.write_text('[inject-error]\nevent = "none"\niotype = "write"\nerrno = "30"\n', encoding='ascii')
    ilk = ozet(hedef.disk)
    with boot(w, usb, hedef, sata, klavye='ps2', disk_hatasi=('nvme',ayar), ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        sonuc = komut(c,'kur nvme0 --evet')
        assert b'kur: hedefe yazilamadi (salt okunur veya G/C hatasi)' in sonuc, sonuc
    assert ozet(hedef.disk) == ilk
    print('DALGA41 HEDEF HATALARI OK', flush=True)


def ovmf_degiskenleri(yol):
    veri = yol.read_bytes()
    assert veri[40:44] == b'_FVH'
    bas, = struct.unpack_from('<H',veri,48)
    assert uuid.UUID(bytes_le=veri[bas:bas+16]) == uuid.UUID('aaf32c78-947b-439a-a180-2e144ec37792')
    boy, = struct.unpack_from('<I',veri,bas+16)
    ofset = (bas+31) & ~3
    sonuc = {}
    while ofset < bas+boy and veri[ofset:ofset+2] != b'\xff\xff':
        imza,durum,_,nitelik,_,_,_,ad_boy,icerik_boy,guid = struct.unpack_from('<HBBIQ16sIII16s',veri,ofset)
        assert imza == 0x55AA and ad_boy >= 2 and ad_boy % 2 == 0, (ofset,imza,ad_boy)
        ad_bas = ofset+60
        icerik_bas = ad_bas+ad_boy
        son = icerik_bas+icerik_boy
        assert son <= bas+boy
        if durum == 0x3F and guid == EFI_GLOBAL:
            ad = veri[ad_bas:ad_bas+ad_boy-2].decode('utf-16le')
            sonuc[ad] = (nitelik,veri[icerik_bas:son])
        ofset = (son+3) & ~3
    return sonuc


def firmware_sirasi(w,usb,nvme,sata,esp):
    vars_kopyasi = w/'kurulu-vars.fd'
    shutil.copyfile('/usr/share/OVMF/OVMF_VARS_4M.fd',vars_kopyasi)
    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',
              vars_kopyasi=vars_kopyasi,ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'DISK NVMe\n' in c.output(), c.output()
        assert b'KEMGU EFI KURULUM SIRASI' in ser.read_bytes()
        assert b'kur: acilis diskine kurulum reddedildi' in komut(c,'kur --onayla nvme0')
    degiskenler = ovmf_degiskenleri(vars_kopyasi)
    nitelik,sira = degiskenler['BootOrder']
    assert nitelik == 7 and len(sira) >= 2
    ilk, = struct.unpack_from('<H',sira)
    nitelik,secenek = degiskenler[f'Boot{ilk:04X}']
    assert nitelik == 7 and secenek[6:18] == 'KEMGU\0'.encode('utf-16le')
    ozellik,n = struct.unpack_from('<IH',secenek)
    assert ozellik == 1 and n == len(secenek)-18
    yol = secenek[18:]
    assert struct.unpack_from('<BBHIQQ16sBB',yol) == (4,1,42,esp.no,esp.start,esp.count,esp.sig,2,2)
    assert yol[46:-4].decode('utf-16le') == '\\EFI\\KEMGU\\KEMGU.EFI\0'
    assert yol[-4:] == b'\x7f\xff\x04\x00'
    with boot(w,usb,nvme,sata,klavye='ps2',vars_kopyasi=vars_kopyasi,boot_indeksi=False,
              ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'DISK NVMe\n' in c.output(), c.output()
        assert b'KEMGU EFI KURULUM SIRASI' not in ser.read_bytes()
    assert ovmf_degiskenleri(vars_kopyasi)['BootOrder'][1][:2] == sira[:2]
    print('DALGA41 OVMF BOOTORDER OK', flush=True)


def ayar_fiksturu(w,veri,ayar):
    yol = w/'ayar.fat'
    dosyali_fat(yol,{'ayarlar':{'sistem.cfg':ayar}},sektor=veri.count)
    with veri.disk.open('r+b') as f, yol.open('rb') as kaynak:
        f.seek(veri.start*512)
        shutil.copyfileobj(kaynak,f)


def us_komut(c,satir):
    ilk = c.ser.stat().st_size
    ozel = {' ':'spc', '/':'slash', '.':'dot', '\n':'ret', '_':'minus'}
    for h in satir+'\n':
        c.vurus(ozel.get(h,h), 'shift' if h=='_' else None)
    return wait_for(c.p,lambda: cikti(c.ser,ilk),seconds=30)


def ayar_sinama(w,nvme,sata,veri):
    metin = (b'klavye=us\r\nsaat_dilimi=+03:00\nekran=800x600\n'
             b'ag=sabit\nadres=10.0.2.42/24\ngecit=10.0.2.2\ndns=10.0.2.3\n')
    ayar_fiksturu(w,veri,metin)
    ag = ('-netdev','user,id=ag,restrict=on','-device','e1000,netdev=ag')
    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=ag) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        sonuc = us_komut(c,'tarih')
        assert b'2026-07-14 12:42:' in sonuc, sonuc
        assert b'EKRAN 800x600' in ser.read_bytes()
        assert b'10.0.2.42' in us_komut(c,'ag adres')
        assert c.sayi('ag_ayar_dns') == 167772675
        for satir in ('mkdir /ev/.ssh','yaz /ev/.ssh/known_hosts tanik','mkdir /ev/.guven','yaz /ev/.guven/tanik.pem tanik'):
            sonuc = us_komut(c,satir)
            assert b'HATA' not in sonuc, (satir,sonuc)
        c.expected = c.output()
        c.shutdown()
    fat = Fat(veri.read())
    assert fat.get('/AYARLAR/sistem.cfg') == metin
    for dizin,dosya in (('.ssh','known_hosts'),('.guven','tanik.pem')):
        ad = next(ad for ad in fat.get('/AYARLAR') if ad.casefold()==dizin)
        var = next(v for v in fat.get(f'/AYARLAR/{ad}') if v.casefold()==dosya)
        assert fat.get(f'/AYARLAR/{ad}/{var}') == b'tanik'
    bozuk = metin+b'klavye=tr-q\n'
    ayar_fiksturu(w,veri,bozuk)
    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=ag) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        # Kurtarma yolu ilk boş yedek adını bildirir. Özgün baytları aşağıda doğrula.
        uyari = [s for s in ser.read_bytes().splitlines() if b'UYARI ayarlar varsayilan' in s]
        assert len(uyari) == 1 and b'UYARI ayarlar varsayilan, yedek /ayarlar/ayar0.bak' in uyari[0], uyari
        sonuc = komut(c,'tarih')
        assert b'2026-07-14 09:42:' in sonuc, sonuc
        assert c.sayi('ag_ayar_dns') == 0
    fat = Fat(veri.read())
    adlar = {ad.casefold(): ad for ad in fat.get('/AYARLAR')}
    assert fat.get('/AYARLAR/'+adlar['ayar0.bak']) == bozuk
    temiz = fat.get('/AYARLAR/'+adlar['sistem.cfg']).splitlines()
    assert [s for s in temiz if s.startswith(b'klavye=')] == [b'klavye=tr-q'], temiz
    print('DALGA41 KALICI AYARLAR OK', flush=True)


def ev_sinama(w,hedef,nvme,sata,veri,tur):
    metin = b'Kalici kullanici verisi 41'
    beklenen = sha256(metin).hexdigest().encode()
    komut_ozet = 'ozet sha256 /ev/kalici.txt'
    for tur_no in (1,2):
        with boot(w,hedef,nvme,sata,acilis=tur,xhci=False,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,ser):
            c = acilis_konsolu(w,q,p,ser)
            assert b'/ev\n' in komut(c,'pwd')
            if tur_no == 1:
                sonuc = komut(c,'yaz /ev/kalici.txt Kalici kullanici verisi 41')
                assert b'HATA' not in sonuc, sonuc
            else:
                assert metin+b'\n' in komut(c,'cat /ev/kalici.txt')
            sonuc = komut(c,komut_ozet)
            assert beklenen+b'  /ev/kalici.txt\n' in sonuc, (tur_no,sonuc)
            c.expected = c.output()
            c.shutdown()
        fat = Fat(veri.read())
        dosya = next(ad for ad in fat.directory(fat.root) if ad.casefold()=='kalici.txt')
        assert sha256(fat.get('/'+dosya)).hexdigest().encode() == beklenen
        fat.verify_info()
        fsck(w,veri,f'dalga41-ev-{tur_no}')
    print(f'DALGA41 KALICI EV OK {tur} sha256={beklenen.decode()}',flush=True)


def tr_ayar_komutu(c,satir):
    ilk = c.ser.stat().st_size
    ozel = {'=':('0',True),'+':('4',True),'_':('equal',True)}
    for h in satir+'\n':
        ad,ust = ozel.get(h,keys(h))
        c.vurus(ad,'shift' if ust else None)
    return wait_for(c.p,lambda: cikti(c.ser,ilk),seconds=30)


def ayar_duzenleme(w,nvme,sata,veri):
    def ekran_piksel(q):
        gen,_,bayt = screendump(q.f,w/'ayarlar.ppm',q.response)
        bas=(34*gen+50)*3
        return bayt[bas:bas+3]

    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'saat_dilimi=UTC' in komut(c,'ayarlar')
        assert b'AYARLAR PENCERE' in komut(c,'ayarlar pencere')
        wait_for(p,lambda: ekran_piksel(q) == bytes.fromhex('326fb2'),seconds=15)
        sonuc = tr_ayar_komutu(c,'ayarlar yaz ekran=800x600 saat_dilimi=+02:00')
        assert b'AYARLAR TAMAM' in sonuc and b'EKRAN 800x600' in sonuc, sonuc
        assert b'2026-07-14 11:42:' in komut(c,'tarih')
        assert b'yinelenen ayar' in tr_ayar_komutu(c,'ayarlar yaz ekran=640x480 ekran=1024x768')
        assert b'ekran=800x600' in komut(c,'ayarlar')
        c.vurus('esc')
        wait_for(p,lambda: ekran_piksel(q) != bytes.fromhex('326fb2'),seconds=15)
        c.expected=c.output()
        c.shutdown()
    fat = Fat(veri.read())
    ad = next(x for x in fat.directory(fat.root) if x.casefold()=='ayarlar')
    yol = next(x for x in fat.get('/'+ad) if x.casefold()=='sistem.cfg')
    kayit = fat.get(f'/{ad}/{yol}')
    assert b'ekran=800x600\n' in kayit and b'saat_dilimi=+02:00\n' in kayit
    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'EKRAN 800x600' in ser.read_bytes()
        assert b'2026-07-14 11:42:' in komut(c,'tarih')
    print('DALGA41 AYARLAR DUZENLEME OK',flush=True)


def oturum_sinama(w,nvme,sata,veri):
    def panel(q):
        gen,_,bayt=screendump(q.f,w/'oturum.ppm',q.response)
        bas=(34*gen+50)*3
        return bayt[bas:bas+3]==bytes.fromhex('326fb2')

    opts=dict(acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none'))
    with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        assert b'oturum=kapali' in komut(c,'ayarlar')
        assert b'AYARLAR TAMAM' in tr_ayar_komutu(c,'ayarlar yaz oturum=acik')
        komut(c,'mkdir ilk');komut(c,'mkdir ikinci');komut(c,'cd ilk')
        assert b'/ev/ilk\n' in komut(c,'pwd')
        c.vurus('f2','alt')
        assert b'HATA' not in komut(c,'cd /ev/ikinci')
        sonuc=komut(c,'pwd')
        assert b'/ev/ikinci\n' in sonuc,sonuc
        assert b'AYARLAR PENCERE' in komut(c,'ayarlar pencere')
        c.expected=c.output()
        c.shutdown()
    fat=Fat(veri.read())
    ad=next(x for x in fat.directory(fat.root) if x.casefold()=='ayarlar')
    dosya=next(x for x in fat.get('/'+ad) if x.casefold()=='oturum.dat')
    assert fat.get(f'/{ad}/{dosya}')==b'KEMOT41\n5\n/ev/ilk\n/ev/ikinci\n\n\n'
    with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        wait_for(p,lambda: panel(q),seconds=15)
        sonuc=komut(c,'pwd')
        assert b'/ev/ikinci\n' in sonuc,sonuc
        c.vurus('esc')
        c.vurus('f1','alt')
        assert b'/ev/ilk\n' in komut(c,'pwd')
        assert b'AYARLAR TAMAM' in tr_ayar_komutu(c,'ayarlar yaz oturum=kapali')
        c.expected=c.output()
        c.shutdown()
    with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        assert not panel(q)
        assert b'/ev\n' in komut(c,'pwd')
        assert b'AYARLAR TAMAM' in tr_ayar_komutu(c,'ayarlar yaz oturum=acik')
    kume,_,_=fat.get('/'+ad)[dosya]
    with veri.disk.open('r+b') as f:
        f.seek((veri.start+fat.first+(kume-2)*fat.spc)*SECTOR)
        f.write(b'X')
    with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        assert b'UYARI oturum: oturum kaydi bicimi' in ser.read_bytes()
        assert b'/ev\n' in komut(c,'pwd')
        assert not panel(q)
    print('DALGA41 OTURUM OK terminal=2 pencere=ayarlar',flush=True)


def veri_yukle(w,veri,dizinler):
    dosya=w/'veri.fat'
    dosyali_fat(dosya,dizinler,sektor=veri.count)
    with dosya.open('rb') as f,veri.disk.open('r+b') as disk:
        disk.seek(veri.start*SECTOR)
        shutil.copyfileobj(f,disk)


def masa_fikstur(w,veri,derleyici,kaynak,ayar,*,dolgu=0):
    elf=w/'masaustu.elf'
    derle(derleyici,kaynak,elf)
    kok={'masaustu.elf':elf.read_bytes()}
    if dolgu:
        kok['dolgu.bin']=bytes(dolgu)
    veri_yukle(w,veri,{'ayarlar':{'sistem.cfg':ayar},'':kok,'ikinci':{}})


def masa_oturum_sinama(w,nvme,sata,veri,derleyici,kaynak):
    from dalga33_pencere_kahin import dugme, ekran, git, uygulamayi_kapat

    masa_fikstur(w,veri,derleyici,kaynak,b'oturum=acik\n')
    a,b=(1,64,64),(2,192,128)
    opts=dict(acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none'))
    satir='baslat /ev/masaustu.elf terminal'
    with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        konum=len(c.output())
        c.input(satir)
        ekran(c,(a,b),2,(0,0),'iki oturum penceresi',{1:['> '],2:['> ']})
        git(c,80,76);dugme(c,True);dugme(c,False)
        ekran(c,(b,a),1,(80,76),'ilk terminal odağı',{1:['> '],2:['> ']})
        c.input('cd ikinci')
        git(c,452,140);dugme(c,True);dugme(c,False)
        # Son PS/2 bırakma paketi ön plan uygulamasında tüketilsin.
        git(c,451,140)
        ekran(c,(a,),1,(451,140),'ikinci terminal kapalı',{1:['> cd ikinci','> ']})
        uygulamayi_kapat(c,konum,satir)
        c.shutdown()
    fat=Fat(veri.read())
    ad=next(x for x in fat.directory(fat.root) if x.casefold()=='ayarlar')
    kayit=next(x for x in fat.get('/'+ad) if x.casefold()=='term.dat')
    durum=fat.get(f'/{ad}/{kayit}')
    assert len(durum)==2162 and struct.unpack_from('<8s6Q',durum)==(b'KEMMAS41',1,1,64,64,272,160)
    assert durum[112:112+11]==b'/ev/ikinci\0'
    with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        konum=len(c.output())
        c.input(satir)
        ekran(c,(a,),1,(0,0),'geri yüklenen açık pencere',{1:['> ']})
        c.input('pwd')
        ekran(c,(a,),1,(0,0),'geri yüklenen ilk dizin',{1:['> pwd','/ev/ikinci','> ']})
        uygulamayi_kapat(c,konum,satir)
        c.shutdown()
    print('DALGA41 MASA OTURUM OK acik=1 kapali=1',flush=True)


def durum_sinama(w,nvme,sata,veri,derleyici,kaynak,ornekler):
    from dalga33_pencere_kahin import cubuk, ekran, uygulamayi_kapat
    from program15_kahin import rtc_yolu

    onceki_disk=-1
    ag=('-netdev','user,restrict=on,id=d41net','-device','e1000,netdev=d41net,id=d41nic')
    for dolgu in (0,24*1024**2):
        masa_fikstur(w,veri,derleyici,kaynak,b'saat_dilimi=+02:00\n',dolgu=dolgu)
        with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=ag) as (q,p,ser):
            c=acilis_konsolu(w,q,p,ser)
            fat=Fat(veri.read())
            fat.verify_info()
            bos=struct.unpack_from('<I',fat.data,fat.info*512+488)[0]
            disk=(fat.count-bos)*100//fat.count
            assert disk>onceki_disk
            onceki_disk=disk
            satir='baslat /ev/masaustu.elf'
            konum=len(c.output())
            c.input(satir)
            ekran(c,((1,64,64),(2,192,128)),2,(0,0),'durum çubuğu')
            rtc=rtc_yolu(q)
            toplam=struct.unpack('<I',c.mem(c.sayi('uefi_surec_ayirici')+24,4))[0]
            saat=None
            for i in range(ornekler):
                bagli=i%2==0
                q.call('set_link',{'name':'d41nic','up':bagli})
                bellek=(toplam-c.bos_cerceve())*100//toplam
                saat=cubuk(c,rtc,(1,2),2,eski=saat,durum=3 if bagli else 2,olcum=(disk,bellek),dilim=120)
            uygulamayi_kapat(c,konum,satir)
            c.shutdown()
            print(f'DALGA41 DURUM OK disk={disk}% bellek={bellek}% saat={saat} ornek={ornekler}',flush=True)


def kapanis_sinama(w,nvme,sata,veri,derleyici):
    elf=w/'kapanis.elf'
    kaynak=w/'kapanis.kem'
    kaynak.write_bytes(Path('tests/drivers/disk/dalga41_kapanis_konuk.kem.in').read_bytes())
    derle(derleyici,kaynak,elf)
    veri_yukle(w,veri,{'':{'kapanis.elf':elf.read_bytes()}})
    opts=dict(acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none'))

    def arka_surec(c,ad):
        bos=c.bos_cerceve()
        cikti=komut(c,f'baslat /ev/kapanis.elf {ad} &')
        assert b'HATA' not in cikti,cikti
        cikti=komut(c,'ps -kaynak')
        alanlar=next((s.split() for s in cikti.splitlines() if b'kapanis.elf' in s),[])
        assert alanlar and alanlar[1]==b'uyuyor' and int(alanlar[-2])>=1 and c.bos_cerceve()<bos,cikti
        return bos

    def temiz(ad):
        assert durum(veri)==(0,True,0),durum(veri)
        fat=Fat(veri.read())
        assert struct.unpack_from('<I',fat.fat,4)[0] & (1<<27)
        dosya=next(x for x in fat.directory(fat.root) if x.casefold()==ad)
        icerik=fat.get('/'+dosya)
        assert icerik==b'KEMGU guvenli kapanis',icerik
        fat.verify_info()

    def kapat_gonder(c):
        for h in 'kapat':
            c.vurus(h)
        try:
            c.tus_gonder('ret',True)
        except (BrokenPipeError,ConnectionResetError,QmpKapandi):
            pass

    with boot(w,nvme,nvme,sata,kapaninca_dur=True,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        bos=arka_surec(c,'kapat.txt')
        assert durum(veri)[0]==1,durum(veri)
        kapat_gonder(c)
        wait_for(p,lambda: q.call('query-status')['status']=='shutdown')
        assert any(e['event']=='SHUTDOWN' and e['data'].get('guest') for e in q.olaylar),q.olaylar
        assert b'KABUK HATA ACPI S5' not in ser.read_bytes()
        son=c.bos_cerceve()
        assert son==bos,(bos,son)
        temiz('kapat.txt')
    fsck(w,veri,'dalga41-kapat')

    with boot(w,nvme,nvme,sata,yeniden_ac=True,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        arka_surec(c,'yeniden.txt')
        ilk=ser.stat().st_size
        for h in 'yeniden_baslat':
            ad,ust=('equal',True) if h=='_' else keys(h)
            c.vurus(ad,'shift' if ust else None)
        q.call('send-key',{'keys':[{'type':'qcode','data':'ret'}],'hold-time':40})
        wait_for(p,lambda: b'KEMGU-OS kabuk v0\n' in ser.read_bytes()[ilk:] and
                 ser.read_bytes().endswith(b'KABUK_HAZIR\n'),seconds=70)
        q.call('query-status')
        assert any(e['event']=='RESET' and e['data'].get('guest') for e in q.olaylar),q.olaylar
        assert b'GUC YENIDENBASLAT' in ser.read_bytes()[ilk:]
        assert b'KEMGU guvenli kapanis' in komut(c,'cat yeniden.txt')
        temiz('yeniden.txt')
        kapat_gonder(c)
        assert p.wait(timeout=10)==0 and b'KABUK HATA ACPI S5' not in ser.read_bytes()
    fsck(w,veri,'dalga41-yeniden')
    print('DALGA41 KAPANIS OK FD S5 RESET FAT32',flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('kaynak', nargs='?', default='test/ornekler/kem_os_x86_kabuk.kem')
    p.add_argument('--saglamlik', action='store_true')
    p.add_argument('--ayarlar', action='store_true')
    p.add_argument('--ayar-duzenle', action='store_true')
    p.add_argument('--oturum', action='store_true')
    p.add_argument('--masa-oturum', action='store_true')
    p.add_argument('--durum', type=int)
    p.add_argument('--kapanis',action='store_true')
    p.add_argument('--masa-kaynak',type=Path,default=Path('test/kullanici/masaustu.kem'))
    p.add_argument('--kalici', choices=('nvme','sata'))
    p.add_argument('--guc-kes', type=int)
    p.add_argument('--efi', type=Path)
    p.add_argument('--yayinci-esp', action='store_true')
    a = p.parse_args()
    if a.guc_kes is not None and not 1 <= a.guc_kes <= 100:
        p.error('güç kesintisi adedi 1 ile 100 arasında olmalıdır')
    if a.durum is not None and a.durum<1:
        p.error('durum örnek adedi pozitif olmalıdır')
    derleyici = a.derleyici
    with tempfile.TemporaryDirectory(prefix='d41k-', dir='build') as gecici:
        w = Path(gecici).resolve()
        subprocess.run(['bash','test/bm_x86_uefi_harness.sh'], check=True, env={
            **os.environ, 'UEFI_DERLEYICI':derleyici, 'UEFI_CALISMA_DIZINI':str(w),
            'UEFI_YALNIZ_DERLE':'1', 'UEFI_KAYNAK':a.kaynak})
        if a.efi:
            shutil.copyfile(a.efi,w/'esp/EFI/BOOT/BOOTX64.EFI')
        anahtar = None
        if a.yayinci_esp:
            subprocess.run([sys.executable,'tools/codex/dalga41_paket.py','anahtar',str(w/'test.key'),str(w/'test.pub')],check=True)
            anahtar = (w/'test.pub').read_bytes()
        # Kurucunun kendisini sınayan kipler boş diski ve ret denetimlerini korur.
        # Veri ve oturum deneyleri önceden hazırlanmış KEMGU bölümünü kullanır.
        if (a.ayarlar or a.ayar_duzenle or a.oturum or a.masa_oturum or a.durum or
                a.kapanis or a.kalici or a.guc_kes):
            esp, veri = kurulu_imaj(w)
            hedef = esp
            kucuk = imaj(w, 'kucuk.img', 32*2048)
            nvme, sata = (kucuk, hedef) if a.kalici == 'sata' else (hedef, kucuk)
        else:
            usb, _ = usb_hazirla(w, {}, yayinci_anahtari=anahtar)
            nvme = imaj(w, 'hedef.img', HEDEF_SEKTOR)
            sata = imaj(w, 'kucuk.img', 32*2048)
            if a.saglamlik:
                kesinti(w,usb,sata)
                hedef_hatalari(w,usb,sata)
                return
            kur_komutu, kucuk_komutu, hedef = 'kur nvme0 --evet', 'kur sata0 --evet', nvme
            with boot(w, usb, nvme, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
                c = acilis_konsolu(w,q,p,ser)
                assert b'kur: acilis diskine kurulum reddedildi' in komut(c,'kur --onayla usb0')
                assert b'kur: hedef disk cok kucuk' in komut(c,kucuk_komutu)
                sonuc = komut(c,kur_komutu)
                assert b'KUR TAMAM\n' in sonuc, sonuc
            esp,sistem,yedek,veri = bolumler(hedef.disk)
            fat = Fat(esp.read())
            assert fat.get('/EFI/BOOT/BOOTX64.EFI') == (w/'esp/EFI/BOOT/BOOTX64.EFI').read_bytes()
            assert fat.get('/EFI/KEMGU/KEMGU.EFI') == fat.get('/EFI/BOOT/BOOTX64.EFI')
            elf = (w/'k.elf').read_bytes()
            assert fat.get('/KEMGU/CEKIRDEK.ELF') == elf
            if a.yayinci_esp:
                assert fat.get('/KEMGU/YAYINCI.PUB') == anahtar
                assert 'TEST.KEY' not in fat.get('/KEMGU')
                print('DALGA41 YAYINCI ANAHTARI ESP OK',flush=True)
            assert sistem.read()[:len(elf)] == elf
            Fat(veri.read())
        if a.ayarlar:
            ayar_sinama(w,nvme,sata,veri)
        elif a.ayar_duzenle:
            ayar_duzenleme(w,nvme,sata,veri)
        elif a.oturum:
            oturum_sinama(w,nvme,sata,veri)
        elif a.masa_oturum:
            masa_oturum_sinama(w,nvme,sata,veri,derleyici,a.masa_kaynak)
        elif a.durum:
            durum_sinama(w,nvme,sata,veri,derleyici,a.masa_kaynak,a.durum)
        elif a.kapanis:
            kapanis_sinama(w,nvme,sata,veri,derleyici)
        elif a.kalici:
            ev_sinama(w,hedef,nvme,sata,veri,a.kalici)
        elif a.guc_kes:
            uygulama = w/'guckes.elf'
            subprocess.run([sys.executable,'tests/qemu/surec_elf.py',str(uygulama),
                            '--kaynak','tests/drivers/fs/guckes_konuk.kem','--derleyici',derleyici],check=True)
            for tohum in (410600, 410650):
                kurulu_kesintiler(w,hedef,esp,veri,uygulama,a.guc_kes,tohum)
        else:
            firmware_sirasi(w,usb,nvme,sata,esp)
            print(f'DALGA41 KURULUM OK {derleyici}')


if __name__ == '__main__':
    main()
