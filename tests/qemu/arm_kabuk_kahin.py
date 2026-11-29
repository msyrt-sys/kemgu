"""Tek ARM açılışında kabuk komutlarını seri istemle sürer, FAT32'yi hosttan okur."""
from pathlib import Path
import shutil
import subprocess
import sys
from arm_blok_kahin import disk_yap, host_liste
from arm_fat_kahin import mcopy, host_fat
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici


def dene(w,hiz,imaj):
    disk=disk_yap(w,'gpt')
    _, lba, _=host_liste(disk)[0]
    seri=w/'seri'
    senaryo=('pwd','mkdir ALT','cd ALT','pwd','yaz ILK.TXT Merhaba ARM','cat ILK.TXT',
             'cp ILK.TXT KOPYA.TXT','mv ILK.TXT SON.TXT','ls','sil KOPYA.TXT','cd /',
             'mkdir BOS','rmdir BOS','yaz BITTI.TXT ARM-KABUK-SON','cat BITTI.TXT')
    subprocess.run([sys.executable,'tools/qemu_arm.py','--hiz',hiz,'--sure','35',
                    '--son','ARM-KABUK-SON','--seri',seri,'--istem','kemgu> ','--',
                    '-display','none','-kernel',imaj,'-global','virtio-mmio.force-legacy=false',
                    '-drive',f'file={disk},format=raw,if=none,id=d0','-device','virtio-blk-device,drive=d0'],
                   input=('\n'.join(senaryo)+'\n').encode(),check=True)
    satir=seri.read_text().splitlines()
    for s in ('/','/ALT','Merhaba ARM','SON.TXT','KOPYA.TXT','ARM-KABUK-SON'):
        assert s in satir,(s,satir[-35:])
    assert not any(s.startswith('HATA ') for s in satir)
    cikti=w/'SON.TXT'
    mcopy(disk,lba,'::ALT/SON.TXT',cikti)
    assert cikti.read_bytes()==b'Merhaba ARM'
    for ad in ('ALT/ILK.TXT','ALT/KOPYA.TXT','BOS'):
        if shutil.which('mdir'):
            var=subprocess.run(['mdir','-i',f'{disk}@@{lba*512}','::'+ad],capture_output=True)
            assert var.returncode!=0,ad
        else:
            try:
                host_fat(disk,lba).get(ad)
            except KeyError:
                continue
            raise AssertionError(f'Silinen girdi hâlâ diskte: {ad}')
    print(f'{hiz} tek açılış, 10 komut, host son dosya ve 3 silinmiş girdi doğrulandı')


if __name__=='__main__':
    for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
        with calisma_dizini(prefix='arm-kabuk-') as w:
            dene(Path(w),hiz,Path('build/kem_os.img').resolve())
