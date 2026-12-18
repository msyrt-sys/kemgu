"""Tek komutla iki konuk süreci, korunan hedef ve temiz ara dosyalar."""
from pathlib import Path
import re
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga55_korpus import konak
from surec_elf import derle, denetle
from surec_imaj import imajlar


def kos(w, d):
    araclar = {}
    for ad in ('kemgu', 'ir'):
        p = Path('test/kullanici', 'kemgu.kem' if ad == 'kemgu' else 'parcalar/ir_elf.kem')
        elf = w / (ad + '.elf')
        derle(d, p, elf)
        araclar[elf.name] = elf.read_bytes()
    kaynak = w / 'x.kem'
    kaynak.write_text('''işlev main() -> tam32 {
    değişken k: tam32 = 7;
    değişken f: işlev() -> tam32 = || k * 6;
    yazdir_metin(kesirli_metin(7.5 / 2.0));
    ver f();
}
''', encoding='utf-8')
    assert konak(w, kaynak) == (42, b'3.75\n')
    dosya = {'x.kem': kaynak.read_bytes(), 'dolu.ll': b'koru', 'dolu.kem': kaynak.read_bytes(),
             'ret.kem': 'işlev main() -> tam32 { ver arg_sayi(); }'.encode(),
             'bozuk.kem': 'işlev main() -> tam32 { ver yok; }'.encode()}
    usb, nvme, sata = imajlar(w, araclar, dosyalar=dosya)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)

        def komut(ad, on, durum):
            def dene(ham):
                assert re.fullmatch(on + rb'\[kemgu\.elf pid=\d+ cikis=' + str(durum).encode()
                                    + rb'\]\n', ham), (ad, ham[:240])
            c.run('kemgu derle ' + ad, dene)

        c.run('cd /ev/veri')
        komut('x.kem', rb'ELF bayt, heap, tik\n(\d+\n){3}x\.elf\n', 0)
        komut('x.kem', rb'kemgu: hedef zaten var\n', 1)
        komut('dolu.kem', rb'kemgu: ara dosya olusturulamadi\n', 1)
        komut('x.elf', rb'Kullanim: kemgu derle kaynak.kem\n', 2)
        komut('bozuk.kem', rb'T002 1 \d+\nkemgu: derleme basarisiz\n', 1)
        komut('ret.kem', rb'ir_elf: desteklenmeyen IR\n\d+\n[^\n]+\nkemgu: derleme basarisiz\n', 1)

        def sonuc(ham):
            assert re.fullmatch(rb'3\.75\n\[x\.elf pid=\d+ cikis=42\]\n', ham), ham

        c.run('calistir /ev/veri/x.elf', sonuc)
        c.shutdown()
    fat = Fat(usb[1].read())
    for ad, veri in dosya.items():
        assert icerik(fat, 'veri/' + ad) == veri, ad
    veri, = [k for ad, (k, _, _) in fat.directory(fat.root).items() if ad.lower() == 'veri']
    adlar = {ad.lower() for ad in fat.directory(veri)} - {'.', '..'}
    assert adlar == set(dosya) | {'x.elf'}, adlar
    exe = w / 'x.elf'
    exe.write_bytes(icerik(fat, 'veri/x.elf'))
    denetle(exe)
    print('DALGA57 DERLE OK', d, '42, 5 ret')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
