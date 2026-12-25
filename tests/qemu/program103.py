"""Aynı FAT girdileriyle iki kabukta bütün kullanıcı ELF'lerini karşılaştır."""
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from bekle import BeklemeAsimi
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole

KAYNAKLAR = sorted(Path('test/kullanici').glob('*.kem'))
GIRDI = {'g.txt': b'bir iki uc\n', 'k.kem': 'işlev ana() -> tam32 { ver 0; }\n'.encode()}
ARG = {ad: '/ev/veri/g.txt' for ad in ('head', 'tail', 'wc', 'kedi', 'sort', 'uniq', 'say')}
ARG.update(echo='bir iki', hesap='4+3', merhaba='iki', kemgu='--check /ev/veri/k.kem',
           grep='iki /ev/veri/g.txt', diff='/ev/veri/g.txt /ev/veri/g.txt')


def komut(ad):
    return 'baslat '+ad+' '+ARG.get(ad, '--yardim')


def programlar(w):
    return {p.stem+'.elf': (w/(p.stem+'.elf')).read_bytes() for p in KAYNAKLAR}


def arm(kok, w):
    sonuc = {}
    for p in KAYNAKLAR:
        with TemporaryDirectory(dir=kok) as td:
            ad = p.stem
            veri = {'bin': programlar(w), 'veri': GIRDI}
            with kabuk_ac(Path(td)/'a', Path('build/kem_os.img').resolve(),
                          dosyalar=veri, ek=('-no-reboot',)) as (c, _, _):
                try:
                    sinir = 130 if ad == 'dalga43_gorev_yuku' else 22 if ad == 'isden' else 8
                    b = c.komut(komut(ad), sure=sinir)
                    durum = c.komut('sonuc')
                    sonuc[ad] = b, durum
                except BeklemeAsimi:
                    sonuc[ad] = None
                print('ARM', ad, str(sonuc[ad])[:240], flush=True)
    return sonuc


def x86(w):
    sonuc = {}
    usb, nvme, sata = imajlar(w, programlar(w), dosyalar=GIRDI)
    while len(sonuc) < len(KAYNAKLAR):
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                  ag_aygitlari=('-nic', 'none'), smp=1) as (q, p, ser):
            c = SurecConsole(w, q, p, ser)
            with ser.open('rb') as f:
                f.seek(0, 2)
                seri = SeriAkis(p, f)
                for kaynak in KAYNAKLAR[len(sonuc):]:
                    ad = kaynak.stem
                    try:
                        sinir = 130 if ad == 'dalga43_gorev_yuku' else 22 if ad == 'isden' else 8
                        ham = komut(ad).encode()
                        for i, tus in enumerate(ham, 1):
                            seri.gonder(bytes([tus]))
                            seri.bekle(b'> '+ham[:i], 5)
                        seri.gonder(b'\r')
                        son = b'KABUK_HAZIR\n'
                        b = seri.bekle(son, sinir)[1:-len(son)]
                        durum = seri_komut(seri, 'sonuc')[1:-len(son)]
                        bitis = rb'\['+re.escape(ad.encode())+rb'\.elf pid=[0-9]+ cikis='+re.escape(durum.strip())+rb'\]\n$'
                        b, adet = re.subn(bitis, b'', b)
                        assert adet == 1, (ad, b, durum)
                        sonuc[ad] = b, durum
                    except BeklemeAsimi:
                        sonuc[ad] = None
                    print('X86', ad, str(sonuc[ad])[:240], flush=True)
                    if sonuc[ad] is None:
                        break
                else:
                    c.expected = c.output()
                    c.shutdown()
    return sonuc


def karsilastir(a, x):
    assert set(a) == set(x) == {p.stem for p in KAYNAKLAR}
    # Grafik ve ağ aygıtı, sinyal veya tuş gereken komutlar da ölçülür.
    # Başarısız satırı eşit sayma. Yeni bir fark kapıyı düşürür.
    acik = {'cozumle', 'dosyalar', 'duzenle', 'ekranden', 'isden',
            'kaynakden', 'merhaba', 'saat', 'sinyal', 'tus'}
    fark = {ad for ad in a if a[ad] is None or a[ad] != x[ad]}
    for ad in sorted(fark):
        print('FARK', komut(ad), 'ARM', a[ad], 'x86', x[ad])
    print('Aynı çıktı ve kod', len(a)-len(fark), '/', len(a), flush=True)
    assert not fark-acik, fark-acik
    for ad, beklenen in {'echo': b'bir iki\n', 'hesap': b'7\n', 'boruden': b'',
                         'buyukelf': b'', 'kemgu': b'OK\n', 'kedi': GIRDI['g.txt']}.items():
        assert a[ad] == x[ad] == (beklenen, b'0\n'), (ad, a[ad], x[ad])


def kos(derleyici):
    if not shutil.which('qemu-system-x86_64'):
        print('ATLANDI (qemu-system-x86_64 yok)')
        return
    with TemporaryDirectory(dir='build', prefix='p103-') as td:
        kok = Path(td).resolve()
        x = kok/'x'
        x.mkdir()
        cekirdek_derle(x, derleyici, CEKIRDEK)
        for p in KAYNAKLAR:
            for dizin, hedef in ((x, False), (kok/'a', True)):
                derle(derleyici, p, dizin/(p.stem+'.elf'), arm=hedef)
        karsilastir(arm(kok, kok/'a'), x86(x))


if __name__ == '__main__':
    kos(sys.argv[1])
