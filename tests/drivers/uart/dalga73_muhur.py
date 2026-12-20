"""Aynı EFI değişkenleri ve imajla ikinci OTP oturumunu reddet."""
import os
import tempfile
from pathlib import Path

from dalga73_pxe import derle, uret, pxe, SeriKosucu, qemu_pty
from gizli_ramdisk import hazirla

def sec(w, cmd, tekrar):
    with qemu_pty(w, cmd) as (_, qmp, h), (w/'seri.log').open('w') as log, SeriKosucu(h, log) as s:
        qmp.call('cont')
        v = s.bekle(sure=150)
        assert b'RAMDISK bagli' in v
        assert b'GIZLI kok usb yok' in s.komut('gizli durum')
        assert b'GIZLI veri bolumu' in s.komut('gizli sec psk a')
        assert b'HATA' in s.komut('gizli kok ram')
        assert b'GIZLI kok /ram/gizli gecici' in s.komut('gizli kok /ram/gizli')
        v = s.komut('gizli sec otp a')
        assert b'GIZLI UYARI RAM kok: imlec kalici degil; defteri bu oturumdan sonra SIL' in v
        if tekrar:
            assert b'RED defter yeniden kullanimi' in v and b'GIZLI secildi' not in v
        else:
            assert b'GIZLI secildi otp a' in v
            assert b'RED defter yeniden kullanimi' in s.komut('gizli sec otp a')
        v = s.komut('gizli sec psk a')
        assert b'GIZLI secildi psk a' in v and b'GIZLI UYARI' not in v
        assert b'GIZLI kok usb yok' in s.komut('gizli kok usb')
        assert b'gizli sec otp/psk a/b' in s.komut('gizli durum')


def dene(w, c):
    derle(w, c)
    key = w/'test.key'
    key.write_bytes(os.urandom(32))
    hazirla(w/'cift', 1)
    agac = w/'tftp'
    uret(w/'k.elf', agac, key, 3, '10.0.2.2', c, ramdisk=w/'cift/ram')
    # OVMF_VARS yalnız bir kez kopyalanır. Tamamen yeni ikinci QEMU aynı
    # imza, disk ve UEFI kaydını görür. TFTP sunucusunda yazma yoktur.
    cmd = pxe(w, agac)+['-no-reboot', '-cpu', 'max']
    for tekrar in (False, True):
        sec(w, cmd, tekrar)
        print(c, 'mühür, yeniden açılış', tekrar, 'OK', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='muhur73-') as yer:
        for c in ('kemgu', 'codegen'):
            dene(Path(yer)/c, c)
