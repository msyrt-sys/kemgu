"""Kısa kapı. Uzun QEMU eşliği ve üç PC aygıtı bağımsız komutlarla ölçülür."""
from hashlib import file_digest
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

import boz229
from olc229 import arm, sayilan
from ortak import derle
from plan229 import D, hazirla, kos

# Python: e8e6b8111 ELF'i ile olc229.py arm, sırasıyla komut tavanı,
# QMP okuma, yazma, sektör, boşaltma. G/Ç iki yönde de kesin eşleşir.
TAVAN = {
    'ekle': (6450000, 76, 246, 1322, 96),
    'rastgele': (19200000, 272, 624, 4704, 192),
    'tasi': (1190000, 8, 27, 154, 11),
    'akis': (18400000, 37, 124, 2138, 36),
}


def denetle(ad, r):
    tavan, *io = TAVAN[ad]
    for simge in ('y/_start', 'kem_os/av_esitle'):
        assert r['islev'].get(simge, 0) > 0, ('simge', ad, simge)
    n = sum(sayilan(r['islev']).values())
    assert 0 < n <= tavan, ('komut', ad, n, tavan)
    gercek = [r['io'][k] for k in ('okuma', 'yazma', 'sektor', 'bosalt')]
    assert gercek == io, ('G/Ç', ad, gercek, io)


def kirmizi(neden, dene):
    try:
        dene()
    except AssertionError as e:
        assert e.args[0][0] == neden, e
        print('YAZMA229 RED', neden, flush=True)
    else:
        raise AssertionError(('sessiz bozma', neden))


def olcum(w):
    sonuc = arm(w, Path('build/kem_os.img'))
    assert sonuc.keys() == TAVAN.keys()
    for ad, r in sonuc.items():
        denetle(ad, r)
        for simge in ('y/_start', 'kem_os/av_esitle'):
            bozuk = dict(r, islev=dict(r['islev']))
            del bozuk['islev'][simge]
            kirmizi('simge', lambda: denetle(ad, bozuk))
        # Tek işlev fazladan tavan kadar komut tüketirse kapı düşmeli.
        bozuk = dict(r, islev=dict(r['islev'], ek=TAVAN[ad][0]))
        kirmizi('komut', lambda: denetle(ad, bozuk))
        for alan in ('okuma', 'yazma', 'sektor', 'bosalt'):
            bozuk = dict(r, io=dict(r['io']))
            bozuk['io'][alan] -= 1
            kirmizi('G/Ç', lambda: denetle(ad, bozuk))


def ozet(yol):
    with yol.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def esit(yol, beklenen):
    assert ozet(yol) == beklenen, (yol.name, beklenen)


def imaj(w):
    # plan229.py e8e6b8111 çıktısındaki cmp ile doğrulanan eski iz ve disk özetleri.
    satirlar = (D/'taban.tsv').read_text(encoding='utf-8').splitlines()
    assert len(satirlar) == 10
    p = hazirla(w)
    for i, satir in enumerate(satirlar):
        no, iz, disk = satir.split('\t')
        assert int(no) == i
        a, b = kos(p, i)
        esit(a, iz)
        esit(b, disk)
    print('YAZMA229 100000 işlem, 10 iz, 10 imaj eşit', flush=True)
    with b.open('r+b') as f:
        x = f.read(1)[0]
        f.seek(0)
        f.write(bytes([x ^ 1]))
    kirmizi('disk.img', lambda: esit(b, disk))

    # Aynanın üst bitini, dizin kesimini ve PC günlüğünün ilk kaydını boz.
    for yol, eski, yeni, kod in [
        ('drivers/fs/fat32_sektor_yaz.kem', 'oku_u8(b,o+3)&240', '0', 0),
        ('drivers/fs/fat32_sektor_yaz.kem', 'iken i < s.bpb.fat_sayisi {', 'iken i < 1 {', 0),
        ('drivers/fs/fat32_sektor_yaz.kem', 'j<n ve j!=kesim', 'j<n', 2),
        ('imaj.kem', 'j: tam32=ilk_meta;', 'j: tam32=ilk_meta+1;', 11),
        ('imaj.kem', 'eğer veri ve asama==0 { i=0; }', 'eğer veri ve asama==0 { i=1; }', 0),
    ]:
        dosya = w/yol
        s = dosya.read_text(encoding='utf-8')
        assert s.count(eski) == 1, eski
        dosya.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')
        program = derle(w, 'imaj.kem', 'boz')
        a.unlink()
        b.unlink(missing_ok=True)
        r = subprocess.run([program, '0', a, b], capture_output=True, timeout=30)
        assert r.returncode == kod, (eski, r)
        if kod == 0:
            assert r.stdout.strip() == b'10000'
            kirmizi('iz', lambda: esit(a, satirlar[0].split('\t')[1]))
        else:
            assert r.stdout.strip() == {2: b'FAT bozuk zincir\n30', 11: b'8'}[kod], r
            print('YAZMA229 RED', eski, kod, r.stdout.strip(), flush=True)
        dosya.write_text(s, encoding='utf-8', newline='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k229-') as td:
        w = Path(td).resolve()
        olcum(w)
        boz229.dene(w)
        imaj(w/'plan')
    print('YAZMA229 OK', round(monotonic()-bas, 2), 'sn')
