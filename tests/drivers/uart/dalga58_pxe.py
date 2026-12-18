"""İmzalı G6 girişini yalnız OVMF ve yalıtılmış QEMU kullanıcı ağıyla sına."""
from concurrent.futures import ThreadPoolExecutor
import os
import base64
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from dalga36_pty_qemu import qemu_pty, uefi_komutu, SeriKosucu

sys.path.insert(0, 'tools/g6')
from imaj import uret
from surec_imaj import dosyali_fat
from dalga12_fat import Fat
from rapor import donanim, sol_oku
from sure import olc
from uefi_imaj import hazirla_uefi


def derle(w, c):
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
        os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
        UEFI_DERLEYICI='build/'+c, UEFI_KAYNAK='test/ornekler/kem_os_x86_kabuk.kem'))


def indirme_ms(yol):
    veri = bytearray()
    bas = None
    for satir in yol.read_text().splitlines():
        parca = json.loads(satir)
        if parca['yon'] == 'al':
            veri.extend(base64.b64decode(parca['baytlar'], validate=True))
            an = datetime.fromisoformat(parca['zaman'])
            if bas is None and b'KEMGU EFI TFTP BASLA\r\n' in veri:
                bas = an
            if b'KEMGU EFI TFTP BITTI\r\n' in veri:
                assert bas and bas <= an
                return round((an-bas).total_seconds()*1000)
    raise AssertionError('İndirme süresi ölçülemedi')


def onbellek(w):
    disk = w/'deney.fat'
    ad = 'K58CACHE.BIN'
    paket = (w/'KEMGU.KGU').read_bytes()
    boy = 16*1024*1024
    dosyali_fat(disk, {'': {ad: b'K58CACHE'.ljust(boy, b'\0')}})
    for kip in ('ilk', 'isabet', 'onar', 'eski', 'koru'):
        if kip in ('onar', 'eski', 'koru'):
            # Sırasıyla gövdeyi, özeti veya dosyanın izin işaretini boz.
            bozuk = bytearray(Fat(disk.read_bytes()).get(ad))
            bozuk[{'onar': 8+len(paket)-1, 'eski': 8+32, 'koru': 0}[kip]] ^= 1
            dosyali_fat(disk, {'': {ad: bozuk}})
        deney(w, kip, disk)
        fat = Fat(disk.read_bytes())
        fat.verify_info()
        beklenen = bozuk if kip == 'koru' else (b'K58CACHE'+paket).ljust(boy, b'\0')
        assert fat.get(ad) == beklenen


def deney(w, kip, disk=None):
    dizin = w/kip
    dizin.mkdir()
    kok = dizin/'tftp'
    kok.mkdir()
    (kok/'KEMGU.EFI').write_bytes((w/'KEMGU.EFI').read_bytes())
    paket = bytearray((w/'KEMGU.KGU').read_bytes())
    if kip == 'imza':
        paket[64] ^= 1
    if kip == 'govde':
        paket[-1] ^= 1
    if kip == 'imzasiz':
        paket[64:128] = bytes(64)
    if kip != 'isabet':
        (kok/'KEMGU.KGU').write_bytes(paket)
    komut = uefi_komutu(dizin)+[
        '-no-reboot', '-netdev', f'user,id=lan,restrict=on,tftp={kok.resolve()},bootfile=KEMGU.EFI',
        '-device', 'virtio-net-pci,netdev=lan,bootindex=1', '-device', 'qemu-xhci,id=x']
    if disk:
        komut += ['-drive', f'if=none,file={disk},format=raw,id=onbellek',
                  '-device', 'virtio-blk-pci,drive=onbellek,bootindex=2']
    if kip == 'usb':
        # Firmware DHCP alır ama hiçbir açılış sunucusu duyurulmaz.
        komut[komut.index('-netdev')+1] = 'user,id=lan,restrict=on'
        # Firmware'in IPv4/IPv6 sürelerini konuk saatinde tüket.
        komut += ['-icount', 'shift=5,align=off,sleep=off']
        disk = dizin/'usb.img'
        hazirla_uefi(disk, w/'esp/EFI/BOOT/BOOTX64.EFI', w/'k.elf')
        komut += ['-drive', f'if=none,file={disk},format=raw,id=u',
                  '-device', 'usb-storage,drive=u,bus=x.0,bootindex=2']
    with qemu_pty(dizin, komut) as (_, qmp, hedef), (dizin/'seri.jsonl').open('w', encoding='utf-8') as log:
        with SeriKosucu(hedef, log) as seri:
            bas = time.monotonic()
            qmp.call('cont')
            if kip == 'usb':
                veri = seri.bekle(sure=120)
                assert b'Start PXE over IPv4' in veri, veri[:400]
                assert veri.index(b'PXE-E16: No valid offer') < veri.index(b'USB HARDDRIVE')
                assert b'KEMGU EFI TFTP BASLA' not in veri
                assert veri.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI SONRASI' in veri
                assert b'\nusb-ok\n' in seri.komut('echo usb-ok')
                print(w.name, kip, round(time.monotonic()-bas, 2), 'sn OK', flush=True)
                return
            if kip == 'saglam' or disk:
                veri = seri.bekle(sure=75)
                rapor = donanim(sol_oku(dizin/'seri.jsonl'))
                assert b'BELLEK bolge sayfa ' in rapor and b'PCI_AYGIT ' in rapor
                assert rapor == donanim(veri.replace(b'\r\n', b'\n'))
                subprocess.run([sys.executable, '-B', 'tools/donanim/rapor_oku.py',
                                '--sol', dizin/'seri.jsonl'], check=True, stdout=subprocess.PIPE)
                sure = olc(dizin/'seri.jsonl')
                assert sure['konuk_ms']['diskler_kabuk'] >= 0
                if kip == 'isabet':
                    assert 'onbellek_imza' in sure['seri_ms']
                else:
                    assert sure['seri_ms']['indirme_bas_indirme_son'] == indirme_ms(dizin/'seri.jsonl')
                assert b'KEMGU EFI AG IMZA OK' in veri and b'KEMGU EFI SONRASI' in veri
                assert b'\npxe-ok\n' in seri.komut('echo pxe-ok')
            else:
                red = b'AG PAKET' if kip == 'govde' else b'AG IMZA'
                veri = seri.bekle(b'AG ', sure=75)
                assert b'EFI HATA ' in veri, veri[-100:]
                veri += seri.bekle(red[3:], sure=5)
                assert b'KEMGU EFI DEVIR' not in veri and b'KABUK_HAZIR' not in veri
            assert b'Start PXE over IPv4' in veri
            if kip == 'isabet':
                assert b'KEMGU EFI ONBELLEK ISABET' in veri and b'KEMGU EFI TFTP' not in veri
            else:
                assert veri.count(b'KEMGU EFI TFTP BITTI') == 1
                if disk:
                    assert (b'KEMGU EFI ONBELLEK YAZILDI' in veri) == (kip != 'koru')
                print(w.name, kip, 'indirme', indirme_ms(dizin/'seri.jsonl'), 'ms', flush=True)
            print(w.name, kip, round(time.monotonic()-bas, 2), 'sn OK', flush=True)


def main(kipler):
    with tempfile.TemporaryDirectory(dir='build', prefix='g6-') as yer:
        kok = Path(yer)
        anahtar = kok/'test.key'
        anahtar.write_bytes(os.urandom(32))
        # İki CPU üzerindeki yük taramasında her konuk kendi süresini ölçsün.
        with ThreadPoolExecutor(max_workers=1 if os.getenv('KEMGU_YUK_TARAMASI') else 4) as isler:
            gorevler = []
            for c in ('kemgu', 'codegen'):
                w = kok/c
                derle(w, c)
                uret(w/'k.elf', w, anahtar, 2, '10.0.2.2', c)
                if 'onbellek' in kipler:
                    alt = w/c
                    uret(w/'k.elf', alt, anahtar, 2, '10.0.2.2', c, onbellek=True)
                    gorevler.append(isler.submit(onbellek, alt))
                gorevler.extend(isler.submit(deney, w, k) for k in kipler if k != 'onbellek')
            for g in gorevler:
                g.result()


if __name__ == '__main__':
    main(sys.argv[1:] or ['saglam', 'imza', 'imzasiz', 'govde', 'usb', 'onbellek'])
