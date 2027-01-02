#!/usr/bin/env python3
"""Bağımsız Python FAT32 + GPT ESP yazıcısı; KEMGU sürücüsü çağrılmaz."""
import argparse
import os
from pathlib import Path
import struct,zlib,uuid,subprocess,shutil
from calisma_dizini import calisma_dizini
from fat_yazici import bolum, bolumden_oku, fat_taban, seyrek_yaz, MERHABA, NOT, KAYDIR

def hazirla_uefi(path, efi, elf, ramdisk=None, **ayar):
    path = Path(path)
    efi, elf = Path(efi).read_bytes(), Path(elf).read_bytes()
    girdiler = dict(efi=efi, elf=elf, ramdisk=Path(ramdisk).read_bytes() if ramdisk else None, **ayar)
    if os.environ.get('KEMGU_IMAJ_ONBELLEK') == '1' and os.environ.get('KEMGU_CEKIRDEK_ONBELLEK') != '0':
        from imaj243 import paylas
        paylas(path, lambda: disk_uret(**girdiler), __file__, girdiler)
    else:
        seyrek_yaz(path, disk_uret(**girdiler))
    # Her özel kopya aynı bağımsız okuyucudan ve fsck'den geçer.
    boot_yol = '/EFI/BOOT/BOOTAA64.EFI' if arm_efi(efi) else '/EFI/BOOT/BOOTX64.EFI'
    alanlar = ('guven_pem', 'yayinci_anahtari', 'guncel_indir', 'masaustu', 'ssh', 'masa_menu', 'duvar')
    fsck_var = esp_dogrula(path.parent, bolum(path), efi, elf, boot_yol, **{k: ayar.get(k) for k in alanlar})
    print(f'UEFI_IMAJ OK: GPT ESP {path.stat().st_size} bayt; EFI={len(efi)}, ELF={len(elf)}, FAT iki kopya, Python okuyucu + '+('fsck temiz' if fsck_var else 'fsck yok'),flush=True)


def arm_efi(efi):
    pe, = struct.unpack_from('<I', efi, 60)
    return efi[pe:pe+6] == b'PE\x00\x00\x64\xaa'


def disk_uret(efi,elf,ramdisk,*,ntp_otomatik=False, hub_acilisi=False, ayar=None, guven_pem=None,
                yayinci_anahtari=None, guncel_indir=None, masaustu=None, masa_menu=None, duvar=None, ssh=None,
                 tani=False, panik=False, tani_ayar=None, esp_yuvalar=None, esp_doldur=False, kur_imza=None):
    b = fat_taban(kaydir=True)
    sb=512;ayr=struct.unpack_from('<H',b,14)[0];fs=struct.unpack_from('<I',b,36)[0]
    ilk=ayr+2*fs;toplam=len(b)//sb
    sonraki=struct.unpack_from('<I',b,512+492)[0];baslangic=sonraki
    def koy(c,data):b[(ilk+c-2)*sb:(ilk+c-2)*sb+len(data)]=data
    def ayir(data):
        nonlocal sonraki
        n=max(1,(len(data)+sb-1)//sb);ilk_kume=sonraki
        assert sonraki+n<=toplam-ilk+2,'FAT dolu'
        for i in range(n):
            for fat in (ayr,ayr+fs):struct.pack_into('<I',b,fat*sb+(sonraki+i)*4,sonraki+i+1 if i+1<n else 0xfffffff)
        koy(sonraki,data);sonraki+=n;return ilk_kume
    def entry(name,c,size=0,directory=False):
        assert len(name)==11
        e=bytearray(32);e[:11]=name;e[11]=16 if directory else 32
        struct.pack_into('<H',e,20,c>>16);struct.pack_into('<HI',e,26,c&65535,size)
        struct.pack_into('<H',e,24,((2026-1980)<<9)|(1<<5)|1)
        return e
    efidir=ayir(bytes(512));bootdir=ayir(bytes(512));uretici=ayir(bytes(512));kerneldir=ayir(bytes(512))
    assert efi[:2]==b'MZ' and elf[:4]==b'\x7fELF'
    arm64=arm_efi(efi)
    boot_ad=b'BOOTAA64EFI' if arm64 else b'BOOTX64 EFI'
    boot_yol='/EFI/BOOT/BOOTAA64.EFI' if arm64 else '/EFI/BOOT/BOOTX64.EFI'
    efifile=ayir(efi);uretici_efi=ayir(efi);elffile=ayir(elf)
    def directory(c,parent,children):koy(c,entry(b'.          ',c,directory=True)+entry(b'..         ',parent,directory=True)+children)
    directory(efidir,0,entry(b'BOOT       ',bootdir,directory=True)+entry(b'KEMGU      ',uretici,directory=True))
    directory(bootdir,efidir,entry(boot_ad,efifile,len(efi)))
    uretici_girdiler=entry(b'KEMGU   EFI',uretici_efi,len(efi))
    if tani:
        uretici_girdiler+=entry(b'TANI    AC ',0)
    if panik:
        uretici_girdiler+=entry(b'PANIK   TXT',ayir(bytes(4096)),4096)
    if tani_ayar is not None:
        if not 1 <= len(tani_ayar) <= 1024:
            raise ValueError('EFI AYAR.TXT boyutu 1 ile 1024 bayt arasında olmalı')
        uretici_girdiler+=entry(b'AYAR    TXT',ayir(tani_ayar),len(tani_ayar))
    if kur_imza is not None:
        if len(kur_imza) != 3*128 or not tani_ayar or not yayinci_anahtari:
            raise ValueError("Kurulum imzası, ayarı veya yayıncı anahtarı eksik")
        uretici_girdiler+=entry(b'KUR     IMZ',ayir(kur_imza),len(kur_imza))
    if esp_yuvalar is not None:
        for yuva, (cekirdek, kayit) in zip((b'A', b'B'), esp_yuvalar, strict=True):
            uretici_girdiler+=entry(b'KERN-'+yuva+b'  ELF',ayir(cekirdek),len(cekirdek))
            uretici_girdiler+=entry(b'YUVA-'+yuva+b'  DAT',ayir(kayit),len(kayit))
    directory(uretici,efidir,uretici_girdiler)
    cekirdek=entry(b'CEKIRDEKELF',elffile,len(elf))
    if ntp_otomatik:
        cekirdek+=entry(b'NTP     OTO',0)
    if ayar is not None:
        cekirdek+=entry(b'AYAR    TXT',ayir(ayar),len(ayar))
    if guven_pem is not None:
        if not 1 <= len(guven_pem) <= 524288:
            raise ValueError('Güven paketi boyut sınırı')
        cekirdek+=entry(b'KOKLER  PEM',ayir(guven_pem),len(guven_pem))
    if yayinci_anahtari is not None:
        if len(yayinci_anahtari)!=32:
            raise ValueError('Yayıncı Ed25519 açık anahtarı 32 bayt olmalı')
        cekirdek+=entry(b'YAYINCI PUB',ayir(yayinci_anahtari),32)
    if guncel_indir is not None:
        if not guncel_indir.startswith(b'\x7fELF'):
            raise ValueError('Güncelleme indirme aracı ELF olmalı')
        cekirdek+=entry(b'INDIR   ELF',ayir(guncel_indir),len(guncel_indir))
    if masaustu is not None:
        if not masaustu.startswith(b'\x7fELF'):
            raise ValueError('Masaüstü uygulaması ELF olmalı')
        cekirdek+=entry(b'MASAUSTUELF',ayir(masaustu),len(masaustu))
    if ssh is not None:
        if not ssh.startswith(b'\x7fELF'):
            raise ValueError('SSH istemcisi ELF olmalı')
        cekirdek+=entry(b'SSH     ELF',ayir(ssh),len(ssh))
    if masa_menu is not None:
        if not 1 <= len(masa_menu) <= 1024:
            raise ValueError('Masaüstü menü boyutu')
        cekirdek+=entry(b'MENU    TXT',ayir(masa_menu),len(masa_menu))
    if duvar is not None:
        if not 1 <= len(duvar) <= 524288:
            raise ValueError('Duvar kâğıdı dosya boyutu')
        cekirdek+=entry(b'DUVAR      ',ayir(duvar),len(duvar))
    if esp_doldur:
        assert ramdisk is None and not hub_acilisi
        dolgu = bytes((toplam-ilk+2-sonraki)*sb)
        cekirdek += entry(b'DOLU    BIN', ayir(dolgu), len(dolgu))
    directory(kerneldir,0,cekirdek)
    root=ilk*sb;end=root
    while b[end]!=0:end+=32
    assert end+96<=root+sb
    b[end:end+64]=entry(b'EFI        ',efidir,directory=True)+entry(b'KEMGU      ',kerneldir,directory=True)
    ekler=[]
    if hub_acilisi:
        # OVMF iç kabuğu hub arkasındaki birimi FS0 olarak eşler. Gerçek EFI aygıt yolu korunur.
        efi_yolu=boot_yol.replace('/','\\').encode('ascii')
        ekler.append((b'STARTUP NSH',b'fs0:'+efi_yolu+b'\r\n'))
    if ramdisk is not None:
        ekler.append((b'RAMDISK IMG',ramdisk))
    yer=end+64
    for ad,veri in ekler:
        if yer==root+sb:
            ek=ayir(bytes(sb))
            for kop in (ayr,ayr+fs): struct.pack_into('<I',b,kop*sb+8,ek)
            yer=(ilk+ek-2)*sb
        b[yer:yer+32]=entry(ad,ayir(veri),len(veri))
        yer+=32
    label=b'KEMGU10    ';b[root:root+11]=label
    for off in (0,6*sb):
        b[off+71:off+82]=label;struct.pack_into('<I',b,off+28,2048)
    for off in (sb,7*sb):
        free=struct.unpack_from('<I',b,off+488)[0]
        ipucu=sonraki if sonraki<toplam-ilk+2 else 0xffffffff
        struct.pack_into('<II',b,off+488,free-(sonraki-baslangic),ipucu)
    bas=2048;son=bas+toplam-1;n=son+34
    disk=bytearray(n*sb);disk[bas*sb:(son+1)*sb]=b
    # UEFI 2.10 §5.2.3: koruyucu MBR'nin başlangıç/son CHS alanları da doldurulur.
    disk[447:450]=bytes([0,2,0])
    cylinder,hs=divmod(n-1,255*63);head,sector=divmod(hs,63)
    disk[451:454]=bytes([head,(sector+1)|((cylinder>>8)<<6),cylinder&255]) if cylinder<=1023 else bytes([255]*3)
    disk[510:512]=b'\x55\xaa';disk[450]=0xee;struct.pack_into('<II',disk,454,1,n-1)
    entries=bytearray(128*128)
    entries[:16]=uuid.UUID('C12A7328-F81F-11D2-BA4B-00A0C93EC93B').bytes_le
    entries[16:32]=uuid.uuid5(uuid.NAMESPACE_DNS,'kemgu-uefi-esp').bytes_le
    struct.pack_into('<QQQ',entries,32,bas,son,0);entries[56:70]='KEMGU10'.encode('utf-16le')
    def header(lba,alt,tablo):
        h=bytearray(sb);struct.pack_into('<8sIIIIQQQQ16sQIII',h,0,b'EFI PART',0x10000,92,0,0,lba,alt,34,n-34,uuid.uuid5(uuid.NAMESPACE_DNS,'kemgu-uefi-disk').bytes_le,tablo,128,128,zlib.crc32(entries))
        struct.pack_into('<I',h,16,zlib.crc32(h[:92]));return h
    disk[2*sb:34*sb]=entries;disk[(n-33)*sb:(n-1)*sb]=entries
    disk[sb:2*sb]=header(1,n-1,2);disk[(n-1)*sb:]=header(n-1,1,n-33)
    return disk


def esp_dogrula(dizin, esp, efi, elf, boot_yol, guven_pem=None, yayinci_anahtari=None,
                guncel_indir=None, masaustu=None, ssh=None, masa_menu=None, duvar=None):
    """İmaj ve bağımsız tur kopyasında aynı FAT içeriğini ve zincirleri denetle."""
    assert bolumden_oku(esp, boot_yol) == efi
    assert bolumden_oku(esp, '/EFI/KEMGU/KEMGU.EFI') == efi
    assert bolumden_oku(esp, '/KEMGU/CEKIRDEK.ELF') == elf
    if guven_pem is not None:
        assert bolumden_oku(esp, '/KEMGU/KOKLER.PEM') == guven_pem
    if yayinci_anahtari is not None:
        assert bolumden_oku(esp, '/KEMGU/YAYINCI.PUB') == yayinci_anahtari
    if guncel_indir is not None:
        assert bolumden_oku(esp, '/KEMGU/INDIR.ELF') == guncel_indir
    if masaustu is not None:
        assert bolumden_oku(esp, '/KEMGU/MASAUSTU.ELF') == masaustu
    if ssh is not None:
        assert bolumden_oku(esp, '/KEMGU/SSH.ELF') == ssh
    if masa_menu is not None:
        assert bolumden_oku(esp, '/KEMGU/MENU.TXT') == masa_menu
    if duvar is not None:
        assert bolumden_oku(esp, '/KEMGU/DUVAR') == duvar
    assert bolumden_oku(esp, '/merhaba.txt') == MERHABA
    assert bolumden_oku(esp, '/belgeler/not.txt') == NOT
    assert bolumden_oku(esp, '/kaydir.txt') == KAYDIR
    # [D-903] `fsck.fat` (dosfstools) her konakta yok — Windows CI'da `FileNotFoundError` ile imaj kurulumu
    # düşüyordu (#368). Emsal `tools/codex/b8.py`: varsa çalıştır, yoksa AÇIKÇA bildir (sessiz geçme yok);
    # imaj içeriği yukarıdaki Python okuyucu ile her konakta doğrulanır.
    fsck_var=shutil.which('fsck.fat') is not None
    if fsck_var:
        with calisma_dizini(dir=dizin, soket=False) as tmp:
            fat=Path(tmp)/'esp.fat';seyrek_yaz(fat,esp);subprocess.run(['fsck.fat','-n',str(fat)],check=True)
    else:
        print('ATLANDI (fsck.fat yok): ESP fsck denetimi; yalnız Python okuyucuyla doğrulandı',flush=True)
    return fsck_var


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path')
    p.add_argument('efi')
    p.add_argument('elf')
    p.add_argument('ramdisk',nargs='?')
    p.add_argument('--yayinci',type=Path)
    p.add_argument('--indir',type=Path)
    p.add_argument('--masaustu',type=Path)
    p.add_argument('--duvar',type=Path)
    p.add_argument('--ssh',type=Path)
    a=p.parse_args()
    anahtar=a.yayinci.read_bytes() if a.yayinci else None
    indir=a.indir.read_bytes() if a.indir else None
    masaustu=a.masaustu.read_bytes() if a.masaustu else None
    duvar=a.duvar.read_bytes() if a.duvar else None
    ssh=a.ssh.read_bytes() if a.ssh else None
    hazirla_uefi(a.path,a.efi,a.elf,a.ramdisk,yayinci_anahtari=anahtar,guncel_indir=indir,masaustu=masaustu,duvar=duvar,ssh=ssh)
