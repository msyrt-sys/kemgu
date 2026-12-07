"""Gerçek QEMU blok yazıları arasında tohumlu güç kesintisi."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import random
import signal
import struct
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

import surec_imaj
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt, mbr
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


def kaynaklar(w):
    efi = w/'esp/EFI/BOOT/BOOTX64.EFI'
    cekirdek = w/'k.elf'
    veri = w/'guckes.fat'
    surec_imaj.dosyali_fat(veri, {'bin': {'guckes.elf': (w/'guckes.elf').read_bytes()},
                                 'notlar': {DOSYA: ESKI, 'kardeş.txt': KORU}})
    esp = w/'guckes-esp.img'
    hazirla_uefi(esp, efi, cekirdek)
    return esp, veri


def yazma_sayisi(q):
    return next(v['stats']['wr_operations'] for v in q.call('query-blockstats')
                if v.get('device') == 'dusb')


def durum(ham):
    ayr, = struct.unpack_from('<H', ham, 14)
    sektor, = struct.unpack_from('<I', ham, 36)
    bas, son = ayr*512, (ayr+sektor)*512
    gunluk = struct.unpack_from('<I', ham, 8*512+8)[0] if ham[8*512:8*512+4] == b'KGJ1' else None
    return ham[65]&1, ham[bas:son]==ham[son:son+sektor*512], gunluk


def kes(w, esp, veri, sira, hedef):
    alt = Path(tempfile.mkdtemp(prefix=f'g{sira:02d}.',dir=w))
    (alt/'k.elf').symlink_to(w/'k.elf')
    usb = gpt(alt/'usb.img', [(esp, 2048, ESP), (veri, 0, DATA)])
    nvme, = gpt(alt/'nvme.img', [(veri, 0, DATA)])
    sata = mbr(alt/'sata.img', veri, 0, 0x98F0D0C2)
    part = usb[1]
    once = sha256(usb[0].read()).hexdigest()
    with boot(alt, usb[0], nvme, sata, ag_aygitlari=AG_KAPALI) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri)
        q.call('block_set_io_throttle', {'device': 'dusb', 'bps': 0, 'bps_rd': 0, 'bps_wr': 0,
                                        'iops': 0, 'iops_rd': 0, 'iops_wr': 90})
        konum = seri.stat().st_size
        c.input('calistir /ev/bin/guckes.elf')
        wait_for(p, lambda: b'KESINTI YAZ BASLADI\n' in seri.read_bytes()[konum:], seconds=10)
        bas = yazma_sayisi(q)
        alinan = []
        def yeter():
            n = yazma_sayisi(q)-bas
            if n>=hedef:
                alinan.append(n)
                return True
            return False
        wait_for(p, yeter, seconds=15)
        assert b'KESINTI YAZ BITTI\n' not in seri.read_bytes()[konum:], (sira,hedef,alinan)
        p.kill()
        assert p.wait(timeout=5) == -signal.SIGKILL, (sira,hedef)
    kirli, ayna, gunluk = durum(part.read())
    with boot(alt, usb[0], nvme, sata, ag_aygitlari=AG_KAPALI) as (q,p,seri):
        c = SurecConsole(alt,q,p,seri)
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
    print(f'GÜÇ KES {sira:02d} yazı {alinan[0]} ({hedef}), kirli={kirli}, ayna={ayna}, günlük={gunluk}, '
          f'{"eski" if kalan==ESKI else "yeni"} dosya, fsck temiz',flush=True)
    return gunluk,kalan==SON,ayna


def kos(w, hedefler):
    esp,veri = kaynaklar(w)
    rastgele = random.Random(TOHUM)
    if hedefler:
        noktalar = hedefler
    else:
        # Veri, günlük hazırlığı ve meta veri yayımının her biri örneklenir.
        noktalar = sorted(rastgele.sample(range(1,65),12) + rastgele.sample(range(65,74),4)
                          + rastgele.sample(range(74,82),4))
    bas = time.monotonic()
    with ThreadPoolExecutor(max_workers=3) as isci:
        isler = [isci.submit(kes,w,esp,veri,i,hedef) for i,hedef in enumerate(noktalar,1)]
        sonuclar = [islem.result() for islem in isler]
    if not hedefler:
        assert (GUNLUK_ACIK,False,True) in sonuclar and any(g==1 and yeni for g,yeni,_ in sonuclar), sonuclar
        assert any(g==1 and not ayni for g,_,ayni in sonuclar), sonuclar
    print(f'GÜÇ KES OK {len(noktalar)} SIGKILL, tohum={TOHUM}, {time.monotonic()-bas:.3f}s',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin',type=Path)
    parser.add_argument('--hedef',type=int,action='append')
    a=parser.parse_args()
    kos(a.dizin.resolve(),a.hedef)
