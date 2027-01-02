"""Gerçek QEMU blok yazıları arasında tohumlu güç kesintisi."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import random
import shutil
import signal
import struct
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

import surec_imaj
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, Parti, gpt, mbr
from dalga12_kahin import boot, fsck, wait_for
from surec_kahin import SurecConsole
from uefi_imaj import hazirla_uefi

TOHUM = 23015
AG_KAPALI = ('-nic', 'none')
GUNLUK_ACIK = 3
ESKI = bytes((i*31+i//251)&255 for i in range(32*1024))
YAZI = b'TOHUMLU-KESINTI-23'
SON = ESKI[:508]+YAZI+ESKI[508+len(YAZI):]
KORU = 'Kardeş dosya ve dizin korunur\n'.encode('utf-8')
DOSYA = 'korunacak uzun dosya.bin'


def isci_sayisi():
    # Tek make işi de birden çok QEMU açabilir. Açık koşum sınırını ve
    # işlemci bağını koru. Bellek tablosundaki üç işçilik tavanı aşma.
    sinir = int(os.environ.get('KEMGU_208_IS', '3'))
    if not 1 <= sinir <= 3:
        raise ValueError('Güç kesme deneyi için bir ila üç işçi gerekli')
    cpu = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count() or 1
    return min(cpu, sinir)


def kaynaklar(w):
    efi = w/'esp/EFI/BOOT/BOOTX64.EFI'
    cekirdek = w/'k.elf'
    veri = w/'guckes.fat'
    surec_imaj.dosyali_fat(veri, {'bin': {'guckes.elf': (w/'guckes.elf').read_bytes()},
                                 'notlar': {DOSYA: ESKI, 'kardeş.txt': KORU}})
    esp = w/'guckes-esp.img'
    hazirla_uefi(esp, efi, cekirdek)
    return esp, veri


def yazma_sayisi(q, aygit='dusb'):
    return next(v['stats']['wr_operations'] for v in q.call('query-blockstats')
                if v.get('device') == aygit)


def durum(part):
    with part.disk.open('rb') as disk:
        disk.seek(part.start*512)
        bpb = disk.read(512)
        ayr, = struct.unpack_from('<H', bpb, 14)
        sektor, = struct.unpack_from('<I', bpb, 36)
        disk.seek((part.start+8)*512)
        baslik = disk.read(512)
        disk.seek((part.start+ayr)*512)
        fat1, fat2 = disk.read(sektor*512), disk.read(sektor*512)
    gunluk = struct.unpack_from('<I', baslik, 8)[0] if baslik[:4] == b'KGJ1' else None
    return bpb[65]&1, fat1 == fat2, gunluk


def imajlar(w, esp, veri, ad):
    alt = Path(tempfile.mkdtemp(prefix=ad,dir=w))
    (alt/'k.elf').symlink_to(w/'k.elf')
    usb = gpt(alt/'usb.img', [(esp, 2048, ESP), (veri, 0, DATA)])
    nvme, = gpt(alt/'nvme.img', [(veri, 0, DATA)])
    sata = mbr(alt/'sata.img', veri, 0, 0x98F0D0C2)
    return alt,usb,nvme,sata


def ilk_baslik(w, esp, veri):
    alt,usb,nvme,sata = imajlar(w,esp,veri,'ilk.')
    part = usb[1]
    assert durum(part)==(0,True,None)
    with boot(alt,usb[0],nvme,sata,ag_aygitlari=AG_KAPALI) as (q,p,seri):
        sinir = {'device':'dusb','bps':0,'bps_rd':0,'bps_wr':0,'iops':0,'iops_rd':0,'iops_wr':5}
        q.call('block_set_io_throttle',sinir)

        def yayinlandi():
            with part.disk.open('rb') as disk:
                disk.seek((part.start+8)*512)
                b = disk.read(12)
            return struct.unpack_from('<I',b,8) if b[:4]==b'KGJ1' else None

        ilk, = wait_for(p,yayinlandi,seconds=15)
        assert ilk==GUNLUK_ACIK, ('ilk kalıcı günlük durumu',ilk,GUNLUK_ACIK)
        sinir['iops_wr']=0
        q.call('block_set_io_throttle',sinir)
        c = SurecConsole(alt,q,p,seri)
        assert durum(part)==(0,True,0), 'açılış kaydı tamamlanınca günlük temizlenmedi'
        c.shutdown()
    fsck(alt,part,'guckes-ilk-baslik')
    print('GÜÇ KES ilk yazma başlığı AÇIK, açılış kaydından sonra TEMİZ',flush=True)


def yazma_suruyor(seri, konum, sira, hedef, n):
    # Bu satırdan sonra aynı yazıyı kesme olanağı kalmaz. Konuk kabuğa
    # döndüğünde kalan vCPU süresini beklemek sonucu değiştirmez.
    if b'KESINTI YAZ BITTI\n' in seri.read_bytes()[konum:]:
        # Havuz ilk istisnayı iletir. Diğer kesme noktalarının da tanısı kalsın.
        hata = f'Kesme {sira}: hedef={hedef}, yazı={n}, yazma bitti'
        print(hata, file=sys.stderr, flush=True)
        raise AssertionError(hata)


def yazma_baslat(c, aygit, iops):
    c.q.call('block_set_io_throttle', {'device': aygit, 'bps': 0, 'bps_rd': 0, 'bps_wr': 0,
                                       'iops': 0, 'iops_rd': 0, 'iops_wr': iops})
    # BASLADI bildirimi işlenene dek ilk istek tamamlanabilir. Komutun
    # ELF yüklemesi salt okunur. İki deney de aynı sınırdan saysın.
    konum = c.ser.stat().st_size
    bas = yazma_sayisi(c.q, aygit)
    c.input('calistir /ev/bin/guckes.elf')
    wait_for(c.p, lambda: b'KESINTI YAZ BASLADI\n' in c.ser.read_bytes()[konum:],
             seconds=10, bildirim=c.ser)
    return konum, bas


def yazma_bitir(c, konum, bas, aygit):
    wait_for(c.p, lambda: b'KESINTI YAZ BITTI\n' in c.ser.read_bytes()[konum:],
             seconds=60, bildirim=c.ser)
    # Kapatma ve kabuğa dönüş de yazar. Sayacı önce al, ardından süreç
    # sonucunu ve istemi kapanışın tam seri karşılaştırmasına kat.
    toplam = yazma_sayisi(c.q, aygit) - bas
    c.expected += (b'KESINTI YAZ BASLADI\nKESINTI YAZ BITTI\n'
                   b'[guckes.elf pid=1 cikis=0]\nKABUK_HAZIR\n')
    wait_for(c.p, lambda: c.output() == c.expected, bildirim=c.ser)
    assert toplam >= 12, toplam
    return toplam


def yazma_toplami(w, esp, veri, hazir=None):
    """Kesilmeyen yazının istek sayısı. Yazıcı komşu sektörleri birleştirdiği
    için sayı sabit değildir; kesme noktaları bu aralıktan seçilir."""
    if hazir is None:
        alt,usb,nvme,sata = imajlar(w,esp,veri,'gsay.')
        makine,aygit,etiket = {},'dusb','USB'
    else:
        alt,usb,nvme,sata,_ = hazir('say')
        makine = {'acilis':'nvme','xhci':False,'klavye':'ps2'}
        aygit,etiket = 'dnvme','NVMe'
    with boot(alt, usb[0], nvme, sata, ag_aygitlari=AG_KAPALI,**makine) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri,disk=etiket)
        konum, bas = yazma_baslat(c, aygit, 20)
        toplam = yazma_bitir(c, konum, bas, aygit)
        c.shutdown()
    shutil.rmtree(alt)
    return toplam


YABANCI = bytes((i*7+i//509)&255 for i in range(5000))


def yabanci_dosya(part):
    """Kesintiden sonra diski takan başka bir bilgisayar kök dizine TEZ.DOC yazar.
    Linux gibi birinci FAT'a güvenir, değiştirdiği sektörü iki kopyaya da yazar."""
    b = bytearray(part.read())
    ayr, = struct.unpack_from('<H', b, 14)
    fs, = struct.unpack_from('<I', b, 36)
    kok, = struct.unpack_from('<I', b, 44)
    boy = b[13]*512
    alan = lambda k: (ayr+2*fs)*512+(k-2)*boy
    fat = lambda k: struct.unpack_from('<I', b, ayr*512+k*4)[0] & 0xfffffff
    gerek = -(-len(YABANCI)//boy)
    bos = [k for k in range(2, (len(b)-alan(2))//boy+2) if not fat(k)][:gerek]
    for k, n in zip(bos, [*bos[1:], 0xfffffff]):
        struct.pack_into('<I', b, ayr*512+k*4, n)
    for sektor in {k//128 for k in bos}:
        i = (ayr+sektor)*512
        b[i+fs*512:i+(fs+1)*512] = b[i:i+512]
    for i, k in enumerate(bos):
        parca = YABANCI[i*boy:(i+1)*boy]
        b[alan(k):alan(k)+len(parca)] = parca
    while fat(kok) < 0xffffff8:
        kok = fat(kok)
    yer = next(i for i in range(alan(kok), alan(kok)+boy, 32) if not b[i])
    kayit = bytearray(b'TEZ     DOC'+bytes(21))
    kayit[11] = 32
    struct.pack_into('<H', kayit, 20, bos[0] >> 16)
    struct.pack_into('<HHHI', kayit, 22, 0, (2026-1980)*512+33, bos[0] & 65535, len(YABANCI))
    b[yer:yer+32] = kayit
    n, = struct.unpack_from('<I', b, 512+488)
    struct.pack_into('<II', b, 512+488, n-gerek, bos[-1]+1)
    return b


def yabanci_yerinde(part):
    """Günlüğün hedeflerine değmeyen yazı: var olan dosyanın baytları yerinde değişir."""
    b = bytearray(part.read())
    assert b.count(KORU) == 1
    i = b.index(KORU)
    b[i:i+len(KORU)] = YERINDE
    return b


YERINDE = KORU.replace(b'korunur', b'DEGISTI')


def yabanci(w, esp, veri, sira, yazici):
    """Günlük etkinken kesilen diske başka bir sistem yazar. Günlük onu geri almamalı."""
    alt,usb,nvme,sata = imajlar(w,esp,veri,f'y{sira}.')
    part = usb[1]
    kesinti(alt,usb,nvme,sata,part,sira,None,{},'dusb','USB')
    yeni = yazici(part)
    with part.disk.open('r+b') as disk:
        disk.seek(part.start*512)
        disk.write(yeni)
    catisma = yazici is yabanci_dosya
    with boot(alt, usb[0], nvme, sata, ag_aygitlari=AG_KAPALI) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri,disk='USB')
        if catisma:
            c.run('cat /ev/notlar/kardeş.txt',KORU)
        else:
            c.run('cat /ev/notlar/kardeş.txt',YERINDE)
            c.run('sync')
        c.shutdown()
    kayit = seri.read_bytes()
    uygulanmadi = b'FAT32 GUNLUK UYGULANMADI: disk kesintiden sonra degismis\n' in kayit
    onarildi = b'FAT32 GUNLUK ONARILDI\n' in kayit
    assert (uygulanmadi, onarildi) == (catisma, not catisma), (sira, kayit[-2000:])
    son = part.read()
    if catisma:
        # Günlük başlığından başka tek bayt değişmedi. Kirli bit denetim bekler.
        assert durum(part)[::2] == (1, 2), durum(part)
        fark = {i//512 for i in range(0, len(yeni), 512) if yeni[i:i+512] != son[i:i+512]}
        assert fark == {8}, sorted(fark)[:20]
    else:
        fsck(alt, part, f'guckes-yabanci-{sira}')
        fat = Fat(son)
        assert fat.get('/NOTLAR/kardeş.txt') == YERINDE
        assert fat.get('/NOTLAR/'+DOSYA) in (ESKI, SON)
        fat.verify_info()
    shutil.rmtree(alt)
    print(f'GÜÇ KES yabancı yazı: {yazici.__name__}, günlük {"uygulanmadı" if catisma else "uygulandı"}',flush=True)


def kesinti(alt,usb,nvme,sata,part,sira,hedef,makine,aygit,etiket):
    with boot(alt, usb[0], nvme, sata, ag_aygitlari=AG_KAPALI,**makine) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri,disk=etiket)
        # İlk istekler toplu bitebilir. Hedef alt sınırdır, kesildiği
        # andaki son örneği de yaz. Ayna ayrışması için imajı sınayacağız.
        iops = 10 if hedef is None else 20
        konum, bas = yazma_baslat(c, aygit, iops)
        alinan = []
        son_boy = konum
        def yeter():
            nonlocal son_boy
            n = yazma_sayisi(q,aygit)-bas
            if hedef is None:
                _, ayna, gunluk = durum(part)
                kesilsin = gunluk == 1 and not ayna
            else:
                kesilsin = n >= hedef
            if kesilsin:
                alinan.append(n)
                return True
            boy = seri.stat().st_size
            if boy != son_boy:
                yazma_suruyor(seri, konum, sira, hedef, n)
                son_boy = boy
            return False
        wait_for(p, yeter, seconds=15, aralik=.002)
        yazma_suruyor(seri, konum, sira, hedef, alinan[0])
        p.kill()
        assert p.wait(timeout=5) == -signal.SIGKILL, (sira,hedef)
    return alinan


def kes(w, esp, veri, sira, hedef, *, hazir=None, sil=False):
    if hazir is None:
        alt,usb,nvme,sata = imajlar(w,esp,veri,f'g{sira:02d}.')
        part = usb[1]
        makine = {}
        aygit,etiket = 'dusb','USB'
    else:
        alt,usb,nvme,sata,part = hazir(sira)
        makine = {'acilis':'nvme','xhci':False,'klavye':'ps2'}
        aygit,etiket = 'dnvme','NVMe'
    once = sha256(usb[0].read()).hexdigest()
    alinan = kesinti(alt,usb,nvme,sata,part,sira,hedef,makine,aygit,etiket)
    kirli, ayna, gunluk = durum(part)
    if hedef is None:
        assert gunluk == 1 and not ayna, (sira, alinan, gunluk, ayna)
    with boot(alt, usb[0], nvme, sata, ag_aygitlari=AG_KAPALI,**makine) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri,disk=etiket)
        c.run('cat /ev/notlar/kardeş.txt',KORU)
        c.run('sync')
        c.shutdown()
    fsck(alt, part, f'guckes-{sira:02d}')
    if gunluk == 1:
        assert b'FAT32 GUNLUK ONARILDI\n' in seri.read_bytes(), (sira,hedef)
    fat = Fat(part.read())
    notlar = fat.get('/NOTLAR')
    assert set(notlar) == {'.','..',DOSYA,'kardeş.txt'},(sira,notlar)
    assert fat.get('/NOTLAR/kardeş.txt') == KORU
    kalan = fat.get('/NOTLAR/'+DOSYA)
    assert kalan in (ESKI,SON), (sira,hedef,sha256(kalan).hexdigest())
    fat.verify_info()
    assert sha256(usb[0].read()).hexdigest() == once
    secim = hedef if hedef is not None else 'FAT ayna ayrışması'
    print(f'GÜÇ KES {sira:02d} yazı {alinan[0]} ({secim}), kirli={kirli}, ayna={ayna}, günlük={gunluk}, '
          f'{"eski" if kalan==ESKI else "yeni"} dosya, fsck temiz',flush=True)
    if hazir is not None:
        assert durum(part)==(0,True,0)
        assert fat.data[65]&1==fat.data[fat.backup*512+65]&1==0
    if hazir is not None or sil:
        shutil.rmtree(alt)
    return gunluk,kalan==SON,ayna


def kurulu_kesintiler(w, hedeften, esp, veri, program, adet, bas_tohum):
    kaynak = w/'guckes-veri.fat'
    surec_imaj.dosyali_fat(kaynak, {'bin':{'guckes.elf':program.read_bytes()},
                                    'notlar':{DOSYA:ESKI,'kardeş.txt':KORU}},sektor=veri.count)
    with hedeften.disk.open('r+b') as disk, kaynak.open('rb') as girdi:
        disk.seek(veri.start*512)
        shutil.copyfileobj(girdi,disk)
    kaynak.unlink()

    def hazirla(tohum):
        alt = Path(tempfile.mkdtemp(prefix=f'g{tohum}.',dir=w))
        (alt/'k.elf').symlink_to(w/'k.elf')
        disk = alt/'nvme.img'
        shutil.copyfile(hedeften.disk,disk)
        yan = alt/'sata.img'
        with yan.open('xb') as f:
            f.truncate(8*1024*1024)
        return (alt,(Parti(disk,esp.no,esp.start,esp.count,esp.sig,esp.kind),),
                Parti(disk,0,0,hedeften.count,b'',0),Parti(yan,0,0,16384,b'',0),
                Parti(disk,veri.no,veri.start,veri.count,veri.sig,veri.kind))

    # Tohumlar ilk veri, günlük ve metadata yazılarına sırayla dağılır.
    n = yazma_toplami(w,None,None,hazirla)
    asamalar = (range(1,n*3//4),range(n*3//4,n*7//8),range(n*7//8,n-1))
    noktalar = [(bas_tohum+i,random.Random(bas_tohum+i).choice(asamalar[i%3])) for i in range(adet-1)]
    noktalar.append((bas_tohum+adet-1,None))
    bas = time.monotonic()
    with ThreadPoolExecutor(max_workers=isci_sayisi()) as havuz:
        isler = [havuz.submit(kes,w,None,None,tohum,hedef,hazir=hazirla) for tohum,hedef in noktalar]
        sonuclar = [islem.result() for islem in isler]
    assert any(g==1 and not ayna for g,_,ayna in sonuclar), sonuclar
    alt,usb,nvme,sata,part = hazirla('bozuk')
    fat = Fat(part.read())
    kume = fat.get('/NOTLAR')[DOSYA][0]
    ayr, = struct.unpack_from('<H',fat.data,14)
    sektor, = struct.unpack_from('<I',fat.data,36)
    with part.disk.open('r+b') as disk:
        for lba in (part.start+ayr,part.start+ayr+sektor):
            disk.seek(lba*512+kume*4)
            disk.write(struct.pack('<I',0x0ffffff7))
    with boot(alt,usb[0],nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=AG_KAPALI) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri,disk='NVMe')
        c.run('cat /ev/notlar/kardeş.txt',KORU)
        c.run('cat /ev/notlar/'+DOSYA,b'HATA fat bozuk zincir\n')
        c.shutdown()
    shutil.rmtree(alt)
    print(f'DALGA41 KURULU FAT32 OK {adet} kesinti, tohum={bas_tohum}..{bas_tohum+adet-1}, '
          f'{time.monotonic()-bas:.3f} sn',flush=True)


def uzun(w, adet, tohum, isci):
    """`adet` bağımsız kesinti. Hatasız n deneme, bozulma olasılığını %95 güvenle 3/n altında tutar.
    Hatalı denemenin imajı dizinde kalır, kalanlar yine koşar."""
    esp,veri = kaynaklar(w)
    n = yazma_toplami(w,esp,veri)
    asamalar = (range(1,n*3//4),range(n*3//4,n*7//8),range(n*7//8,n-1))
    bas = time.monotonic()

    def dene(i):
        try:
            sonuc = kes(w,esp,veri,i+1,random.Random(tohum+i).choice(asamalar[i%3]),sil=True)
        except Exception as e:   # bir deneme ötekileri durdurmasın; sonuç aşağıda sayılır
            print(f'GÜÇ KES HATA {i+1} tohum={tohum+i}: {type(e).__name__}: {str(e)[:300]}',flush=True)
            return None
        return sonuc

    with ThreadPoolExecutor(max_workers=isci) as havuz:
        sonuclar = list(havuz.map(dene,range(adet)))
    hata = sonuclar.count(None)
    tamam = [r for r in sonuclar if r]
    print(f'GÜÇ KES UZUN {adet} kesinti, hata={hata}, günlük onarımı={sum(g==1 for g,_,_ in tamam)}, '
          f'ayna ayrışması={sum(not a for _,_,a in tamam)}, yeni dosya={sum(y for _,y,_ in tamam)}, '
          f'tohum={tohum}..{tohum+adet-1}, {time.monotonic()-bas:.0f} sn',flush=True)
    if hata:
        sys.exit(1)


def kos(w, hedefler):
    esp,veri = kaynaklar(w)
    rastgele = random.Random(TOHUM)
    if hedefler:
        noktalar = hedefler
    else:
        ilk_baslik(w,esp,veri)
        # Veri, günlük hazırlığı ve meta veri yayımının her biri örneklenir.
        n = yazma_toplami(w,esp,veri)
        noktalar = sorted(rastgele.choices(range(1,n-1),k=12) + rastgele.choices(range(n*3//4,n-1),k=8))
        print(f'GÜÇ KES {n} yazma isteği, noktalar {noktalar}',flush=True)
    bas = time.monotonic()
    with ThreadPoolExecutor(max_workers=isci_sayisi()) as isci:
        isler = [isci.submit(kes,w,esp,veri,i,hedef) for i,hedef in enumerate(noktalar,1)]
        sonuclar = [islem.result() for islem in isler]
    if not hedefler:
        assert (GUNLUK_ACIK,False,True) in sonuclar and any(g==1 and yeni for g,yeni,_ in sonuclar), sonuclar
        # Yazı sayacının örnekleme anı, iki ayna arasındaki yazıya denk gelmeyebilir.
        # Bu ek kesim, ayrışmayı QEMU'nun gerçek imaj baytlarından gördüğünde tetiklenir.
        kes(w,esp,veri,len(noktalar)+1,None)
        noktalar.append(None)
        for i,yazici in enumerate((yabanci_dosya,yabanci_yerinde),1):
            yabanci(w,esp,veri,i,yazici)
    print(f'GÜÇ KES OK {len(noktalar)} SIGKILL, tohum={TOHUM}, {time.monotonic()-bas:.3f}s',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin',type=Path)
    secim = parser.add_mutually_exclusive_group()
    secim.add_argument('--hedef',type=int,action='append')
    secim.add_argument('--ayna-kes',action='store_true')
    secim.add_argument('--ilk-baslik',action='store_true')
    secim.add_argument('--yabanci',action='store_true',help='Kesintiden sonra başka sistem yazar')
    secim.add_argument('--adet',type=int,help='Uzun koşu: bu kadar tohumlu kesinti')
    parser.add_argument('--tohum',type=int,default=TOHUM)
    parser.add_argument('--isci',type=int,default=isci_sayisi())
    a=parser.parse_args()
    w=a.dizin.resolve()
    if a.ilk_baslik:
        ilk_baslik(w,*kaynaklar(w))
    elif a.yabanci:
        for i,yazici in enumerate((yabanci_dosya,yabanci_yerinde),1):
            yabanci(w,*kaynaklar(w),i,yazici)
    elif a.adet:
        uzun(w,a.adet,a.tohum,a.isci)
    else:
        kos(w,[None] if a.ayna_kes else a.hedef)
