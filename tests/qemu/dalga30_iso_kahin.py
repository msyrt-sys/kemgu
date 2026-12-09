"""Gerçek AHCI CD-ROM üstünde ISO9660 düzey 1 ve 2 okuması."""
from pathlib import Path
import subprocess
import sys

from ag_arac_kahin import komut
from ag_iki_konuk import hazir
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def dene(kok, iso, ad, beklenen, veri):
    w = hazir(kok, ad)
    u, n, s = imajlar(w, {})
    aygit = ('-nic', 'none', '-drive', f'if=none,id=optik,media=cdrom,format=raw,readonly=on,file={iso}',
             '-device', 'ide-cd,bus=ide.2,drive=optik')
    with boot(w, u[0], n, s, ag_aygitlari=aygit) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla iso 0 /mnt/cd', b'HATA ATAPI CD-ROM bulunamadi\n')
        if ad == 'bozuk':
            c.run('bagla iso 2 /mnt/cd', b'HATA ISO birim geometrisi\n')
            return
        assert b'ISO BAGLI /mnt/cd\n' in komut(c, 'bagla iso 2 /mnt/cd')
        kok_icerik = komut(c, 'ls /mnt/cd').splitlines()[:-1]
        alt_icerik = komut(c, 'ls /mnt/cd/alt').splitlines()[:-1]
        assert sorted(kok_icerik + [b'ALT/' + a for a in alt_icerik]) == sorted(beklenen), (kok_icerik, alt_icerik, beklenen)
        c.expected = c.output()
        c.run('cat /mnt/cd/alt/ad.txt', veri)
        c.run('cat /mnt/cd/yok', b'HATA bulunamadi\n')
        c.run('yaz /mnt/cd/alt/ad.txt degis', b'HATA bolum salt okunur\n')
        assert b'DF iso /mnt/cd' in komut(c, 'df /mnt/cd')


def kos(w):
    kaynak = w / 'kaynak'
    (kaynak / 'ALT').mkdir(parents=True)
    veri = b'ISO 9660 CD-ROM\n' * 160
    (kaynak / 'ALT' / 'AD.TXT').write_bytes(veri)
    (kaynak / 'KOK.TXT').write_text('kok\n', encoding='ascii')
    for duzey in (1, 2):
        if duzey == 2:
            (kaynak / 'BIR_UZUN_DOSYA_ADI.TXT').write_text('uzun\n', encoding='ascii')
        img = w / f'iso{duzey}.iso'
        subprocess.run(['xorriso', '-as', 'mkisofs', '--norock', '-iso-level', str(duzey), '-o', img, kaynak],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        k = subprocess.run(['xorriso', '-indev', img, '-find', '/', '-exec', 'echo', '--'],
                           check=True, capture_output=True)
        isimler = [a.strip(b"'").removeprefix(b'/') for a in k.stdout.splitlines()]
        isimler = [b'ALT/' if a == b'ALT' else a for a in isimler if a]
        assert b'ALT/AD.TXT' in isimler and b'KOK.TXT' in isimler, k.stdout
        dene(w, img, f'iso{duzey}', isimler, veri)
    bozuk = w / 'bozuk.iso'
    b = bytearray(img.read_bytes())
    b[16*2048+87] ^= 1
    bozuk.write_bytes(b)
    dene(w, bozuk, 'bozuk', [], b'')
    print('ATAPI, ISO düzey 1/2 ve xorriso dizin/bayt karşılaştırması geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
