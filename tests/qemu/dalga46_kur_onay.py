"""Mevcut GPT bölümleri için çizilen onay ve kurulum sonrası yeniden açılış."""
from pathlib import Path
import sys
from dalga12_fat import Fat
from dalga12_imaj import DATA,gpt
from dalga12_kahin import boot,fsck,wait_for
from dalga41_kur_qemu import acilis_konsolu,bolumler,imaj,komut,ozet
from dalga42_masaustu_kahin import uygulama_hucre
from surec_imaj import dosyali_fat,usb_hazirla

w=Path(sys.argv[1]).resolve()
usb,_=usb_hazirla(w,{})
eski=w/'eski.fat'
dosyali_fat(eski,{'eski':{'koru.txt':b'korunacak veri'}})
disk=w/'hedef-dolu.img'
bolumler_eski=gpt(disk,[(eski,0,DATA)]*3)
nvme=bolumler_eski[0]
assert Fat(nvme.read()).get('/ESKI/koru.txt')==b'korunacak veri'
# Otomatik bağlanan bölümde silme yasak. Her bölümün
# BPB'sini kaldırarak bağlanmayan eski bir GPT hedefi oluştur.
with disk.open('r+b') as f:
    for bolum in bolumler_eski:
        f.seek(bolum.start*512)
        f.write(bytes(512))
sata=imaj(w,'sata-bos.img',32*2048)
bas=ozet(nvme.disk)
with boot(w,usb,nvme,sata,klavye='ps2',pci_topolojisi='kok',ag_aygitlari=('-nic','none')) as (q,p,s):
    c=acilis_konsolu(w,q,p,s)
    ilk=s.stat().st_size
    c.input('kur --sil nvme0')
    wait_for(p,lambda:b'Onay icin yazin: SIL nvme0' in s.read_bytes()[ilk:])
    uygulama_hucre(c,8,8,'KURULUM - DISK SILME ONAYI',on=0xffffff,arka=0x102040,satirlar=24)
    assert ozet(nvme.disk)==bas
    c.vurus('ret')
    wait_for(p,lambda:b'kur: silme iptal' in s.read_bytes()[ilk:])
    assert ozet(nvme.disk)==bas
    ilk=s.stat().st_size
    c.input('kur --sil nvme0')
    wait_for(p,lambda:b'Onay icin yazin: SIL nvme0' in s.read_bytes()[ilk:])
    c.input('SIL nvme0')
    wait_for(p,lambda:b'mevcut bolumler korunuyor' in s.read_bytes()[ilk:])
    assert ozet(nvme.disk)==bas
# Aynı görsel onay, bu kez boş imajda kurulumu ve USB'siz açılışı tamamlar.
nvme=imaj(w,'hedef-bos.img',160*2048)
with boot(w,usb,nvme,sata,klavye='ps2',pci_topolojisi='kok',ag_aygitlari=('-nic','none')) as (q,p,s):
    c=acilis_konsolu(w,q,p,s)
    ilk=s.stat().st_size
    c.input('kur --sil nvme0')
    wait_for(p,lambda:b'Onay icin yazin: SIL nvme0' in s.read_bytes()[ilk:])
    c.input('SIL nvme0')
    wait_for(p,lambda:s.read_bytes()[ilk:].endswith(b'KUR TAMAM\nKABUK_HAZIR\n'),seconds=90)
    c.expected=c.output()
    c.shutdown()
esp,_,_,veri=bolumler(nvme.disk)
fsck(w,esp,"kur-esp")
fsck(w,veri,"kur-veri")
assert Fat(esp.read()).get('/KEMGU/CEKIRDEK.ELF')==(w/'k.elf').read_bytes()
with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',pci_topolojisi='kok',ag_aygitlari=('-nic','none')) as (q,p,s):
    c=acilis_konsolu(w,q,p,s)
    assert b'ACILIS_BOLUMU /diskler/nvme0p1\n' in s.read_bytes()
    c.shutdown()
print('Görsel silme onayı, iptal bütünlüğü ve kurulu açılış geçti',flush=True)
