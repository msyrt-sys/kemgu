"""Üretim çekirdeğini aynı boot ve kullanıcı yerleşimiyle ayrı bir .kem deneyine bağlar."""
from pathlib import Path
from ag_arm_derle import derle

# QMP'nin adla okuduğu sayaçları da dışarıdan çağrılan girişler gibi koru.
KISA = {
    'dalga52_arm_token_konuk.kem': (),
    'arm_kilit_konuk.kem': ('kas_kayitlar', 'kas_adet', 'kak_deney_alani', 'kdl_dtb_adres'),
    'arm_bag_nesli_konuk.kem': ('avv_rapor',),
    'arm_tlb_konuk.kem': ('kat_sonuc',),
    'arm_bellek_konuk.kem': ('kas_kayitlar', 'kaf_yonetim', 'kab_tablo'),
    'arm_surec_konuk.kem': ('kap_etkin',),
    'arm_fat_konuk.kem': (),
}


def deney_derle(dizin, ad, kullanici_kodu="", *, derleyici=Path('build/kemgu'),
                 cekirdek=Path('build/kem_os_comb.kem')):
    ana = cekirdek.read_text(encoding='utf-8')
    giris = 'işlev main() -> tam32 {'
    if ana.count(giris) != 1:
        raise ValueError('Birleşik ARM çekirdeğinde tek main bekleniyor')
    deney = Path(__file__).with_name(ad).read_text(encoding='utf-8')
    kaynak = dizin / 'deney.kem'
    kaynak.write_text(ana.replace(giris, 'işlev kas_os_giris() -> tam32 {') + '\n' + kullanici_kodu + '\n' + deney, encoding='utf-8')
    return derle(dizin, derleyici, kaynak, koru=KISA.get(ad))
