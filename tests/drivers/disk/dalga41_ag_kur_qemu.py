"""Masaüstü imajını ağdan aç ve USB olmadan iç diske kur."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from dalga41_kur_qemu import ESP, HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, ozet
from dalga12_imaj import gpt
from dalga12_kahin import boot, fsck
from dalga12_fat import Fat
from surec_imaj import usb_hazirla

sys.path.insert(0, 'tests/drivers/uart')
from dalga36_ag_acilis_qemu import ovmf_http_ayar, qemu_pty, uefi_komutu
from ag_acilis_sunucu import sun
from seri_kosucu import SeriKosucu


def agdan_kur(w, ag_imaj, hedef, kip, kaynakli):
    w.mkdir()
    argv = uefi_komutu(w, ram='384M')
    with sun(ag_imaj, tftp_port=0, http_port=0) as (_, http):
        if kip == 'tftp':
            ag = f'user,id=lan,restrict=on,tftp={ag_imaj},bootfile=BOOTX64.EFI'
        else:
            port = http[1]
            ovmf_http_ayar(w/'vars.fd', f'http://10.0.2.100:{port}/BOOTX64.EFI')
            ag = f'user,id=lan,restrict=on,guestfwd=tcp:10.0.2.100:{port}-tcp:127.0.0.1:{port}'
        argv += ['-netdev', ag, '-device', 'e1000e,netdev=lan,bootindex=1',
                 '-drive', f'if=none,id=hedef,format=raw,file={hedef.disk}',
                 '-device', 'nvme,serial=ag-kurulum,drive=hedef']
        with qemu_pty(w, argv) as (_, qmp, yol), (w/'seri.jsonl').open('w', encoding='utf-8') as gunluk:
            with SeriKosucu(yol, gunluk) as seri:
                qmp.call('cont')
                acilis = seri.bekle(sure=120)
                protokol = b'Start PXE over IPv4' if kip == 'tftp' else b'Start HTTP Boot over IPv4'
                assert protokol in acilis and b'KEMGU EFI AG IMI' in acilis, acilis[-2400:]
                if kaynakli:
                    cikti = seri.komut('kur nvme0 --evet', sure=180)
                    assert b'KUR TAMAM' in cikti, cikti
                    assert b'KUR AG KAYNAGI HAZIR' in acilis, acilis[-2400:]
                else:
                    ilk = ozet(hedef.disk)
                    cikti = seri.komut('kur nvme0 --evet')
                    assert b'kur: acilis bolumu bilinmiyor' in cikti, cikti
                    assert ozet(hedef.disk) == ilk


def kos(w, derleyici, kaynak):
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': kaynak})
    usb_hazirla(w, {})
    esp_imaj = w/'surec-boot.img'
    tek, = gpt(w/'ag-kaynak.img', [(esp_imaj, 2048, ESP)])
    arac = [sys.executable, 'tools/donanim/ag_acilis_imaj.py', w/'k.elf']
    ag_imaj = w/'ag'
    subprocess.run([*arac, ag_imaj, '--kurulum-imaji', tek.disk], check=True)
    subprocess.run([*arac, w/'kaynaksiz'], check=True)
    sata = imaj(w, 'bos-sata.img', 32*2048)
    for kip in ('tftp', 'http'):
        hedef = imaj(w, f'{kip}.img', HEDEF_SEKTOR)
        agdan_kur(w/kip, ag_imaj, hedef, kip, True)
        esp, sistem, yedek, veri = bolumler(hedef.disk)
        elf = (w/'k.elf').read_bytes()
        assert sistem.read()[:len(elf)] == elf
        assert Fat(esp.read()).get('/KEMGU/CEKIRDEK.ELF') == elf
        assert not any(yedek.read())
        fsck(w, veri, f'ag-kur-{kip}')
        with boot(w, hedef, hedef, sata, acilis='nvme', xhci=False, klavye='ps2',
                  ag_aygitlari=('-nic','none')) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            assert b'DISK NVMe\n' in c.output() and b'KEMGU EFI A IMI' in ser.read_bytes()
        print(f'DALGA41 AG KUR OK {derleyici} {kip}', flush=True)
    hedef = imaj(w, 'kaynaksiz.img', HEDEF_SEKTOR)
    agdan_kur(w/'ret', w/'kaynaksiz', hedef, 'http', False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('derleyici')
    parser.add_argument('kaynak', nargs='?', default='test/ornekler/kem_os_x86_kabuk.kem')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='d41ag-', dir='build') as gecici:
        kos(Path(gecici).resolve(), args.derleyici, args.kaynak)
