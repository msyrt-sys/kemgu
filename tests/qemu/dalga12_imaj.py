"""QEMU için üç bağımsız disk ve her FAT32 bölümünün doğrulanabilir sınırları."""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
import errno
import os
import shutil
import struct
import uuid
import zlib

from fat_yazici import BLOK_BOYU, BOS_BLOK, hazirla
from uefi_imaj import hazirla_uefi

SECTOR = 512
DATA = uuid.UUID('EBD0A0A2-B9E5-4433-87C0-68B6B72699C7')
KEMGU = uuid.UUID('9A601CA3-37DD-5890-B72D-64972F96F29D')
ESP = uuid.UUID('C12A7328-F81F-11D2-BA4B-00A0C93EC93B')
FAT_LEN = 64 * 1024**2 // SECTOR
SATA_IMZA = 0x98F0D0C2
SATA_TABAN = Path('build/dalga12-sata.img')


@dataclass(frozen=True)
class Parti:
    disk: Path
    no: int
    start: int
    count: int
    sig: bytes
    kind: int

    def read(self):
        with self.disk.open('rb') as f:
            f.seek(self.start * SECTOR)
            data = f.read(self.count * SECTOR)
        assert len(data) == self.count * SECTOR
        return data


def guid(name):
    return uuid.uuid5(uuid.NAMESPACE_DNS, 'kemgu-dalga12-' + name).bytes_le


def kopyala(dst, src, bas=0, *, sektor=FAT_LEN):
    with src.open('rb', buffering=0) as f:
        f.seek(bas*SECTOR)
        kalan=sektor*SECTOR
        son=f.tell()+kalan
        assert son <= os.fstat(f.fileno()).st_size, 'Bölüm kaynak imajı aşıyor'
        seyrek=hasattr(os, 'SEEK_DATA')
        while kalan:
            al=min(kalan,BLOK_BOYU)
            chunk=f.read(al)
            assert len(chunk)==al
            if chunk==BOS_BLOK[:al]:
                dst.seek(al,1)
                # Yalnız dosya sisteminin boş bildirdiği tam blokları atla.
                # Son parçayı ve veri içeren blokları yine bayt bayt karşılaştır.
                if seyrek and kalan-al >= BLOK_BOYU:
                    konum=f.tell()
                    try:
                        veri=os.lseek(f.fileno(),konum,os.SEEK_DATA)
                    except OSError as hata:
                        if hata.errno == errno.ENXIO:
                            veri=son
                        elif hata.errno in (errno.EINVAL, errno.ENOTSUP, errno.ENOSYS):
                            seyrek=False
                            veri=konum
                        else:
                            raise
                    bos=(min(son,veri)-konum)//BLOK_BOYU*BLOK_BOYU
                    f.seek(konum+bos)
                    dst.seek(bos,1)
                    kalan-=bos
            else:
                dst.write(chunk)
            kalan-=al


def gpt(path, volumes, *, bolum_sektor=FAT_LEN, kemgu_sektor=None, kurulu_gpt=False, bolum_boylari=None):
    entries = bytearray(128 * 128)
    partitions = []
    first = 2048
    for i, (src, offset, type_guid) in enumerate(volumes):
        # Parti doğrudan FAT verisini gösterir. Kimlik sektörü GPT aralığına dahildir.
        veri = first + int(type_guid == KEMGU)
        adet = kemgu_sektor if type_guid == KEMGU and kemgu_sektor is not None else bolum_sektor
        if bolum_boylari is not None:
            adet = bolum_boylari.get(type_guid, adet)
        sig = guid(f'{path.stem}-{i}')
        if kurulu_gpt:
            # Kurucuda bölüm imzasının ilk baytı disk kimliği ile sıra
            # numarasının XOR'udur. EFI veri bölümünü buradan eşler.
            kimlik = guid(path.stem)
            sig = bytes([kimlik[0] ^ (i + 1)]) + kimlik[1:]
        struct.pack_into('<16s16sQQQ', entries, i*128, type_guid.bytes_le, sig,
                         first, veri + adet - 1, 0)
        partitions.append(Parti(path,i+1,veri,adet,sig,2))
        first = veri + adet
    sectors = first + 33
    mbr = bytearray(SECTOR)
    mbr[447:450] = bytes((0, 2, 0))
    mbr[451:454] = bytes((255, 255, 255))
    mbr[450] = 0xEE
    struct.pack_into('<II', mbr, 454, 1, sectors-1)
    mbr[510:] = b'\x55\xaa'

    def header(at, other, table):
        h = bytearray(SECTOR)
        struct.pack_into('<8sIIIIQQQQ16sQIII', h, 0, b'EFI PART', 0x10000, 92,
                         0, 0, at, other, 34, sectors-34, guid(path.stem),
                         table, 128, 128, zlib.crc32(entries))
        struct.pack_into('<I', h, 16, zlib.crc32(h[:92]))
        return h

    with path.open('wb') as f:
        f.write(mbr)
        f.write(header(1,sectors-1,2))
        f.write(entries)
        for p, (src, offset, tur) in zip(partitions, volumes):
            if tur == KEMGU:
                h = bytearray(SECTOR)
                struct.pack_into('<8s16s16sQQ', h, 0, b'KEMGU801', guid(path.stem),
                                 p.sig, p.start-1, p.start+p.count-1)
                struct.pack_into('<I', h, 508, zlib.crc32(h[:508]))
                f.seek((p.start-1)*SECTOR)
                f.write(h)
            f.seek(p.start*SECTOR)
            kopyala(f,src,offset,sektor=p.count)
        f.seek((sectors-33)*SECTOR)
        f.write(entries)
        f.write(header(sectors-1,1,sectors-33))
    return partitions


def mbr(path, source, offset, signature):
    boot = bytearray(SECTOR)
    struct.pack_into('<I',boot,440,signature)
    struct.pack_into('<BBBBBBBBII',boot,446,0x80,32,33,0,0x0C,255,255,255,2048,FAT_LEN)
    boot[510:] = b'\x55\xaa'
    with path.open('wb') as f:
        f.write(boot)
        f.seek(2048*SECTOR)
        kopyala(f,source,offset)
        f.truncate()
    return Parti(path,1,2048,FAT_LEN,struct.pack('<I',signature),1)


def sata_uret():
    # Ayrı make süreçleri de yalnız tamamlanmış imajı görebilsin.
    with TemporaryDirectory(dir=SATA_TABAN.parent) as td:
        kaynak = Path(td)/'dalga12-fs.fat'
        hazirla(kaynak)
        disk = Path(td)/SATA_TABAN.name
        mbr(disk, kaynak, 0, SATA_IMZA)
        disk.replace(SATA_TABAN)


def sata_hazirla(w, source):
    disk = w/SATA_TABAN.name
    if os.environ.get('KEMGU_DALGA12_ORTAK') != '1':
        # Betik doğrudan da çalıştırılabilir.
        hazirla(source)
        return mbr(disk, source, 0, SATA_IMZA)

    # QEMU'ya ve yazma deneylerine ortak dosya tanıtıcısı verme.
    sektor = 2048 + FAT_LEN
    if disk.exists() and disk.samefile(SATA_TABAN):
        raise ValueError('Konuk diski ortak taban olamaz')
    if SATA_TABAN.stat().st_size != sektor * SECTOR:
        raise ValueError('Dalga 12 SATA imajı yanlış boyda')
    with disk.open('wb') as hedef:
        kopyala(hedef, SATA_TABAN, sektor=sektor)
        hedef.truncate()
    with source.open('wb') as hedef:
        kopyala(hedef, disk, 2048)
        hedef.truncate()
    return Parti(disk, 1, 2048, FAT_LEN, struct.pack('<I', SATA_IMZA), 1)


def images(w, mode):
    source = w/'dalga12-fs.fat'
    sata = sata_hazirla(w, source)
    boot = w/'dalga12-boot-gpt.img'
    hazirla_uefi(boot,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf')
    nvme, = gpt(w/'dalga12-nvme.img', [(source,0,DATA)])
    if mode == 'gpt':
        usb = gpt(w/'dalga12-usb.img', [(boot,2048,ESP),(source,0,DATA)])
    else:
        usb = [mbr(w/'dalga12-usb.img',boot,2048,0x72CB901E)]
    return usb,nvme,sata

def veri_haricinde_ozet(veri):
    """Veri bölümünün dışı bayt bayt, içindeki kullanıcı dosyaları ad ve içerikle ölçülür."""
    import hashlib
    from dalga12_fat import Fat
    h=hashlib.sha256()
    with veri.disk.open('rb') as disk:
        kalan=veri.start*512
        while kalan:
            b=disk.read(min(kalan,1024*1024))
            assert b
            h.update(b)
            kalan-=len(b)
        disk.seek((veri.start+veri.count)*512)
        for b in iter(lambda:disk.read(1024*1024),b''):
            h.update(b)
    fat=Fat(veri.read())
    atla={'.gecmis','kayit/acilis.txt',*(f'kayit/acilis.{i}.txt' for i in range(1,5))}
    agac={}
    def gez(kok,ust):
        for ad,(k,boy,dizin) in fat.directory(kok).items():
            if ad in ('.','..'):
                continue
            yol=(ust+'/'+ad).lstrip('/')
            if dizin:
                if yol.casefold()!='kayit':
                    agac[yol]=None
                gez(k,yol)
            elif yol.casefold() not in atla:
                agac[yol]=hashlib.sha256(fat.chain(k)[:boy] if boy else b'').digest()
    gez(fat.root,'')
    return h.digest(),agac


if __name__ == '__main__':
    sata_uret()
