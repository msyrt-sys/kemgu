"""JBD olaylarını debugfs ile üret, QEMU görünümünü ana makinede oynatılmış kopyayla karşılaştır."""

from hashlib import file_digest
import os
from pathlib import Path
import shutil
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, FAT_LEN, gpt
from dalga12_kahin import boot
from surec_elf import CODEGEN, derle
from surec_imaj import imajlar


BLOK=1024


def debug(imaj,*args):
    return subprocess.run(['debugfs',*args,imaj],check=True,capture_output=True).stdout


def blok(imaj,ad):
    return int(debug(imaj,'-R',f'blocks {ad}').split()[0])


def ozet(imaj):
    with imaj.open('rb') as f:
        return file_digest(f,'sha256').digest()


def fikstur(w):
    kirli=w/'kirli.ext3'
    subprocess.run(['mke2fs','-q','-F','-t','ext3','-b',str(BLOK),kirli,'32768'],check=True)
    eski=b'eski\n'
    for ad in ('eski.txt','iptal.txt'):
        (w/ad).write_bytes(eski)
        debug(kirli,'-w','-R',f'write {w/ad} /{ad}')
    elf=w/'izin.elf'
    derle(Path(CODEGEN),Path('test/kullanici/izin.kem'),elf)
    # Önbellekten copyfile ile dönen ELF'in konak izinleri farklı olabilir.
    # Çalışma bitini yalnız ext3 sınama imajındaki dosyaya ver.
    debug(kirli,'-w','-R',f'write {elf} /izin.elf')
    debug(kirli,'-w','-R','set_inode_field /izin.elf mode 0100755')
    assert b'Mode:  0755' in debug(kirli,'-R','stat /izin.elf')
    program=elf.read_bytes()
    assert program.count(b'IZIN ELF\0')==1
    sıra=program.index(b'IZIN ELF\0')//BLOK
    kod=int(debug(kirli,'-R',f'bmap /izin.elf {sıra}'))
    kok=blok(kirli,'/')
    veri=blok(kirli,'/eski.txt')
    iptal=blok(kirli,'/iptal.txt')
    with kirli.open('rb') as f:
        f.seek(kok*BLOK)
        dizin=f.read(BLOK)
    assert dizin.count(b'eski.txt')==1
    # İlk işlem hem dizin kaydını hem ona ait veri blokunu değiştirir.
    # İkinci işlem bir önceki iptal.txt yamasını geri çeker.
    elf_bloku=program[sıra*BLOK:(sıra+1)*BLOK].ljust(BLOK,b'\0')
    (w/'islem.bin').write_bytes(dizin.replace(b'eski.txt',b'yeni.txt')+b'yeni\n'.ljust(BLOK,b'\0')+
                               b'hata\n'.ljust(BLOK,b'\0')+elf_bloku.replace(b'IZIN ELF',b'YENI ELF'))
    (w/'eksik.bin').write_bytes(b'eksik'.ljust(BLOK,b'\0'))
    komut=w/'gunluk.debugfs'
    komut.write_text(f'journal_open\njournal_write -b {kok},{veri},{iptal},{kod} {w/"islem.bin"}\n'
                     f'journal_write -r {iptal}\njournal_write -c -b {veri} {w/"eksik.bin"}\n'
                     'journal_close\n',encoding='utf-8')
    debug(kirli,'-w','-f',komut)
    assert debug(kirli,'-R','cat /eski.txt')==eski
    temiz=w/'oynatilmis.ext3'
    shutil.copyfile(kirli,temiz)
    debug(temiz,'-w','-R','journal_run')
    fsck=subprocess.run(['e2fsck','-fn',temiz],check=True,capture_output=True,env={**os.environ,'LC_ALL':'C'})
    assert b'Fix?' not in fsck.stdout+fsck.stderr and b'skipping journal recovery' not in fsck.stderr
    yeni=debug(temiz,'-R','cat /yeni.txt')
    assert yeni==b'yeni\n' and debug(temiz,'-R','cat /iptal.txt')==eski
    assert debug(temiz,'-R','cat /izin.elf')==program.replace(b'IZIN ELF',b'YENI ELF')
    bozuk=w/'bozuk.ext3'
    shutil.copyfile(kirli,bozuk)
    gunluk=blok(kirli,'<8>')
    with bozuk.open('r+b') as f:
        f.seek(gunluk*BLOK)
        f.write(bytes(4))
    return kirli,bozuk,yeni,eski


def kos(w):
    w=w.resolve()
    kirli,bozuk,yeni,eski=fikstur(w)
    for imaj in (kirli,bozuk):
        with imaj.open('r+b') as f:
            f.truncate(FAT_LEN*512)
    usb,_,sata=imajlar(w,{})
    nvme,_=gpt(w/'ext3-nvme.img',[(kirli,0,DATA),(bozuk,0,DATA)])
    once=ozet(nvme.disk)
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        c.run('bagla ext3 nvme0p2 /mnt/bozuk',b'HATA ext3 gunluk super bloku\n')
        c.run('bagla ext3 nvme0p1 /mnt/gunluk')
        c.run('cat /mnt/gunluk/yeni.txt',yeni)
        c.run('cat /mnt/gunluk/iptal.txt',eski)
        c.run('baslat /mnt/gunluk/izin.elf',b'YENI ELF\n[izin.elf pid=1 cikis=0]\n')
        c.run('cat /mnt/gunluk/eski.txt',b'HATA bulunamadi\n')
        c.run('yaz /mnt/gunluk/yeni.txt degisti',b'HATA ext2 salt okunur\n')
        c.shutdown()
    assert once==ozet(nvme.disk), 'Salt okunur ext3 diski değişti'
    print('EXT3 JBD OK keşif, kesinleşmiş dizin ve veri, geri çekilen blok, eksik işlem ve salt okuma')


if __name__=='__main__':
    kos(Path(sys.argv[1]))
