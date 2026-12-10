"""OVMF, COM1/COM2 ve seri satır düzenleme için bağımsız kâhin."""

import argparse
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from bekle import bekle as qmp_bekle, qmp_baglan
from uefi_imaj import hazirla_uefi

OVMF = Path('/usr/share/OVMF')
HAZIR = b'KABUK_HAZIR\n'


def bekle(baglanti, gunluk, im, sure=60):
    son = time.monotonic() + sure
    veri = bytearray()
    while im not in veri:
        baglanti.settimeout(max(0.001, son - time.monotonic()))
        try:
            parca = baglanti.recv(8192)
        except TimeoutError as hata:
            raise AssertionError(f'{im!r} bulunamadı, son çıktı {veri[-500:]!r}') from hata
        if not parca:
            raise AssertionError(f'Seri bağlantı kapandı, beklenen {im!r}')
        veri.extend(parca)
        gunluk.write(parca)
        gunluk.flush()
    return bytes(veri)


def denetle(derleme, kok, kip):
    kok = kok.resolve()
    kok.mkdir(parents=True, exist_ok=True)
    bag = kok / 'seri.sock'
    for yol in (bag, kok / 'qmp.sock'):
        yol.unlink(missing_ok=True)
    vars_yolu = kok / 'vars.fd'
    shutil.copyfile(OVMF / 'OVMF_VARS_4M.fd', vars_yolu)
    ayar = {'com1': None, 'com2': b'seri_port=760\r\nseri_hiz=57600\r\n',
            'gecersiz': b'seri_port=248\nseri_hiz=12345\n',
            'com-yok': None}[kip]
    disk = kok / 'disk.img'
    hazirla_uefi(disk, derleme / 'esp/EFI/BOOT/BOOTX64.EFI', derleme / 'k.elf', ayar=ayar)
    komut = ['qemu-system-x86_64', '-M', 'q35', '-accel', 'tcg', '-m', '256M',
             '-display', 'none', '-vga', 'std' if kip in ('com1', 'com-yok') else 'none', '-nic', 'none',
             '-drive', f'if=pflash,format=raw,readonly=on,file={OVMF}/OVMF_CODE_4M.fd',
             '-drive', f'if=pflash,format=raw,file={vars_yolu}',
             '-drive', f'file={disk},if=none,id=d0,format=raw', '-device', 'ide-hd,drive=d0,bus=ide.0,bootindex=1',
             '-device', 'qemu-xhci,id=x', '-device', 'usb-kbd,bus=x.0',
             '-qmp', f'unix:{kok}/qmp.sock,server=on,wait=off']
    if kip == 'com-yok':
        komut += ['-serial', 'none']
    else:
        komut += ['-chardev', f'socket,id=seri,path={bag},server=on,wait=on']
        if kip == 'com2':
            komut += ['-serial', f'file:{kok}/com1.txt']
        komut += ['-serial', 'chardev:seri']
    with (kok / 'qemu.log').open('wb') as log, (kok / 'seri.txt').open('wb') as gunluk:
        surec = subprocess.Popen(komut, stdout=log, stderr=subprocess.STDOUT)
        bas = time.monotonic()
        try:
            if kip == 'com-yok':
                import json
                simgeler = subprocess.check_output(['nm', '-n', str(derleme / 'k.elf')], text=True)
                simgeler = {parca[2]: int(parca[0], 16) for satir in simgeler.splitlines()
                            if len(parca := satir.split()) == 3}
                with qmp_baglan(kok / 'qmp.sock', surec) as qmp, qmp.makefile('rwb') as akis:
                    akis.readline()

                    def qmp_komut(ad, args=None):
                        akis.write(json.dumps({'execute': ad, 'arguments': args or {}}).encode() + b'\n')
                        akis.flush()
                        while satir := akis.readline():
                            yanit = json.loads(satir)
                            if 'return' in yanit:
                                return yanit['return']
                            assert 'error' not in yanit, yanit
                        raise AssertionError('QMP kapandı')

                    qmp_komut('qmp_capabilities')
                    ham = kok / 'bellek.bin'

                    def ram(adres, boy):
                        qmp_komut('pmemsave', {'val': adres, 'size': boy, 'filename': str(ham)})
                        return ham.read_bytes()

                    def gunluk_geldi():
                        adres = int.from_bytes(ram(simgeler['kgun_adres'], 8), 'little')
                        return ram(adres, 8192) if adres else b''

                    qmp_bekle('aygıtsız açılış', gunluk_geldi, lambda b: HAZIR in b, sure=60, surec=surec)
                    assert int.from_bytes(ram(simgeler['kem_uart_durum'], 4), 'little') == 2
            else:
                with qmp_baglan(bag, surec) as seri:
                    veri = bekle(seri, gunluk, HAZIR)
                    isaretler = [b'KEMGU EFI AYAR', b'KEMGU EFI DEVIR', b'KEMGU EFI SONRASI', b'KEMGU-OS UEFI', HAZIR]
                    if kip != 'com2':
                        isaretler.insert(0, b'KEMGU EFI GIRIS')
                    else:
                        com1 = (kok / 'com1.txt').read_bytes()
                        assert b'KEMGU EFI GIRIS' in com1 and HAZIR not in com1
                    konumlar = [veri.index(im) for im in isaretler]
                    assert konumlar == sorted(konumlar)
                    seri.sendall('echo Ağaç X'.encode() + b'\x1b[D\x1b[3~\r\n')
                    veri = bekle(seri, gunluk, HAZIR)
                    assert '\nAğaç \n'.encode() in veri, veri
                    assert b'\x1b[2K' in veri
                    seri.sendall(b'echo kaybolmali\x03')
                    veri = bekle(seri, gunluk, HAZIR)
                    assert b'^C' in veri and b'\nkaybolmali\n' not in veri, veri
                    seri.sendall(b'echo kaldi\r')
                    assert b'\nkaldi\n' in bekle(seri, gunluk, HAZIR)
        finally:
            surec.terminate()
            try:
                surec.wait(timeout=5)
            except subprocess.TimeoutExpired:
                surec.kill()
                surec.wait()
    print(f'OVMF seri {kip}: {time.monotonic()-bas:.2f} sn', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('derleme', type=Path)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('kip', choices=('com1', 'com2', 'gecersiz', 'com-yok'))
    arg = secenek.parse_args()
    denetle(arg.derleme, arg.kok, arg.kip)
