"""Üç gerçek QEMU depolama aygıtında 64 MiB FAT32 akışı."""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from dalga12_fat import Fat
from dalga12_imaj import Parti
from dalga12_kahin import boot, fsck, wait_for
from fat_yazici import hazirla
from surec_imaj import usb_hazirla
from surec_kahin import SurecConsole

BOY = 64 * 1024**2
PARCA = 16 * 1024
DOSYA = 'BUYUK.BIN'
AYGITLAR = (('sata0p1', 'dsata', 1), ('nvme0p1', 'dnvme', 2), ('usb1p1', 'u2', 1))


def buyuk_bolum(yol):
    hazirla(yol, gpt=True, toplam=96 * 1024**2 // 512)
    with yol.open('rb') as disk:
        disk.seek(2 * 512 + 16)
        kimlik, bas, son = struct.unpack('<16sQQ', disk.read(32))
    return Parti(yol, 1, bas, son - bas + 1, kimlik, 2)


def beklenen_ozet(tohum):
    parca = bytearray((i * 31 + i // 251) & 255 for i in range(PARCA))
    ozet = hashlib.sha256()
    for i in range(0, BOY, PARCA):
        struct.pack_into('<QQ', parca, 0, i, tohum)
        ozet.update(parca)
    return ozet.hexdigest()


def komut(c, kip, aygitlar):
    yollar = ' '.join(f'/diskler/{ad}/{DOSYA}' for ad, _, _ in aygitlar)
    ilk = c.ser.stat().st_size
    zamanlar = {}
    bas = time.monotonic()
    c.input(f'calistir /ev/bin/buyuk.elf {kip} {yollar}')

    def sonuc():
        yanit = c.ser.read_bytes()[ilk:]
        simdi = time.monotonic()
        for etiket, sira in re.findall(rb'^BUYUK (AC|HAZIR|YAYIN|TAMAM) ([12])$', yanit, re.M):
            zamanlar.setdefault((etiket, int(sira)), simdi)
        return yanit if yanit.endswith(b'KABUK_HAZIR\n') else None

    yanit = wait_for(c.p, sonuc, seconds=150)
    assert re.search(rb'^\[buyuk\.elf pid=\d+ cikis=0\]$', yanit, re.M), yanit
    beklenen = b'BUYUK SINIR OK\n' if kip == 'sinir' else b'BUYUK VERI OK\n'
    assert beklenen in yanit, yanit
    c.expected = c.output()
    if kip == 'sinir':
        return
    baslik, bitis = (b'YAYIN', b'TAMAM') if kip == 'yaz' else (b'AC', b'HAZIR')
    for sira, (ad, _, _) in enumerate(aygitlar, 1):
        sure = zamanlar[(bitis, sira)] - zamanlar[(baslik, sira)]
        print(f'BÜYÜK DİSK {ad} {kip} 64 MiB {sure:.3f} sn', flush=True)
    if kip == 'yaz' and len(aygitlar) == 2:
        assert zamanlar[(b'HAZIR', 2)] <= zamanlar[(b'YAYIN', 1)], zamanlar
    print(f'BÜYÜK AKIŞ {kip} {len(aygitlar)} aygıt {time.monotonic()-bas:.3f} sn', flush=True)


def sayac(q, alan):
    return {stat['device']: stat['stats'][alan] for stat in q.call('query-blockstats') if 'device' in stat}


def kos(w):
    usb = usb_hazirla(w, {'buyuk.elf': (w/'buyuk.elf').read_bytes()})
    sata, nvme, usb2 = (buyuk_bolum(w/f'B16-{ad}.img') for ad in ('sata', 'nvme', 'usb'))
    secenekler = {'usb2': usb2, 'ram': '384M', 'ag_aygitlari': ('-nic', 'none')}
    esp_ozet = hashlib.sha256(usb[0].read()).digest()
    for kip in ('yaz', 'oku'):
        with boot(w, usb[0], nvme, sata, **secenekler) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            if kip == 'yaz':
                for ad, _, _ in AYGITLAR:
                    c.run(f'bagla --yazilabilir {ad}')
            alan = 'wr_bytes' if kip == 'yaz' else 'rd_bytes'
            once = sayac(q, alan)
            bos = c.bos_cerceve()
            komut(c, kip, AYGITLAR[:2])
            assert c.bos_cerceve() == bos, (kip, 'iki akışın çerçeveleri')
            komut(c, kip, AYGITLAR[2:])
            assert c.bos_cerceve() == bos, (kip, 'USB akışının çerçeveleri')
            sonra = sayac(q, alan)
            for ad, aygit, _ in AYGITLAR:
                assert sonra[aygit] - once[aygit] >= BOY, (ad, alan, once, sonra)
            if kip == 'yaz':
                komut(c, 'sinir', AYGITLAR[2:])
                c.run('sync')
            c.shutdown()
    for part, (ad, _, tohum) in zip((sata, nvme, usb2), AYGITLAR):
        fat = Fat(part.read())
        icerik = fat.get('/'+DOSYA)
        ozet = hashlib.sha256(icerik).hexdigest()
        assert len(icerik) == BOY and ozet == beklenen_ozet(tohum), (ad, len(icerik), ozet)
        fat.verify_info()
        fsck(w, part, f'buyuk-{ad}')
        print(f'BÜYÜK DİSK SHA-256 {ad} {ozet}', flush=True)
    assert hashlib.sha256(usb[0].read()).digest() == esp_ozet


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    kos(parser.parse_args().dizin.resolve())
