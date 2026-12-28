"""Önerinin derlenebilir kopyalarındaki yazım kusurlarını gerçek kapı yakalamalı."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, 'tools/belge')
from olc136 import bellek
from tani136 import kaynak_denetle, oku


def dene(kaynak):
    asil = oku(kaynak)
    metin = kaynak_denetle(asil)
    hedef = metin['P090']
    degisim = [
        ('harf', 'Donus bitmedi. Sonuna nokta koyun.'),
        ('uzunluk', 'Dönüş ' + 'çok ' * 40 + 'uzun. Kısaltın.'),
        ('iki cümle', 'Dönüş deyimi bitmedi.'),
        ('iki cümle', hedef + ' Düzeltin.'),
        ('iç terim', 'Dönüş için frame yok. Kapsamı denetleyin.'),
        ('iç terim', 'KARMA gösterim geçersiz. Tipi denetleyin.'),
        ('sözlük', 'Referans geçersiz. Başvuruyu düzeltin.'),
        ('sözlük', 'Lambda eksik. Kapanış ekleyin.'),
        ('yazım', 'İşlem tuketilmedi. Değeri kullanın.'),
        ('kaçış', r'Dönüşte \n var. İşareti silin.'),
        ('ortak ileti', metin['P082']),
    ]
    with tempfile.TemporaryDirectory(dir='build/oneri') as td:
        f = Path(td) / 'selfhost/codegen.kem'
        f.parent.mkdir()
        shutil.copyfile('selfhost/konak.kem', f.with_name('konak.kem'))
        for no, (neden, yeni) in enumerate(degisim, 1):
            if asil.count(hedef) != 1 or yeni == hedef:
                raise ValueError('Tekil değişiklik yapılamadı')
            f.write_text(asil.replace(hedef, yeni), encoding='utf-8', newline='')
            if oku(f).count(f'"{yeni}"') != asil.count(f'"{yeni}"') + 1:
                raise ValueError('Değişiklik doğrulanamadı')
            bellek()
            subprocess.run(['build/codegen', '--llvm', '--tahliye', f], stdout=subprocess.DEVNULL,
                           check=True, timeout=180)
            try:
                kaynak_denetle(oku(f))
            except ValueError as exc:
                if neden not in str(exc):
                    raise
                print(no, neden, 'yakalandı', flush=True)
            else:
                raise ValueError(f'Sessiz sabotaj {no}')
    kaynak_denetle(oku(kaynak))


if __name__ == '__main__':
    dene(Path(sys.argv[1]))
