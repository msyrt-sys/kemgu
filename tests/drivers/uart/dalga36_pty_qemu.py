"""Mevcut kabuk, dosya, DHCP, süreç ve panik beklentilerini QEMU PTY'de ölç."""

import argparse
import base64
from contextlib import contextmanager
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

KOK = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(KOK / 'tools/donanim'), str(KOK / 'tests/qemu')]
from bekle import bekle, hlt_bekle, qmp_baglan
from dalga12_kahin import Qmp
from fat_yazici import MERHABA
from seri_kosucu import HAZIR, SeriKosucu
from surec_imaj import usb_hazirla

OVMF = Path('/usr/share/OVMF')
PANIK = 'PANIK: kasitli ekran deneyi ğ\n'.encode()


@contextmanager
def qemu_pty(kok, komut):
    qmp_yol = kok / 'qmp.sock'
    qmp_yol.unlink(missing_ok=True)
    log_yol = kok / 'qemu.log'
    with log_yol.open('wb') as log:
        p = subprocess.Popen(['qemu-system-x86_64', *komut, '-S',
                              '-chardev', 'pty,id=seri', '-serial', 'chardev:seri',
                              '-qmp', f'unix:{qmp_yol},server=on,wait=off'],
                             stdout=log, stderr=subprocess.STDOUT)
        try:
            es = bekle('QEMU seri PTY yolu', lambda: re.search(rb'/dev/pts/\d+', log_yol.read_bytes()), surec=p)
            with qmp_baglan(qmp_yol, p) as bag, bag.makefile('rwb', buffering=0) as akis:
                yield p, Qmp(akis, akis), f'pty:{es[0].decode()}'
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()


def kabuk_kahinleri(seri):
    assert b'KEMGU-OS kabuk v0\n' in seri.bekle()
    assert '\nAğaç İş\n'.encode() in seri.komut('echo Ağaç İş')
    assert b'\nHATA bilinmeyen komut\n' in seri.komut('yanlis')
    assert b'\n' + MERHABA in seri.komut('cat /merhaba.txt')
    assert b'\nHATA bulunamadi\n' in seri.komut('cat /yok')
    assert re.search(rb'\nDHCP 3 ip 10\.0\.2\.15\b', seri.komut('ag durum'))
    program = '/diskler/sata0p2/bin/merhaba.elf'
    sonuc = seri.komut(f'calistir {program} deneme')
    assert f'\n{program}\ndeneme\n'.encode() in sonuc and b'cikis=2]' in sonuc, sonuc[-400:]
    assert b'\nHATA ' in seri.komut('calistir /yok.elf')


def uefi_komutu(kok, ram='256M'):
    vars_yolu = kok / 'vars.fd'
    shutil.copyfile(OVMF / 'OVMF_VARS_4M.fd', vars_yolu)
    return ['-M', 'q35', '-accel', 'tcg', '-m', ram, '-display', 'none', '-vga', 'none',
            '-drive', f'if=pflash,format=raw,readonly=on,file={OVMF}/OVMF_CODE_4M.fd',
            '-drive', f'if=pflash,format=raw,file={vars_yolu}']


def senaryo(kok, kip):
    if kip == 'panik':
        komut = ['-M', 'q35', '-m', '256M', '-display', 'none', '-vga', 'std', '-nic', 'none',
                 '-kernel', str(kok / 'k.elf'), '-append', 'ekransiz']
    else:
        usb = usb_hazirla(kok, {'merhaba.elf': (kok / 'merhaba.elf').read_bytes()})
        komut = uefi_komutu(kok) + ['-drive', f'file={usb[0].disk},if=none,id=d0,format=raw',
                                   '-device', 'ide-hd,drive=d0,bus=ide.0,bootindex=1',
                                   '-device', 'qemu-xhci,id=x', '-device', 'usb-kbd,bus=x.0',
                                   '-netdev', 'user,id=lan,restrict=on', '-device', 'e1000e,netdev=lan']
    gunluk_yolu = kok / 'pty.jsonl'
    with qemu_pty(kok, komut) as (p, qmp, hedef), gunluk_yolu.open('w', encoding='utf-8') as gunluk:
        with SeriKosucu(hedef, gunluk) as seri:
            qmp.call('cont')
            if kip == 'panik':
                assert seri.bekle(PANIK) == PANIK
                hlt_bekle(qmp.call, p)
            else:
                kabuk_kahinleri(seri)
            try:
                seri.bekle(b'GELMEYECEK', 0.05)
            except TimeoutError:
                pass
            else:
                raise AssertionError('Eksik işaret zaman aşımına uğramadı')
    kayitlar = [json.loads(satir) for satir in gunluk_yolu.read_text().splitlines()]
    assert all(datetime.fromisoformat(k['zaman']).utcoffset().total_seconds() == 0 for k in kayitlar)
    alinan = b''.join(base64.b64decode(k['baytlar'], validate=True) for k in kayitlar if k['yon'] == 'al')
    assert (PANIK if kip == 'panik' else HAZIR) in alinan
    print(f'PTY {kip}: {len(kayitlar)} zaman damgalı kayıt', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('kip', choices=('kabuk', 'panik'))
    secenek.add_argument('--hedef', help='Çalışan QEMU konuğunun pty:/dev/pts/N ucu')
    a = secenek.parse_args()
    if a.hedef:
        if not a.hedef.startswith('pty:'):
            secenek.error('Kâhin yalnız PTY hedefi alır')
        with (a.kok / 'pty.jsonl').open('w', encoding='utf-8') as gunluk, SeriKosucu(a.hedef, gunluk) as seri:
            if a.kip == 'kabuk':
                kabuk_kahinleri(seri)
            else:
                assert seri.bekle(PANIK) == PANIK
    else:
        senaryo(a.kok.resolve(), a.kip)
