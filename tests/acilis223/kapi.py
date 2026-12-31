"""Gerçek konuklar, ilk olay ve dosya sınırları. Süreyi değil işi sınırla."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from olc import eklenti, goster, hazirla, olc, oku, tablo

# D-1727/D-1728 kodu bir 64 KiB hizalama sınırını geçti: 2 195 648 → 2 261 960 bayt.
ARM = dict(cekirdek=2_320_000, masaustu=1_410_000, etkin=49_000_000, av_elf_baslat=18_000_000)
PC = dict(cekirdek=3_300_000, masaustu=1_590_000, efi=32_768, etkin=72_000_000,
          ks_masa_baslat=5_000_000, kxs_hazirla=11_000_000, bd_usb_diskleri=1_000_000)


def denetle(olcum, tavan):
    assert olcum.keys() == tavan.keys()
    for ad, sinir in tavan.items():
        assert 0 < olcum[ad] <= sinir, (ad, olcum[ad], sinir)


def sinirlar(w, arm, c, m, sonuc):
    tavan = ARM if arm else PC
    isler = {k: v[0]-v[2] for k, v in sonuc.items() if k != 'firmware'}
    olcum = dict(cekirdek=c.stat().st_size, masaustu=m.stat().st_size, etkin=sum(isler.values()))
    if not arm:
        olcum['efi'] = (w/'esp/EFI/BOOT/BOOTX64.EFI').stat().st_size
    for k in tavan.keys()-olcum.keys():
        olcum[k] = isler[k]
    print('Tavan denetimi', olcum)
    denetle(olcum, tavan)
    for ad, sinir in tavan.items():
        try:
            denetle({**olcum, ad: sinir+1}, tavan)
        except AssertionError as e:
            assert e.args == ((ad, sinir+1, sinir),)
        else:
            raise AssertionError(('Sınır aşımı kabul edildi', ad))
    print(len(tavan), 'tavan bozması reddedildi')


def kayit_dene(sonuc):
    for acik in (False, True):
        with redirect_stdout(StringIO()) as f:
            goster('konuk', sonuc, [], kayit=acik)
        beklenen = ['ACILIS223', 'konuk', 'ms', *(f'{k}={v[1]:.2f}' for k, v in sonuc.items())]
        assert f.getvalue() == (' '.join(beklenen)+'\n' if acik else '')


def iz_boz(w, arm, c, m):
    adim, liste = tablo(w, arm, c, m)
    yol = w/'iz'
    satirlar = yol.read_bytes().splitlines(keepends=True)
    # Son olayı kaldır. Eksik pencere çok ucuz görünse bile reddedilmeli.
    assert satirlar[len(adim)-1].startswith(b'-1 ')
    del satirlar[len(adim)-1]
    yol.write_bytes(b''.join(satirlar))
    try:
        oku(w, adim, liste)
    except AssertionError as e:
        assert e.args[0][0] == adim
    else:
        raise AssertionError('Kesik iz kabul edildi')


def kos(arm):
    with TemporaryDirectory(dir='build', prefix='a223-') as td:
        w = Path(td).resolve()
        if not arm:
            shutil.copyfile(Path(__file__).with_name('port.kem.in'), w/'port.kem')
            kaynak = Path('test/ornekler/kem_os_vfs_ortak.kem').read_text(encoding='utf-8')
            bas = kaynak.index('işlev kv_parcalar(')
            son = kaynak.index('işlev kv_aralik(', bas)
            deney = Path(__file__).with_name('zincir.kem.in').read_bytes()
            (w/'zincir.kem').write_bytes(deney + kaynak[bas:son].encode('utf-8'))
            subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', w/'port.kem', w/'zincir.kem'], check=True)
        eklenti(w)
        c, m = hazirla(w, arm)
        sonuc = olc(w, arm, c, m)
        sinirlar(w, arm, c, m, sonuc)
        kayit_dene(sonuc)
        iz_boz(w, arm, c, m)
        print('ACILIS223 OK', 'ARM64' if arm else 'x86_64')


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] not in (['arm'], ['pc']):
        raise ValueError('Açık denetimler ve arm veya pc gerekli')
    kos(sys.argv[1] == 'arm')
