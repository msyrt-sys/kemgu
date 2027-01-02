"""Derleyiciye masaüstünün kendi geçişlerini ver. QEMU ve disk gerektirmez."""
import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
MASA = KOK/'test/kullanici/masaustu.kem'
KONAK = Path(__file__).with_name('konak.kem.in')


def oku(p):
    return p.read_text(encoding='utf-8')


def govde(s, ad, tur='işlev'):
    # Seçilen bildirimler soldan başlar ve tek başına duran } ile biter.
    desen = rf'^{tur} {ad}\b.*?^}}$'
    eslesme, = re.findall(desen, s, re.M | re.S)
    return eslesme


def konak(s):
    parcalar = [x for x in s.splitlines() if x.startswith((
        'kullan drivers::duzenle::', 'kullan drivers::uygulama::masa_menu::',
        'kullan drivers::uygulama::gezgin::', 'kullan drivers::ortak::utf8::',
        'kullan drivers::girdi::satir::', 'kullan drivers::uygulama::bul::', 'sabit BELGE_'))]
    parcalar.append('kullan drivers::ekran::pencere::{ PencereMasa, Pencere, pnc_masa, pnc_ac, '
                    'pnc_kimlik_kucult, pnc_masa_sec, pnc_adim, pnc_fare_zaman, pnc_dose_yon };')
    parcalar.extend(govde(s, ad, 'yapı') for ad in ['MasaBelge', 'MasaEylem'])
    parcalar.append(next(x for x in s.splitlines() if x.startswith('yapı MasaTani ')))
    ag = oku(KOK/'runtime/kullanici/ortak/kem_ag.kem')
    parcalar.extend(govde(ag, ad) for ad in ['kag_esit', 'kag_sayi'])
    islevler = """
        masa_alt masa_ust masa_arac masa_eylem dosya_yol
        belge_bos belge_yeni belge_sablon belge_yenilenebilir belge_girdi_uygula
        belge_ara belge_bul belge_birak_icerik belge_duzenle_ac belge_acma_hatasi belge_yukle
        belge_yazma_siniri belge_sinir_ileti belge_damga belge_uzanti masa_belge_tur belge_yapistir belge_kisayol
        belge_kaydet_goster belge_kaydet_izinli masa_kirli_bul masa_belge_kirli masa_belge_onay
    """.split()
    parcalar.extend(govde(s, ad) for ad in islevler)
    parcalar.append(oku(KONAK))
    return '\n'.join(parcalar)


# Çağıranlar ve beklenen çağrı sayıları. Arşiv ve görüntüleyici de
# belge altyapısını kullanır. Yeni bir doğrudan yazarı sessizce kabul etme.
YOLLAR = {
    'belge_bos': 'term_yeni term_duzen_bolge dosya_zip_olustur arsiv_ac_icerik arsiv_cikar '
                 'belge_yeni masa_donanim_ac belge_ac_icerik',
    'belge_yeni': 'belge_sablon belge_duzenle_ac:2',
    'belge_yenilenebilir': 'belge_sablon belge_duzenle_ac',
    'belge_duzenle_ac': 'belge_ac_icerik belge_birak_icerik',
    'belge_sablon': 'belge_tus_icerik',
    'belge_acma_hatasi': 'belge_duzenle_ac belge_ac_icerik masa_yurut web_sayfa_oku',
    'belge_ac_icerik': 'masa_uygulama_bolge resim_tus',
    'belge_birak_icerik': 'masa_uygulama_bolge',
    'belge_kisayol': 'belge_tus_icerik:2',
    'belge_girdi_uygula': 'belge_tus_icerik',
    'belge_yapistir': 'masa_uygulama_bolge belge_sablon belge_tus_icerik:2',
    'belge_kaydet_goster': 'belge_girdi_uygula belge_kisayol',
    'belge_kaydet_izinli': 'dosya_zip_olustur arsiv_cikar belge_kaydet_goster',
    'belge_oku': 'dosya_zip_olustur arsiv_ac_icerik belge_yukle',
    'belge_yukle': 'belge_duzenle_ac belge_ac_icerik',
    'belge_ac': 'masa_uygulama_ac:4 masa_yurut',
    'belge_birak': 'masa_yurut',
    'masa_belge_onay': 'masa_yurut:5',
    'masa_belge_kirli': 'masa_kirli_bul masa_yurut:3',
    'masa_kirli_bul': 'masa_yurut:5',
    'masa_kapanis': 'masa_yurut',
    'masa_oturum_kaydet': 'masa_kapanis masa_yurut:6',
    'masa_uygulama_ac': 'arama_ac masa_llvm_ac masa_genel_arama_ac masa_oturum_kur masa_yurut:6',
    'masa_ayar_klavye': 'masa_ayar_sec masa_yurut',
    'masa_ayar_ag_yaz': 'masa_ayar_sec masa_ayar_duzen_bitir masa_ilk_kaydet',
    'sis_masa_guc': 'masa_yurut:6',
    'MasaBelge {': 'belge_bos',
    'pnc_kimlik_kapat': 'masa_uygulama_ac:4 masa_yurut:5',
    'pnc_ac': 'masa_oturum_ac masa_uygulama_ac masa_yurut masa_izleme',
    'masa_son_dosya_ekle': 'belge_kaydet_goster belge_duzenle_ac belge_ac_icerik:2',
    'dosya_secili': 'dosya_tus dosya_fare',
    'dosya_uygula': 'dosya_isle masa_yurut',
    'web_sekme_sec': 'web_sekme masa_uygulama_ac',
    'masa_tus_yolla': 'masa_arac_fare kutu_fare:2 masa_yurut:2',
    '.belge=': 'term_duzen_bolge web_sayfa_birak web_sayfa_oku belge_satirlar_icerik '
               'masa_donanim_ac belge_duzenle_ac:2 belge_ac_icerik belge_tus_icerik',
}


def denetle(s):
    # Dizgilerdeki örnek kod ve yorumlar çağrı değildir.
    maske = re.sub(r'//[^\n]*|"[^"\n]*"|/\*.*?\*/', ' ', s, flags=re.S)
    bolum = re.split(r'\bişlev\s+(\w+)\s*\(', maske)
    islevler = dict(zip(bolum[1::2], bolum[2::2]))
    bulunan = {ad: Counter() for ad in YOLLAR}
    for ad, metin in islevler.items():
        for hedef in re.findall(r'\b(\w+)\s*\(', metin):
            if hedef in bulunan:
                bulunan[hedef][ad] += 1
        # Dönüş tipini ve yapı tanımını kurulumdan ayır. Yeni yolun belgeyi veya
        # tamponu doğrudan değiştirerek yükleme ve onayı atlamasına izin verme.
        govde_metni = re.sub(r'(?:->|\byapı)\s*MasaBelge\b', '', metin)
        for _ in re.finditer(r'\bMasaBelge\s*\{', govde_metni):
            bulunan['MasaBelge {'][ad] += 1
        for _ in re.finditer(r'\.\s*belge\s*=(?!=)', metin):
            bulunan['.belge='][ad] += 1
        if re.search(r'\.\s*belge\s*\.\s*(yol|t(\s*\.\s*(kirli|veri))?)\s*=(?!=)', metin):
            raise ValueError(f'Ortak işlev dışından belge değişikliği ({ad})')

    yurut = re.sub(r'\s+', '', islevler['masa_yurut'])
    # Alt+F4 ve fare ayrı hedef seçer. Esc, menü ve komutlar aynı taramayı
    # ister. Önceden onaylı güç işlemleri ayrı kayıt yapar.
    for parca, adet in {
        'cikis_istegi=doğru;': 3,
        'eğer(eylem==MENU_UYKUveyaeylem==MENU_YENIDEN)vemasa_kirli_bul(&m,oturumlar)>0{': 1,
        'kapat_belge=masa_kirli_bul(&m,oturumlar);eğerkapat_belge<1{masa_kapanis(': 1,
        'eğermasa_belge_kirli(oturumlar,m.odak){': 1,
        'eğermasa_belge_kirli(oturumlar,aday){': 1,
        'eğermasa_belge_kirli(oturumlar,acik){kapat_belge=acik;': 1,
        'masa_oturum_kaydet(masa_kayit,&m,oturumlar);ver0;': 6,
        'ver0;': 8,
    }.items():
        if yurut.count(parca) != adet:
            raise ValueError(f'Onaysız kapanış veya eksik çıkış yolu ({parca})')
    for hedef, liste in YOLLAR.items():
        beklenen = Counter()
        for oge in liste.split():
            ad, _, adet = oge.partition(':')
            beklenen[ad] = int(adet or 1)
        if bulunan[hedef] != beklenen:
            raise ValueError(f'Eksik veya ortak işlevi atlayan yol {hedef}, '
                             f'eksik {beklenen-bulunan[hedef]}, fazla {bulunan[hedef]-beklenen}')
    print(f'YOL166 yapı OK, {len(YOLLAR)} çağrı ve atama grubu', flush=True)


def calistir(s):
    denetle(s)
    with TemporaryDirectory(dir='build', prefix='yol166-') as tmp:
        p = Path(tmp)/'durum.kem'
        p.write_text(konak(s), encoding='utf-8', newline='')
        subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', str(p)], check=True, timeout=50)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kaynak', type=Path, default=MASA)
    try:
        calistir(oku(parser.parse_args().kaynak))
    except ValueError as hata:
        raise SystemExit(str(hata)) from hata
    except subprocess.CalledProcessError as hata:
        raise SystemExit(hata.returncode) from hata
