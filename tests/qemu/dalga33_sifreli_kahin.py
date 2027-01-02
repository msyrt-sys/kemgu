"""AES-XTS bölümünü konakta kodla ve konuk yazılarını ayrı bir kitaplıkla çöz."""

from hashlib import pbkdf2_hmac, sha256
from hmac import digest
from pathlib import Path
import struct
import subprocess
import sys
from time import monotonic
from uuid import UUID

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.keywrap import aes_key_wrap

from bekle import tam_seri
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


SEKTOR = 512
ADET = 8192
SIFRE_TURU = UUID("b3b36ab1-68c3-4f7b-9511-d63a46b7df17")
PAROLA = b'dalgaotuzucparola'
ANAHTAR = bytes.fromhex('2718281828459045235360287471352631415926535897932384626433832795')


def baslik(parola, anahtar):
    tuz = b'QEMU dalga 33 X!'
    tur = 100_000
    kok = pbkdf2_hmac('sha256', parola, tuz, tur)
    kek = digest(kok, b'KEMGU AES-KW v1', 'sha256')[:16]
    alan = struct.pack('<8sI16s40s', b'KEMXTS1!', tur, tuz, aes_key_wrap(kek, anahtar))
    return (alan + digest(kok, alan, 'sha256')).ljust(SEKTOR, b'\0')


def donustur(anahtar, lba, b, coz=False):
    sifre = Cipher(algorithms.AES(anahtar), modes.XTS(lba.to_bytes(16, 'little')))
    islem = sifre.decryptor() if coz else sifre.encryptor()
    return islem.update(b) + islem.finalize()


def ext2_fikstur(w, hedef):
    sade = w / 'sade.ext2'
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-b', '1024', sade, '4095'], check=True)
    giris = w / 'giris.txt'
    giris.write_bytes(b'Bu veri QEMU diskinin sifreli bolumundedir.\n')
    subprocess.run(['debugfs', '-w', '-R', f'write {giris} /giris.txt', sade], check=True, capture_output=True)
    with sade.open('rb') as kaynak, hedef.open('wb') as cikis:
        for lba in range(ADET - 1):
            blok = kaynak.read(SEKTOR).ljust(SEKTOR, b'\0')
            cikis.write(donustur(ANAHTAR, lba, blok))
        cikis.write(baslik(PAROLA, ANAHTAR))
    return giris.read_bytes()


def bolumu_coz(bolum, hedef, anahtar=ANAHTAR, kapak=None):
    if kapak is None:
        kapak = baslik(PAROLA, ANAHTAR)
    with bolum.disk.open('rb') as disk, hedef.open('wb') as cikis:
        disk.seek(bolum.start * SEKTOR)
        for lba in range(bolum.count - 1):
            blok = disk.read(SEKTOR)
            assert len(blok) == SEKTOR
            cikis.write(donustur(anahtar, lba, blok, coz=True))
        assert disk.read(SEKTOR) == kapak


def parola_komut(c, komut, parola, sonuc=b''):
    c.input(komut)
    istem = c.expected + b'PAROLA\nOKU HAZIR\n'
    tam_seri(komut, c.output, istem, c.p, 10)
    c.input(parola)
    bas = monotonic()
    c.expected = istem + sonuc + b'KABUK_HAZIR\n'
    tam_seri('PBKDF2', c.output, c.expected, c.p, 90)
    print(f'PBKDF2 {monotonic()-bas:.2f} sn', flush=True)


def ic_ret(s):
    assert s.startswith(b'BOLUM RET nvme0 lba=') and s.endswith(b'HATA ic disk salt okunur\n'), s


def kos(w):
    sifreli = w / 'sifreli.img'
    beklenen = ext2_fikstur(w, sifreli)
    bos = w / 'bos.img'
    with bos.open('wb') as f:
        f.truncate(ADET * SEKTOR)
    usb, _, sata = imajlar(w, {})
    # İç diskler salt okunurdur (22.12). Yazma çıkarılabilir bellekte, ret ve okuma NVMe'de ölçülür.
    bellek, _ = gpt(w / 'sifreli-usb.img', [(sifreli, 0, SIFRE_TURU), (bos, 0, DATA)], bolum_sektor=ADET)
    nvme, _ = gpt(w / 'sifreli-nvme.img', [(sifreli, 0, SIFRE_TURU), (bos, 0, DATA)], bolum_sektor=ADET)
    ic_ozet = sha256(nvme.disk.read_bytes()).digest()
    with boot(w, usb[0], nvme, sata, usb2=bellek, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        c.run('sifreli ac usb1p9', b'HATA sifreli bolum bulunamadi\n')
        c.run('sifreli ac usb1p2', b'HATA sifreli bolum basligi yok\n')
        c.run('bagla ext2 usb1p1 /mnt/gizli', b'HATA sifreli bolum kilitli\n')
        c.run('ext2_buyut usb1 1', b'HATA sifreli bolum kilitli\n')
        parola_komut(c, 'sifreli ac usb1p1', 'yanlisparola', b'HATA sifreli parola veya baslik gecersiz\n')
        c.run('bagla ext2-rw usb1p1 /mnt/gizli', b'HATA sifreli bolum kilitli\n')
        parola_komut(c, 'sifreli ac usb1p1', PAROLA.decode())
        c.run('sifreli ac usb1p1', b'HATA sifreli bolum zaten acik\n')
        c.run('bagla ext2-rw usb1p1 /mnt/gizli')
        c.run('cat /mnt/gizli/giris.txt', beklenen)
        c.run('yaz /mnt/gizli/yeni.txt qemubaytlari')
        c.run('cat /mnt/gizli/yeni.txt', b'qemubaytlari\n')
        c.run('sync')
        # Parola iç diski okumaya açar, yazmaya açmaz.
        parola_komut(c, 'sifreli ac nvme0p1', PAROLA.decode())
        c.run('bagla ext2-rw nvme0p1 /mnt/ic', ic_ret)
        c.run('bagla ext2 nvme0p1 /mnt/ic')
        c.run('cat /mnt/ic/giris.txt', beklenen)
        c.shutdown()
    assert PAROLA not in seri.read_bytes() and b'yanlisparola' not in seri.read_bytes()
    assert sha256(nvme.disk.read_bytes()).digest() == ic_ozet, 'iç disk değişti'
    ham = bellek.disk.read_bytes()
    assert beklenen not in ham and b'qemubaytlari' not in ham
    sonuc = w / 'konuk.ext2'
    bolumu_coz(bellek, sonuc)
    veri = subprocess.run(['debugfs', '-R', 'cat /yeni.txt', sonuc], check=True, capture_output=True)
    assert veri.stdout == b'qemubaytlari', veri
    subprocess.run(['e2fsck', '-fn', sonuc], check=True, capture_output=True)
    print('SIFRELI OK gizli parola, AES-XTS veri ve konak ext2 baytlari', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
