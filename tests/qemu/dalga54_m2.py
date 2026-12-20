"""G6'nın iki NVMe diskiyle yalnız seçilen hedefe kurulum."""
from pathlib import Path
import sys

from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, ozet
from dalga54_model import G6
from surec_imaj import usb_hazirla


def dene(w):
    usb, _ = usb_hazirla(w, {})
    ilk = imaj(w, 'ilk.img', HEDEF_SEKTOR + 32768)
    ikinci = imaj(w, 'ikinci.img', HEDEF_SEKTOR)
    with ilk.disk.open('r+b') as f:
        f.seek(ilk.count * 256)
        f.write(b'G6 veri diski')
    once = ozet(ilk.disk), ozet(ikinci.disk)
    ek = ('-nic', 'none', '-smbios', f'type=1,manufacturer=HP,product={G6} PC',
          '-drive', f'if=none,id=m2,file={ikinci.disk},format=raw',
          '-device', 'nvme,addr=1d.0,drive=m2,serial=g6ikinci')
    with boot(w, usb, ilk, ikinci, sata_takili=False, klavye='ps2', qemu_ek=ek) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        liste = komut(c, 'kur --liste').splitlines()
        assert [s for s in liste if s.startswith((b'nvme', b'sata', b'usb'))] == [
            f'nvme0 {ilk.count}'.encode(), f'nvme1 {ikinci.count}'.encode()], liste
        assert b'kur --liste' in komut(c, 'yardim kur')
        assert b'disk aygiti bulunamadi' in komut(c, 'kur nvme2')
        assert b'kur: dolu hedefte guvenli bos alan bulunamadi' in komut(c, 'kur nvme0 --evet')
        assert once == (ozet(ilk.disk), ozet(ikinci.disk))
        sonuc = komut(c, 'kur nvme1 --evet')
        assert b'KUR TAMAM\n' in sonuc, sonuc[-200:]
    assert ozet(ilk.disk) == once[0] and ozet(ikinci.disk) != once[1]
    esp, sistem, _, veri = bolumler(ikinci.disk)
    fat = Fat(esp.read())
    elf = (w / 'k.elf').read_bytes()
    assert fat.get('/KEMGU/CEKIRDEK.ELF') == elf == sistem.read()[:len(elf)]
    assert fat.get('/EFI/BOOT/BOOTX64.EFI') == (w / 'esp/EFI/BOOT/BOOTX64.EFI').read_bytes()
    Fat(veri.read()).verify_info()
    # USB olmadan ikinci imaj tek NVMe olur. Kurucu açılış diskini sunmamalı.
    with boot(w, ikinci, ikinci, ilk, acilis='nvme', xhci=False, klavye='ps2',
              sata_takili=False, qemu_ek=ek[:4]) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'DISK NVMe\n' in c.output()
        assert b'nvme0' not in komut(c, 'kur --liste')
        assert b'kur: acilis diskine kurulum reddedildi' in komut(c, 'kur nvme0 --evet')
    print('DALGA54 M.2 ilk disk korundu, ikinci GPT ve FAT doğrulandı', flush=True)


if __name__ == '__main__':
    dene(Path(sys.argv[1]).resolve())
