"""Dört süreç kendi fd numarasıyla ayrı FAT zincirlerine seri hizmet alır."""
from pathlib import Path
import re
from arm_blok_kahin import baslat, disk_yap, host_liste
from arm_deney_derle import deney_derle
from arm_fat_kahin import mcopy
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici


def dene(w,imaj,hiz,n):
    """Bir açılışın bütün denetimleri. Süreçlerin koştuğu işlemcilerin maskesini döndürür."""
    disk=disk_yap(w,'gpt')
    lba=host_liste(disk)[0][1]
    seri=baslat(imaj,disk,w/'seri',r'ARM FD (?:BIRLIKTE SON|KURULUM HATA)',hiz,n)
    kayit=[tuple(int(x,16) for x in satir) for satir in re.findall(
        rb'^ARM FD PID ([0-9a-f]+) CIKIS ([0-9a-f]+) TABLO ([0-9a-f]+) CPU ([0-9a-f]+) BSP ([0-9a-f]+)\r?$',seri,re.M)]
    assert [r[:2] for r in kayit]==[(i,0) for i in range(1,5)],(kayit,seri[-500:])
    assert len({r[2] for r in kayit})==4
    maske=0
    for _,_,_,cpu,sahip in kayit:
        assert sahip==1 and cpu>0, kayit
        maske |= cpu
    for i in range(1,5):
        p=w/f'P{i}.BIN'
        mcopy(disk,lba,'::'+p.name,p)
        assert p.read_bytes()==b''.join((256*i+j).to_bytes(2,'little') for j in range(8))
    return maske


if __name__=='__main__':
    with calisma_dizini(prefix='arm-fdi-derle-') as td:
        imaj=deney_derle(Path(td),'arm_fd_yalitim_konuk.kem')
        for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
            for n in (1,4):
                # Yüklü konakta vCPU'lardan biri kısa işin sonuna dek sıra alamayabilir.
                # Maske açılışlar boyunca birikir, öbür denetimler her açılışta tamdır.
                maske=acilis=0
                while maske!=(1<<n)-1 and acilis<5:
                    with calisma_dizini(prefix='arm-fdi-') as w:
                        maske|=dene(Path(w),imaj,hiz,n)
                    acilis+=1
                assert maske==(1<<n)-1,f'{hiz} {n} vCPU: {acilis} açılışta CPU maskesi {maske:#x}'
                print(f'{hiz} {n} vCPU, 4 süreç, 4 özel fd tablosu, CPU maskesi {maske:#x} ({acilis} açılış), dosya hizmeti BSP, 4 dosya; B çıkınca A ofset 2’den okudu')
