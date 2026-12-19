"""Dalga 68. Her derleyici kendi geçici dizininde ve kendi QEMU'sunda koşar."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from hashlib import sha256
import struct

from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, fsck, wait_for, QmpKapandi
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, ozet
from dalga51_yuva import kayit
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi

AYAR = b'cekirdek_yuvasi=otomatik\n'
KAPALI = dict(klavye='ps2', ag_aygitlari=('-nic', 'none'))


def ortam(w, yuvalar=None):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    ozel = Ed25519PrivateKey.generate()
    acik = ozel.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    efi, elf = w/'esp/EFI/BOOT/BOOTX64.EFI', w/'k.elf'
    imza = b''
    for i, veri in enumerate((efi.read_bytes(), AYAR, elf.read_bytes()), 1):
        h = struct.pack('<8sHHIQQ32s', b'KEMUPD1', 1, 62, 0, i, len(veri), sha256(veri).digest())
        imza += h + ozel.sign(h)
    hazirla_uefi(w/'ilk.img', efi, elf, tani_ayar=AYAR, panik=True, kur_imza=imza,
                 yayinci_anahtari=acik, esp_yuvalar=yuvalar)
    dosyali_fat(w/'veri.fat', {'eski': {'koru.txt': b'koru'}})
    usb, _ = gpt(w/'usb.img', [(w/'ilk.img', 2048, ESP), (w/'veri.fat', 0, DATA)])
    sata, _, _ = gpt(w/'bagli.img', [(w/'veri.fat', 0, DATA)]*3)
    return usb, imaj(w, 'hedef.img', HEDEF_SEKTOR), sata, imza


def kur(w, args):
    usb, nvme, sata, imza = ortam(w)
    once = ozet(nvme.disk), ozet(sata.disk)
    with boot(w, usb, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        for ad, hata in [('nvme0', b'onay gerekli'), ('usb0 --evet', b'acilis diskine'),
                         ('sata0 --evet', b'bagli bolum'), ('--sil sata0', b'bagli bolum')]:
            cevap = komut(c, 'kur '+ad)
            assert hata in cevap, (ad, cevap)
        assert once == (ozet(nvme.disk), ozet(sata.disk))
        c.input('kur nvme0 --evet')
        wait_for(p, lambda: b'KUR ASAMA VERI' in s.read_bytes() or b'KABUK HATA' in s.read_bytes(), seconds=120)
        assert b'KUR ASAMA GECICI' in s.read_bytes(), s.read_bytes()[-400:]
        try:
            q.call('quit')
        except QmpKapandi:
            pass
        assert p.wait(timeout=10) == 0
    with nvme.disk.open('rb') as f:
        assert f.read(512) == bytes(512)
        f.seek(2048*512)
        assert Fat(f.read(usb.count*512)).get('/EFI/KEMGU/KUR.IMZ') == imza
    with boot(w, usb, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        sonuc = komut(c, 'kur nvme0 --evet')
        assert b'KUR TAMAM' in sonuc, sonuc
    esp, sistem, _, veri = bolumler(nvme.disk)
    fat = Fat(esp.read())
    assert fat.get('/EFI/KEMGU/KUR.IMZ') == imza
    assert fat.get('/EFI/KEMGU/AYAR.TXT') == AYAR
    assert fat.get('/EFI/KEMGU/KEMGU.EFI') == (w/'esp/EFI/BOOT/BOOTX64.EFI').read_bytes()
    assert 'KEMGU.TMP' not in fat.get('/EFI/KEMGU')
    assert sistem.read().startswith((w/'k.elf').read_bytes())
    assert ozet(sata.disk) == once[1]
    for bolum in (esp, veri):
        fsck(w, bolum, f'kur-{bolum.no}')


ISLER = {'kur': kur}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('isler', nargs='*')
    ap.add_argument('--sure', type=int, default=0)
    args = ap.parse_args()
    if not shutil.which('qemu-system-x86_64') or not Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists():
        print('ATLANDI (QEMU veya OVMF yok)')
        return
    for derleyici in ('build/kemgu', 'build/codegen'):
        with tempfile.TemporaryDirectory(dir='build', prefix='d68-') as dizin:
            kok = Path(dizin).resolve()
            subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
                **os.environ, 'UEFI_YALNIZ_DERLE': '1', 'UEFI_DERLEYICI': derleyici,
                'UEFI_CALISMA_DIZINI': str(kok), 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem'})
            args.derleyici = derleyici
            for ad in args.isler or ISLER:
                w = kok/ad
                w.mkdir()
                for dosya in ('esp', 'k.elf'):
                    (w/dosya).symlink_to(kok/dosya)
                ISLER[ad](w, args)
                print('DALGA68', ad, derleyici, 'OK', flush=True)


if __name__ == '__main__':
    main()
