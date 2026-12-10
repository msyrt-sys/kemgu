"""Yeni parolayı gerçek NVMe konuğuyla, veri sektörlerini konakla doğrula."""

from hashlib import pbkdf2_hmac
from hmac import digest
from pathlib import Path
import shlex
from stat import S_IMODE
import struct
import subprocess
import sys

from cryptography.hazmat.primitives.keywrap import aes_key_unwrap

from dalga12_imaj import gpt
from dalga12_kahin import boot
from dalga33_sifreli_kahin import ADET, ANAHTAR, PAROLA, SEKTOR, SIFRE_TURU, bolumu_coz, ext2_fikstur, parola_komut
from surec_imaj import imajlar
from surec_kahin import SurecConsole


KOMUT = 'python3 tools/codex/sifreli_imaj.py --parola-degistir --tur 100000 eski.img yeni.img'
YENI = b'yeni-dalga33-parola'


def komut(w, eski, yeni, parola=PAROLA):
    arg = shlex.split(KOMUT)
    arg[1] = str(Path(arg[1]).resolve())
    arg[-2:] = [eski, yeni]
    return subprocess.run(arg, cwd=w, input=b'\n'.join((parola, YENI, YENI, b'')),
                          start_new_session=True, capture_output=True, timeout=15)


def kos(w):
    eski = w / 'eski.img'
    yeni = w / 'yeni.img'
    icerik = ext2_fikstur(w, eski)
    once = eski.read_bytes()

    r = komut(w, 'eski.img', 'red.img', b'yanlis')
    assert r.returncode == 2 and not (w / 'red.img').exists(), r
    bozuk = bytearray(once)
    bozuk[-SEKTOR + 70] ^= 1
    (w / 'bozuk.img').write_bytes(bozuk)
    r = komut(w, 'bozuk.img', 'red.img')
    assert r.returncode == 2 and not (w / 'red.img').exists(), r
    r = komut(w, 'eski.img', 'eski.img')
    assert r.returncode == 2 and eski.read_bytes() == once, r

    r = komut(w, 'eski.img', 'yeni.img')
    assert r.returncode == 0 and eski.read_bytes() == once, r
    assert PAROLA not in r.stdout and YENI not in r.stdout
    assert S_IMODE(yeni.stat().st_mode) == 0o600
    sonra = yeni.read_bytes()
    assert len(sonra) == len(once) and sonra[:-SEKTOR] == once[:-SEKTOR]
    kapak = sonra[-SEKTOR:]
    imza, tur, tuz, sarili = struct.unpack_from('<8sI16s40s', kapak)
    assert (imza, tur) == (b'KEMXTS1!', 100_000)
    assert tuz != once[-SEKTOR + 12:-SEKTOR + 28]

    usb, _, sata = imajlar(w, {})
    nvme, = gpt(w / 'yenilenmis-nvme.img', [(yeni, 0, SIFRE_TURU)], bolum_sektor=ADET)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        parola_komut(c, 'sifreli ac nvme0p1', PAROLA.decode(), b'HATA sifreli parola veya baslik gecersiz\n')
        c.run('bagla ext2 nvme0p1 /mnt/gizli', b'HATA sifreli bolum kilitli\n')
        parola_komut(c, 'sifreli ac nvme0p1', YENI.decode())
        c.run('bagla ext2 nvme0p1 /mnt/gizli')
        c.run('cat /mnt/gizli/giris.txt', icerik)
        c.shutdown()
    assert PAROLA not in seri.read_bytes() and YENI not in seri.read_bytes()

    kok = pbkdf2_hmac('sha256', YENI, tuz, tur)
    assert digest(kok, kapak[:68], 'sha256') == kapak[68:100]
    assert aes_key_unwrap(digest(kok, b'KEMGU AES-KW v1', 'sha256')[:16], sarili) == ANAHTAR
    ext2 = w / 'sonuc.ext2'
    bolumu_coz(nvme, ext2, kapak=kapak)
    assert ext2.read_bytes() == (w / 'sade.ext2').read_bytes().ljust((ADET - 1) * SEKTOR, b'\0')
    subprocess.run(['e2fsck', '-fn', ext2], check=True, capture_output=True)
    print('PAROLA OK eski parola reddi, yeni parola, aynı XTS anahtarı ve aynı veri sektörleri', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
