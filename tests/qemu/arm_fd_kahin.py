"""ARM EL0 dosya ABI'sini gerçek GPT diski ve host FAT32 okuyucusuyla denetler."""
from pathlib import Path
import re
from arm_blok_kahin import baslat, disk_yap, host_liste
from arm_deney_derle import deney_derle
from arm_fat_kahin import mcopy
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici


def dene(w,imaj,hiz,n):
    disk=disk_yap(w,'gpt')
    lba=host_liste(disk)[0][1]
    seri=baslat(imaj,disk,w/'seri',r'ARM ABI CIKIS [0-9a-f]+',hiz,n)
    durum,=re.findall(rb'^ARM ABI CIKIS ([0-9a-f]+)\r?$',seri,re.M)
    assert int(durum,16)==0,(durum,seri[-500:])
    p=w/'ABI.BIN'
    mcopy(disk,lba,'::ABI.BIN',p)
    assert p.read_bytes()==(2200190517).to_bytes(4,'little')
    print(f'{hiz} {n} vCPU, EL0 dosya zinciri ve host dosyası doğrulandı')


if __name__=='__main__':
    with calisma_dizini(prefix='arm-fd-derle-') as td:
        imaj=deney_derle(Path(td),'arm_fd_konuk.kem')
        for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
            with calisma_dizini(prefix='arm-fd-') as w:
                dene(Path(w),imaj,hiz,1)
            with calisma_dizini(prefix='arm-fda-') as w:
                w=Path(w)
                disk=disk_yap(w,'gpt')
                seri=baslat(Path('build/kem_os.img').resolve(),disk,w/'seri',r'ARM ABI (?:HATA|v2)',hiz)
                assert b'ARM ABI v2' in seri,seri[-500:]
                print(f'{hiz} normal bölümlü açılış EL0 dosya hizmetine ulaştı')
