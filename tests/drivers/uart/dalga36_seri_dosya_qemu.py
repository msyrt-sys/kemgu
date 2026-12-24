"""UEFI konuğundan seri PTY ile CRC32 denetimli dosya alınmasını ölç."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys

from dalga36_pty_qemu import bekle, qemu_pty, uefi_komutu
from seri_kosucu import SeriKosucu, seri_dosya_coz
from surec_imaj import usb_hazirla


VERI = bytes((i * 37 + i // 9) & 255 for i in range(65536))
KONUK = '/diskler/sata0p2/veri/ornek.bin'


def reddet(cikti, tani):
    try:
        seri_dosya_coz(cikti)
    except ValueError as hata:
        assert tani in str(hata), hata
    else:
        raise AssertionError('Seri dosya ayrıştırıcısı bozuk girdiyi kabul etti')


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = Path('test/ornekler/kem_os_x86_kabuk.kem')
    if sabotaj:
        s = kaynak.read_text()
        once = 'kd_hex_n(crc,8)'
        assert s.count(once) == 1
        kaynak = w/'kem_os_x86_kabuk.kem'
        kaynak.write_text(s.replace(once,'kd_hex_n(crc^1,8)'))
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={**os.environ,
        'UEFI_YALNIZ_DERLE':'1','UEFI_CALISMA_DIZINI':str(w),'UEFI_DERLEYICI':derleyici,
        'UEFI_KAYNAK':str(kaynak)})
    disk,_ = usb_hazirla(w,{},ic_acilis=True,dosyalar={'ornek.bin':VERI,'bos.bin':b'', 'buyuk.bin':VERI+b'x'})
    qemu = uefi_komutu(w) + ['-drive',f'file={disk.disk},if=none,id=d0,format=raw',
        '-device','ide-hd,drive=d0,bus=ide.0,bootindex=1','-nic','none',
        '-device','qemu-xhci,id=x','-device','usb-kbd,bus=x.0']
    gunluk = w/'seri.jsonl'
    dosya = w/'alinan.bin'
    dosya.write_bytes(b'onceki kayit')
    gunluk.unlink(missing_ok=True)
    with qemu_pty(w,qemu) as (proc,qmp,hedef):
        argv = [sys.executable,'tools/donanim/seri_kosucu.py','--hedef',hedef,'--gunluk',gunluk,
                '--al',KONUK,'--cikti',dosya,'--sure','25']
        with (w/'seri.log').open('wb') as log, subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT) as kosucu:
            try:
                bekle('Dosya alıcısı PTY için hazır',gunluk.is_file,surec=kosucu)
                qmp.call('cont')
                kod = kosucu.wait(timeout=55)
            finally:
                if kosucu.poll() is None:
                    kosucu.kill()
        if sabotaj:
            assert kod==1 and 'CRC32 eşleşmedi' in (w/'seri.log').read_text()
            assert dosya.read_bytes()==b'onceki kayit'
        assert kod==0, (w/'seri.log').read_text()
        assert dosya.read_bytes()==VERI
        with gunluk.open('a',encoding='utf-8') as log, SeriKosucu(hedef,log) as seri:
            assert seri_dosya_coz(seri.komut('seri dosya /diskler/sata0p2/veri/bos.bin'))==b''
            assert b'HATA' in seri.komut('seri dosya /diskler/sata0p2/veri/buyuk.bin')
            olmayan = seri.komut('seri dosya /yok.txt')
            assert b'HATA bulunamadi' in olmayan, olmayan
            reddet(olmayan,'başlığı eksik')
            assert b'HATA' not in seri.komut('bagla --yazilabilir sata0p2')
            assert b'HATA' not in seri.komut('donanim kaydet /diskler/sata0p2/donanim.txt')
            kaynak_rapor = seri.komut('cat /diskler/sata0p2/donanim.txt')
            sonuc = seri.komut('seri dosya /diskler/sata0p2/donanim.txt')
            rapor = seri_dosya_coz(sonuc)
            assert b'CPU ' in rapor and b'ACPI_TABLO ' in rapor
            assert rapor in kaynak_rapor, (rapor[-120:],kaynak_rapor[-120:])
            reddet(sonuc.replace(b'SERIVERI 1 ',b'SERIVERI 0 ',1),'parça sırası')
            reddet(sonuc.split(b'SERISON',1)[0],'bitişi eksik')
        assert not list(w.glob('.seri-*'))
    print(f'SERİ DOSYA OK {len(VERI)} bayt SHA256 {hashlib.sha256(VERI).hexdigest()}, '
          f'boş dosya ve {len(rapor)} bayt donanım raporu')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj',action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(),a.derleyici,a.sabotaj)
