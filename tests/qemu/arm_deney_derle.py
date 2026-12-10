"""Üretim çekirdeğini aynı boot ve kullanıcı yerleşimiyle ayrı bir .kem deneyine bağlar."""
from pathlib import Path
from ag_arm_derle import derle


def deney_derle(dizin, ad, kullanici_kodu="", *, derleyici=Path('build/kemgu'),
                 cekirdek=Path('build/kem_os_comb.kem')):
    ana = cekirdek.read_text(encoding='utf-8')
    giris = 'işlev main() -> tam32 {'
    if ana.count(giris) != 1:
        raise ValueError('Birleşik ARM çekirdeğinde tek main bekleniyor')
    deney = Path(__file__).with_name(ad).read_text(encoding='utf-8')
    kaynak = dizin / 'deney.kem'
    kaynak.write_text(ana.replace(giris, 'işlev kas_os_giris() -> tam32 {') + '\n' + kullanici_kodu + '\n' + deney, encoding='utf-8')
    return derle(dizin, derleyici, kaynak)
