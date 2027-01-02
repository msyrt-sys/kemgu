"""Şifreli FAT32 bağının kilidini, akış G/Ç'sini ve yeniden açılışı ölç."""

from hashlib import pbkdf2_hmac, sha256
from hmac import compare_digest, digest
from pathlib import Path
import struct
import subprocess
import sys

from cryptography.hazmat.primitives.keywrap import aes_key_unwrap

from codex.sifreli_imaj import uret
from dalga12_fat import Fat
from dalga12_imaj import gpt
from dalga12_kahin import boot
from dalga33_sifreli_kahin import SIFRE_TURU, bolumu_coz, ic_ret, parola_komut
from surec_elf import CODEGEN, derle
from surec_imaj import dosyali_fat, imajlar
from surec_kahin import SurecConsole


SEKTOR = 512
ADET = 70001
PAROLA = b'fatotuzucparola'


def arac(*arg):
    return subprocess.run(arg, check=True, capture_output=True)


def fikstur(w):
    sade = w / 'sade.fat'
    giris = b'Sifreli FAT32 giris verisi.\n'
    akis = bytes((i * 37 + i // 251) % 256 for i in range(7231))
    dosyali_fat(sade, {'veri': {'giris.txt': giris, 'ornek.bin': akis}}, sektor=ADET - 1)
    kapali = w / 'sifreli-fat.img'
    assert uret(sade, kapali, PAROLA, 100_000) == ADET
    with kapali.open('rb') as f:
        f.seek(-SEKTOR, 2)
        baslik = f.read()
    magic, tur, tuz, sarili = struct.unpack_from('<8sI16s40s', baslik)
    assert magic == b'KEMXTS1!' and tur == 100_000
    kok = pbkdf2_hmac('sha256', PAROLA, tuz, tur)
    assert compare_digest(digest(kok, baslik[:68], 'sha256'), baslik[68:100])
    anahtar = aes_key_unwrap(digest(kok, b'KEMGU AES-KW v1', 'sha256')[:16], sarili)
    return kapali, giris, akis, baslik, anahtar


def kos(w):
    kapali, giris, akis, baslik, anahtar = fikstur(w)
    elf = w / 'sifreliakis.elf'
    derleyici = Path(CODEGEN)
    derle(derleyici, Path('tests/qemu/sifreli_akis_konuk.kem'), elf)
    usb, _, sata = imajlar(w, {'sifreliakis.elf': elf.read_bytes()})
    # İç diskler salt okunurdur (22.12). Yazma çıkarılabilir bellekte, ret ve okuma NVMe'de ölçülür.
    bellek, = gpt(w / 'sifreli-fat-usb.img', [(kapali, 0, SIFRE_TURU)], bolum_sektor=ADET)
    nvme, = gpt(w / 'sifreli-fat-nvme.img', [(kapali, 0, SIFRE_TURU)], bolum_sektor=ADET)
    ic_ozet = sha256(nvme.disk.read_bytes()).digest()

    bag = 'bagla fat32 usb1p1 /mnt/gizlifat'
    ac = 'sifreli ac usb1p1'
    kilitli = b'HATA sifreli bolum kilitli\n'
    for tur in (1, 2):
        with boot(w, usb[0], nvme, sata, usb2=bellek, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            c.run(bag, kilitli)
            if tur == 1:
                c.run('bicimle fat32 usb1p1', kilitli)
                c.run('bolumle buyut usb1 1 70002', b'HATA GPT sifreli bolum buyutulemez\n')
                parola_komut(c, ac, 'yanlisparola', b'HATA sifreli parola veya baslik gecersiz\n')
                c.run(bag, kilitli)
            parola_komut(c, ac, PAROLA.decode())
            c.run(bag)
            c.run('cat /mnt/gizlifat/veri/giris.txt', giris)
            if tur == 1:
                c.run('yaz /mnt/gizlifat/veri/salt.txt yok', b'HATA bolum salt okunur\n')
                c.run('bagla --yazilabilir /mnt/gizlifat')
                pid = c.sayi('kxs_pid_son') + 1
                c.run(f'baslat sifreliakis /mnt/gizlifat/veri/ornek.bin /mnt/gizlifat/veri/yeni.bin {len(akis)}',
                      f'[sifreliakis.elf pid={pid} cikis=0]\n'.encode())
                c.run('sync')
            else:
                def liste(s):
                    assert {b'giris.txt', b'ornek.bin', b'yeni.bin'} == set(s.lower().split()), s

                c.run('ls /mnt/gizlifat/veri', liste)
                # Parola iç diski okumaya açar, yazmaya açmaz.
                parola_komut(c, 'sifreli ac nvme0p1', PAROLA.decode())
                c.run('bagla fat32 nvme0p1 /mnt/ic')
                c.run('cat /mnt/ic/veri/giris.txt', giris)
                c.run('bagla --yazilabilir /mnt/ic', ic_ret)
            c.shutdown()
        assert PAROLA not in seri.read_bytes() and b'yanlisparola' not in seri.read_bytes()

    assert sha256(nvme.disk.read_bytes()).digest() == ic_ozet, 'iç disk değişti'
    ham = bellek.disk.read_bytes()
    assert giris not in ham and akis not in ham
    sonuc = w / 'konuk.fat'
    bolumu_coz(bellek, sonuc, anahtar, baslik)
    dosya_sistemi = Fat(sonuc.read_bytes())
    assert dosya_sistemi.get('/VERI/ornek.bin') == akis
    assert dosya_sistemi.get('/VERI/yeni.bin') == akis
    dosya_sistemi.verify_info()
    arac('fsck.fat', '-n', sonuc)
    print('SIFRELI FAT32 OK kilit, akış G/Ç, konak baytları ve yeniden açılış', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
