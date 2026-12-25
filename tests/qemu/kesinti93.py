"""Tanı aşamaları arasında kes, aynı USB'den yeniden aç ve günlüğü geri oku."""
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory
from zlib import crc32

from bekle import bekle, seri_oku
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, Console, fsck
from dalga46_esp_gunluk import kayitlar
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def dogrula(bolum, kirli):
    # fat32_gunluk.kem: python3 -c 'print(8*512, 512-4, 6*512+65)'
    veri = bolum.read()
    h = veri[4096:4608]
    assert h[:4] == b'KGJ1' and crc32(h[:508]) == int.from_bytes(h[508:], 'little')
    assert int.from_bytes(h[8:12], 'little') == (3 if kirli else 0)
    assert (veri[65] & 1) == (veri[3137] & 1) == kirli
    fat = Fat(veri)
    fat.verify_info()
    return fat.get('/EFI/KEMGU/GUNLUK.TXT')


def kes(w, adim):
    kaynak = Path('test/ornekler/kem_os_x86_kabuk.kem')
    s = kaynak.read_text(encoding='utf-8')
    yer = '    // Son kayıt planlanamadıysa'
    assert s.count(yer) == 1
    # Konuk sonraki sürücüye geçmeden QEMU sonlandırılır.
    ek = f'''    güvensiz {{
        eğer adim=={adim} ve kd_esp_onceki_kapanis==0 {{
            bm_yaz("D93 KES");
            iken doğru {{ dma_soluklan(); }}
        }}
    }}
'''
    (w/kaynak.name).write_text(s.replace(yer, ek+yer), encoding='utf-8')
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
        os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
        UEFI_DERLEYICI='build/codegen', UEFI_KAYNAK=str(w/kaynak.name)))
    usb, nvme, sata = imajlar(w, {})
    esp = w/'tani.img'
    hazirla_uefi(esp, w/'esp/EFI/BOOT/BOOTX64.EFI', w/'k.elf', tani=True)
    bolum, _ = gpt(w/'kes.img', [(esp, 2048, ESP), (usb[1].disk, usb[1].start, DATA)])
    with boot(w, bolum, nvme, sata, ag_aygitlari=('-nic', 'none')) as (_, p, seri):
        bekle('kesinti noktası', lambda: seri_oku(seri), lambda v: b'D93 KES\n' in v,
              sure=45, surec=p)
    ilk = dogrula(bolum, True)
    assert kayitlar(ilk) == [1]
    assert b'ACILIS_ASAMA '+{11: b'XHCI/DEPOLAMA', 12: b'AG', 13: b'HDA/AC97'}[adim] in ilk
    with boot(w, bolum, nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = Console(w, q, p, seri)
        assert seri_oku(seri).count(b'ESP FAT32 GUNLUK ONARILDI') == 1
        c.shutdown()
    son = dogrula(bolum, False)
    assert kayitlar(son) == [1, 2] and son.startswith(ilk)
    assert b'ONCEKI_KAPANIS KIRLI' in son[len(ilk):]
    fsck(w, bolum, f'kes{adim}')
    print('D93 KESİNTİ OK', adim, flush=True)


if __name__ == '__main__':
    for adim in (11, 12, 13):
        with TemporaryDirectory(dir='build', prefix='kes93-') as d:
            kes(Path(d).resolve(), adim)
