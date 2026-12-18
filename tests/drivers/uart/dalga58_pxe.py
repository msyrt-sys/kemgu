"""İmzalı G6 girişini yalnız OVMF ve yalıtılmış QEMU kullanıcı ağıyla sına."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from dalga36_pty_qemu import qemu_pty, uefi_komutu, SeriKosucu

sys.path.insert(0, 'tools/g6')
from imaj import uret


def derle(w, c):
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
        os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
        UEFI_DERLEYICI='build/'+c, UEFI_KAYNAK='test/ornekler/kem_os_x86_kabuk.kem'))


def deney(w, kip):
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
    (kok/'KEMGU.KGU').write_bytes(paket)
    komut = uefi_komutu(dizin)+[
        '-no-reboot', '-netdev', f'user,id=lan,restrict=on,tftp={kok.resolve()},bootfile=KEMGU.EFI',
        '-device', 'virtio-net-pci,netdev=lan,bootindex=1', '-device', 'qemu-xhci,id=x']
    with qemu_pty(dizin, komut) as (_, qmp, hedef), (dizin/'seri.jsonl').open('w', encoding='utf-8') as log:
        with SeriKosucu(hedef, log) as seri:
            bas = time.monotonic()
            qmp.call('cont')
            if kip == 'saglam':
                veri = seri.bekle(sure=75)
                assert b'KEMGU EFI AG IMZA OK' in veri and b'KEMGU EFI SONRASI' in veri
                assert b'\npxe-ok\n' in seri.komut('echo pxe-ok')
            else:
                red = b'AG PAKET' if kip == 'govde' else b'AG IMZA'
                veri = seri.bekle(b'AG ', sure=75)
                assert b'EFI HATA ' in veri, veri[-100:]
                veri += seri.bekle(red[3:], sure=5)
                assert b'KEMGU EFI DEVIR' not in veri and b'KABUK_HAZIR' not in veri
            assert b'Start PXE over IPv4' in veri and veri.count(b'KEMGU EFI TFTP BITTI') == 1
            print(w.name, kip, round(time.monotonic()-bas, 2), 'sn OK', flush=True)


def main(kipler):
    with tempfile.TemporaryDirectory(dir='build', prefix='g6-') as yer:
        kok = Path(yer)
        anahtar = kok/'test.key'
        anahtar.write_bytes(os.urandom(32))
        with ThreadPoolExecutor(max_workers=4) as isler:
            gorevler = []
            for c in ('kemgu', 'codegen'):
                w = kok/c
                derle(w, c)
                uret(w/'k.elf', w, anahtar, 2, '10.0.2.2', c)
                gorevler.extend(isler.submit(deney, w, k) for k in kipler)
            for g in gorevler:
                g.result()


if __name__ == '__main__':
    main(sys.argv[1:] or ['saglam', 'imza', 'imzasiz', 'govde'])
