"""Joliet adlarını ATAPI CD-ROM ve xorriso'nun Joliet okuyucusuyla sınar."""
from pathlib import Path
import subprocess
import sys

from ag_arac_kahin import komut
from ag_iki_konuk import hazir
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def dene(w, imaj, adlar, icerik):
    u, n, s = imajlar(w, {})
    aygit = ('-nic', 'none', '-drive', f'if=none,id=optik,media=cdrom,format=raw,readonly=on,file={imaj}',
             '-device', 'ide-cd,bus=ide.2,drive=optik')
    with boot(w, u[0], n, s, ag_aygitlari=aygit) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        if adlar is None:
            c.run('bagla iso 2 /mnt/cd', b'HATA Joliet dosya adi\n')
            return
        c.run('bagla iso 2 /mnt/cd', b'ISO BAGLI /mnt/cd\n')
        bulunan = komut(c, 'ls /mnt/cd').splitlines()[:-1]
        assert sorted(bulunan) == sorted(adlar), (bulunan, adlar)
        c.expected = c.output()
        c.run('cat /mnt/cd/Bir_Uzun_Dosya_Adi_Joliet.tar', icerik)
        c.run('cat /mnt/cd/bir_uzun_dosya_adi_joliet.tar', icerik)
        c.run('cat /mnt/cd/yok', b'HATA bulunamadi\n')


def kos(w):
    ad = 'Bir_Uzun_Dosya_Adi_Joliet.tar'
    tr = 'Çığ ve ışık ile uzun belge.txt'
    p = w / 'kok'
    p.mkdir()
    veri = b'Joliet uzun ad verisi\n'
    (p / ad).write_bytes(veri)
    (p / tr).write_bytes(b'Turkce\n')
    imaj = w / 'joliet.iso'
    subprocess.run(['xorriso', '-as', 'mkisofs', '--norock', '-J', '-o', imaj, p],
                   check=True, capture_output=True)
    k = subprocess.run(['xorriso', '-read_fs', 'norock', '-indev', imaj, '-find', '/', '-exec', 'echo', '--'],
                       check=True, capture_output=True)
    adlar = [x.strip(b"'")[1:] for x in k.stdout.splitlines() if x.strip(b"'") != b'/']
    assert set(adlar) == {ad.encode(), tr.encode()}, k.stdout
    dene(hazir(w, 'joliet'), imaj, adlar, veri)
    b = bytearray(imaj.read_bytes())
    parca = ad.encode('utf-16-be')
    i = b.find(parca)
    assert i >= 0
    b[i:i+2] = b'\xd8\x00'
    bozuk = w / 'bozuk.iso'
    bozuk.write_bytes(b)
    dene(hazir(w, 'bozuk'), bozuk, None, b'')
    print('Joliet: xorriso ile Türkçe ve uzun adlar, ATAPI dosya ve bozuk UCS-2 reddi')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
