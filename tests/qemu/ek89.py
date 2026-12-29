"""Kurulu x86 konuğunda ayar ve kopyalama hatalarından sonra diski dışarıdan oku."""
import gorunum139
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from dalga12_fat import Fat
from gorunum139 import ODAK, ALT, baslik
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre
from dalga43_masaustu import ACILIS, ayar_dosyasi, baslat, kapat, tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import kurulu_imaj


def dene(w, kip):
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    ayar = {'sistem.cfg': b'ekran=1280x800\n'}
    ham = b'ekran=1920x1111\n'
    kaynak = bytes(range(256))*16384
    kok = {'masaustu.elf': (w/'masaustu.elf').read_bytes(), 'kaynak.bin': kaynak}
    if kip == 'dolu':
        kok['dolgu.bin'] = bytes(56 << 20)
    if kip == 'bozuk':
        ayar = {'sistem.cfg': ham, 'ayar0.bak': b'eski'}
    if kip == 'eksik':
        ayar = {}
    veri_yukle(w, veri, {'ayarlar': ayar, '': kok})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none'), 'gop_coz': (1280, 800)}
    esp = Fat(nvme.read()).get('/EFI/BOOT/BOOTX64.EFI')
    for i in range(2 if kip == 'bozuk' else 1):
        with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            uyari = [s for s in ser.read_bytes().splitlines() if b'UYARI ayarlar varsayilan' in s]
            print(kip, i, uyari, flush=True)
            assert ser.read_bytes().count(b'BILGI ayarlar varsayilan, sistem.cfg yok') == int(kip == 'eksik')
            if kip == 'bozuk' and i == 0:
                assert len(uyari) == 1 and b'/ayarlar/ayar1.bak' in uyari[0]
            else:
                assert not uyari
            konum = baslat(c)
            if kip in ('dolu', 'kopya'):
                c.vurus('f1', 'alt')
                c.vurus('down')
                c.vurus('ret')
                uygulama_hucre(c, *baslik(2), 'Dosyalar', arka=ODAK)
                y, _ = uygulama_hucre(c, *gorunum139.dosya(), 'kaynak.bin', satirlar=7)
                tikla(c, 292, y+6)

                def kopyala(hedef, ileti, iptal=False):
                    c.vurus('f5')
                    uygulama_hucre(c, *gorunum139.istem(), 'Kopyala hedefi: ', arka=ALT)
                    c.input(hedef)
                    if iptal:
                        c.vurus('esc')
                    if ileti in ('Disk dolu', 'Bölüm salt okunur'):
                        uygulama_hucre(c, *gorunum139.kutu(1280, 800), ileti, arka=0x2b1a20, on=0xffe4e6)
                        c.vurus('esc')
                    else:
                        uygulama_hucre(c, *gorunum139.durum(), ileti, arka=ALT)
                    print(hedef, ileti, flush=True)

                if kip == 'dolu':
                    kopyala('yarim.bin', 'Disk dolu')
                else:
                    kopyala('yarim.bin', 'Kopyalama iptal edildi', True)
                    kopyala('/diskler/nvme0p1/yarim.bin', 'Bölüm salt okunur')
                    kopyala('tam.bin', 'İşlem tamamlandı')
                c.vurus('f4', 'alt')
            kapat(c, konum)
            c.shutdown()
        fat = Fat(veri.read())
        fat.verify_info()
        if kip == 'bozuk':
            assert ayar_dosyasi(fat, 'ayar0.bak') == b'eski'
            assert ayar_dosyasi(fat, 'ayar1.bak') == ham
            assert b'1920x1111' not in ayar_dosyasi(fat, 'sistem.cfg')
        adlar = {ad.casefold(): ad for ad in fat.directory(fat.root)}
        assert 'yarim.bin' not in adlar and fat.get('/kaynak.bin') == kaynak
        if kip == 'kopya':
            assert fat.get('/'+adlar['tam.bin']) == kaynak
            bolum = Fat(nvme.read())
            assert 'yarim.bin' not in {ad.casefold() for ad in bolum.directory(bolum.root)}
            assert bolum.get('/EFI/BOOT/BOOTX64.EFI') == esp
    print('H6 ek', kip, 'OK', flush=True)


if __name__ == '__main__':
    for kip in ('kopya', 'dolu', 'bozuk', 'eksik'):
        with TemporaryDirectory(dir='build', prefix='ek89-') as tmp:
            w = Path(tmp).resolve()
            cekirdek_derle(w, sys.argv[1], CEKIRDEK)
            derle(sys.argv[1], Path('test/kullanici/masaustu.kem'), w/'masaustu.elf')
            dene(w, kip)
