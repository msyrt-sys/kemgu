"""FAT32 disk bozukluklarını bağımsız dosfstools ve QEMU kabuğuyla karşılaştır."""
from pathlib import Path
import struct
import subprocess
import sys

from dalga12_fat import Fat
from dalga12_imaj import DATA, KEMGU, gpt, mbr
from dalga12_kahin import boot, fsck
from fat_yazici import MERHABA, hazirla, seyrek_yaz
from surec_imaj import usb_hazirla
from surec_kahin import SurecConsole


def imaj(w, kip):
    yol = w / (kip+'.fat')
    hazirla(yol)
    veri = bytearray(yol.read_bytes())
    fat = Fat(veri)
    ayr, = struct.unpack_from('<H', veri, 14)
    if kip == 'sahipsiz':
        for kume, deger in ((100, 101), (101, 0x0fffffff), (200, 0x0fffffff)):
            for taban in (ayr * 512, ayr * 512 + len(fat.fat)):
                struct.pack_into('<I', veri, taban + kume*4, deger)
        bek = b'Reclaimed 3 unused clusters'
    else:
        kok = (fat.first + fat.root - 2)*512
        dosya = veri.index(b'MERHABA TXT', kok, kok+512)
        if kip == 'capraz':
            struct.pack_into('<H', veri, dosya+26, 3)
            bek = b'share clusters'
        else:
            struct.pack_into('<I', veri, dosya+28, 513)
            bek = b'File size is 513 bytes'
    seyrek_yaz(yol, veri)
    sonuc = subprocess.run(['fsck.fat','-n',yol], capture_output=True)
    assert sonuc.returncode == 1 and bek in sonuc.stdout, (kip, sonuc.stdout, sonuc.stderr)
    return yol


def kos(w):
    usb = usb_hazirla(w, {})
    boy_yolu = imaj(w,'boy')
    # Onarım diske yazar: iç diskte yalnız KEMGU kimlikli bölüm yazılabilir ve baştan öyle bağlanır (C80-006).
    yetim, capraz, boy = gpt(w/'kontrol-nvme.img', [
        (imaj(w,'sahipsiz'),0,KEMGU), (imaj(w,'capraz'),0,DATA), (boy_yolu,0,DATA),
    ])
    sata = mbr(w/'kontrol-sata.img', boy_yolu, 0, 0x12345678)
    ilk = yetim.read()
    fat = Fat(ilk)
    bos = sum((struct.unpack_from('<I', fat.fat, k*4)[0] & 0xfffffff) == 0 for k in range(2,fat.count+2))
    with boot(w, usb[0], yetim, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        rapor = f'FSCK bos sahipsiz {bos} 3\n'.encode()
        c.run('fsck /diskler/nvme0p1', rapor)
        assert yetim.read() == ilk, 'salt okuma bir bayt yazdı'
        c.run('fsck /diskler/nvme0p2', b'HATA capraz zincir veya dongu\n')
        c.run('fsck /diskler/nvme0p3', b'HATA dosya zinciri boyutu\n')
        # Yabancı bölüm onarılamaz (aşağıda baytları da karşılaştırılır).
        c.run('fsck --onar /diskler/nvme0p2', b'HATA bolum salt okunur\n')
        # Kılavuzdaki açık bağlama isteği, zaten yazılabilir bölümde onarım yapmamalı.
        c.run('bagla --yazilabilir nvme0p1')
        # Bağlama BPB kirli bayrağını ve günlüğü günceller. FAT ve veri sabit kalır.
        bas = struct.unpack_from('<H', ilk, 14)[0] * 512
        assert yetim.read()[bas:] == ilk[bas:], 'bağlama FAT veya veriyi değiştirdi'
        c.run('fsck /diskler/nvme0p1', rapor)
        c.run('fsck --onar /diskler/nvme0p1', rapor+b'FSCK onarilan 3\n')
        c.run('fsck /diskler/nvme0p1', f'FSCK bos sahipsiz {bos+3} 0\n'.encode())
        c.shutdown()
    fsck(w, yetim, 'fsck-onar')
    fat = Fat(yetim.read())
    fat.verify_info()
    assert fat.get('/merhaba.txt') == MERHABA
    assert capraz.read() == (w/'capraz.fat').read_bytes()
    assert boy.read() == (w/'boy.fat').read_bytes()
    print('QEMU fsck: sahipsiz kümeler, çapraz zincir, boy farkı ve disk üzerinde onarım geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
