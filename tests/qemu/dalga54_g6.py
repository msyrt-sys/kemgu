"""İki NVMe, USB, HDA ve e1000e ile G6 masaüstünün uçtan uca sınaması."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import sys
from threading import Thread

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import boot, sha, wait_for
from dalga29_ses_kahin import olc
from dalga41_kur_qemu import acilis_konsolu, komut
import gorunum139
from dalga42_masaustu_kahin import uygulama_hucre
from dalga47_rapor import rapor as oku
from dalga54_model import G6, denetle, tani_disk
from surec_elf import derle


def esp_ozeti(w, esp):
    metin = oku(esp.disk)
    satirlar = metin.splitlines()
    for beklenen in ('Açılış sayacı 1 (1 kayıt saklanıyor)', 'Son kayıtlı aşama MASAUSTU',
                     'Açılış kipi NORMAL', 'Makine ' + G6, 'Beklenip bulunamayan aygıtlar I219-LM',
                     '  G6 Mini 1/4 — NVMe', '  M900 Tiny 1/4 — SATA',
                     'PCI denetleyicileri NVMe 2, xHCI 1, HDA 1, Ethernet 1',
                     'Geçerli panik kaydı bulunamadı'):
        assert satirlar.count(beklenen) == 1, (beklenen, satirlar)
    assert 'Uyarı:' not in metin and '8086:10d3' not in metin
    ham = esp.read()
    fat = Fat(ham)
    bolum = w / 'g6.fat'
    bolum.write_bytes(ham)
    assert oku(bolum) == metin
    kok = w / 'bagli'
    d = kok / 'EFI' / 'KEMGU'
    d.mkdir(parents=True)
    for ad in ('GUNLUK.TXT', 'DONANIM.TXT'):
        (d / ad).write_bytes(icerik(fat, 'efi/kemgu/' + ad.lower()))
    assert oku(kok) == metin
    (d / 'SERI.CFG').write_bytes(b'2')
    assert 'Seri konsol tercihi PCI seri' in oku(kok)
    (d / 'SERI.CFG').write_bytes(b'9')
    with (d / 'GUNLUK.TXT').open('ab') as f:
        f.write(b'KEMGU 2 0 9\nyarim')
    p = d / 'DONANIM.TXT'
    p.write_bytes(p.read_bytes().rstrip(b'\0') + b'\nMAKINE Lenovo ThinkCentre M900 Tiny (10FL)\n')
    bozuk = oku(kok)
    assert 'SERI.CFG geçersiz' in bozuk and 'Seri konsol tercihi' not in bozuk
    assert 'Açılış sayacı 1' in bozuk and 'eksik veya bozuk kayıt atlandı' in bozuk
    assert 'Birden fazla makine' in bozuk and 'Makine ' not in bozuk and 'Beklenip' not in bozuk
    print('DALGA54 ESP GPT, FAT, dizin ve bozuk kayıtlar geçti', flush=True)


def kos(w, derleyici):
    for ad in ('masaustu', 'indir'):
        derle(derleyici, Path(f'test/kullanici/{ad}.kem'), w / f'{ad}.elf')
    usb, nvme, ikinci = tani_disk(w, masaustu=(w / 'masaustu.elf').read_bytes(),
                                  dosyalar={'indir.elf': (w / 'indir.elf').read_bytes()})
    once = [sha(d.disk) for d in (nvme, ikinci)]
    wav = w / 'g6.wav'
    ek = ('-smbios', f'type=1,manufacturer=HP,product={G6} PC',
          '-drive', f'if=none,id=m2,file={ikinci.disk},format=raw',
          '-device', 'nvme,drive=m2,serial=g6ikinci',
          '-netdev', 'user,id=yerel', '-device', 'e1000e,netdev=yerel',
          '-audiodev', f'wav,id=ses,path={wav},out.frequency=48000,out.channels=2,out.format=s16',
          '-device', 'intel-hda', '-device', 'hda-output,audiodev=ses')
    dizin = w / 'http'
    dizin.mkdir()
    veri = b'KEMGU G6\n' + bytes(range(256)) * 9
    (dizin / 'g6.dat').write_bytes(veri)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=dizin)) as sunucu:
        t = Thread(target=sunucu.serve_forever, daemon=True)
        t.start()
        try:
            with boot(w, usb[0], nvme, ikinci, sata_takili=False, ag_aygitlari=ek) as (q, p, ser):
                c = acilis_konsolu(w, q, p, ser)
                uygulama_hucre(c, *gorunum139.hucre(), '> ')
                if yol := os.environ.get('D54_EKRAN'):
                    from PIL import Image
                    Image.open(w / 'uygulama-hucre.ppm').save(Path(yol) / f'g6-{derleyici.name}.png')
                ilk = len(c.output())
                c.vurus('esc')
                wait_for(p, lambda: b'cikis=0]\nKABUK_HAZIR\n' in c.output()[ilk:])
                assert int.from_bytes(c.mem(c.symbols['ag_model'], 4), 'little') == 2
                url = f'http://10.0.2.2:{sunucu.server_port}/g6.dat'
                cevap = komut(c, f'baslat /ev/veri/indir.elf {url} /ev/g6.dat')
                assert b'indir tamam' in cevap, cevap
                assert b'HDA PCM OK\n' in komut(c, 'ses dene')
                c.expected = c.output()
                c.shutdown()
        finally:
            sunucu.shutdown()
            t.join()
    assert once == [sha(d.disk) for d in (nvme, ikinci)]
    assert icerik(Fat(usb[1].read()), 'g6.dat') == veri
    rapor = denetle(usb, G6, ['I219-LM'])
    assert 'RİSK Ses HDA' in rapor and 'RİSK Ağ e1000e' in rapor
    siniflar = [s.split()[3] for s in rapor if s.startswith('PCI_AYGIT ')]
    assert siniflar.count('010802') == 2 and '0c0330' in siniflar, siniflar
    esp_ozeti(w, usb[0])
    olc(wav, 1000, (3000, 12000))
    print('DALGA54 G6 iki NVMe, masaüstü, HTTP ve HDA geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
