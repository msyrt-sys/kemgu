"""H6 etkileşim dökümü. Depo kökünde python3 -B tools/codex/envanter127.py."""
from pathlib import Path
import re

KILAVUZ = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md')
MASA = Path('test/kullanici/masaustu.kem')
KAPILAR = {
    'masa_eslik117': 'masa117', 'x86_masa100': 'masa100',
    'gunluk_masa127': 'gunluk127', 'masa_kabul120': 'kabul120',
}
# Her kayıt (kaynak çapası, eylem, doğrudan gözlem yapan kapı).
# Hiçbir kapıyı yalnızca uygulamayı açtığı için bütün dallara yayma.
EYLEM = {
    'term_ad_mi(s,bas_ad,i,"echo")': ('echo', 'masa_eslik117'),
    'term_ad_mi(s,bas_ad,i,"pwd")': ('pwd', ''),
    'kag_esit(ad,"cd")': ('cd', 'gunluk_masa127'),
    'kag_esit(ad,"ls")': ('ls', ''),
    'term_ad_mi(s,bas_ad,i,"yardim")': ('yardim', 'gunluk_masa127'),
    'term_baslat(t,xs,is)': ('calistir', 'masa_eslik117'),
    'kod==65 ve t.dosya.kurulu': ('F7', 'masa_eslik117'),
    'kod==66 ve t.dosya.sec': ('F8', 'masa_eslik117'),
    'kod==67 { t.dosya.islem': ('F9', ''),
    'kod==60 { t.dosya.simge': ('F2', 'gunluk_masa127'),
    'kod==14 { dosya_ac': ('Backspace', 'x86_masa100'),
    'kod==28 { ver dosya_secili': ('Enter', 'masa_eslik117'),
    'kod==62 veya ((kod==63': ('F4 F5 F6 Delete', 'masa_eslik117'),
    'kod==87 { ver dosya_zip': ('F11', ''),
    'kod==61 ve dosya_usb': ('F3', ''),
    'b.girdi=BELGE_BUL': ('Ctrl+F', 'gunluk_masa127'),
    'b.girdi=BELGE_ARANAN': ('Ctrl+H', 'x86_masa100'),
    'b.girdi=BELGE_SATIR': ('Ctrl+G', 'gunluk_masa127'),
    'b.numara=değil': ('Ctrl+L', ''),
    'b.katla=değil': ('Ctrl+I', ''),
    'du_geri_al(&değişken b.t': ('Ctrl+Z Ctrl+Y', 'x86_masa100'),
    'yaz ve mod==3 ve kod==31': ('Ctrl+Shift+S', 'gunluk_masa127'),
    'yaz ve mod==3 ve kod==49': ('Ctrl+Shift+N', ''),
    'yaz ve mod==0 ve kod==65': ('F7', ''),
    'belge_calistir(&değişken b': ('F5 Shift+F5', ''),
    'tarama_yakinlik(': ('+ − 0', 'x86_masa100'),
    't.gorev.on_dakika=değil': ('F2', 'gunluk_masa127'),
    'kod==339 ve t.gorev.sec': ('Delete', 'masa_eslik117'),
    'ham_kod==62 ve ham_mod==4': ('Alt+F4', 'masa_eslik117'),
    'ham_kod==59 ve (ham_mod&4)': ('Alt+F1', 'masa_eslik117'),
    'ham_kod==60 ve ham_mod==4': ('Alt+F2', ''),
    'ham_kod==61 ve ham_mod==4': ('Alt+F3', ''),
    'ham_kod==32 ve ham_mod==0': ('Super+D', ''),
    'pnc_adim(&değişken m': ('Alt+Ok Alt+Shift+Ok', 'masa_eslik117'),
    'pnc_dose_yon(&değişken m': ('Super+Ok', 'masa_eslik117'),
    'ham_kod==311 ve ham_mod==1': ('Shift+PrintScreen', ''),
    'pano_tusu:': ('Super+V', ''),
    'ham_kod==59 ve ham_mod==0 ve super': ('Super+F1', ''),
    'ham_kod==50 ve ham_mod==6': ('Ctrl+Alt+M', ''),
    'ham_kod==57 ve ham_mod==6': ('Ctrl+Alt+Space', ''),
    'ham_kod==38 ve (ham_mod==6': ('Ctrl+Alt+L', ''),
    'ham_mod==6 veya ham_mod==7': ('Ctrl+Alt+Ok Ctrl+Alt+Shift+Ok', ''),
    'gecis_tusu:': ('Alt+Tab', 'masa_eslik117'),
    'masa_cubuk_tikla(&': ('Görev çubuğu', 'masa_eslik117'),
}
ADLAR = {'term': 'Terminal', 'dosya': 'Dosyalar', 'belge': 'Düzenle',
         'resim': 'Görüntüleyici', 'ayar': 'Ayarlar', 'erisim': 'Ayarlar',
         'efi': 'Ayarlar', 'ekran': 'Ayarlar', 'gorev': 'İzleyici', 'izleme': 'İzleyici'}
TUS = dict(enumerate('F1 F2 F3 F4 F5 F6 F7 F8 F9 F10'.split(), 59))
TUS.update({1: 'Esc', 14: 'Backspace', 15: 'Tab', 28: 'Enter', 87: 'F11', 88: 'F12',
            327: 'Home', 328: '↑', 329: 'PgUp', 331: '←', 333: '→', 335: 'End', 336: '↓',
            337: 'PgDn', 339: 'Delete'})
FARE = re.compile(r'tikla|tik_adet|teker|surukle|basili|fare|\bsol\b|\borta\b|cift_tik')
KOD = re.compile(r'\b(?:ham_)?kod\s*==\s*(\d+)')
METIN = re.compile(r'"([^"]*[A-Za-zÇĞİÖŞÜçğıöşü][^"]*)"')


def satirlar():
    for yol in (MASA, Path('drivers/ekran/pencere.kem'), Path('drivers/uygulama/ayarlar.kem'),
                Path('drivers/uygulama/masa_menu.kem'), Path('drivers/ekran/tarama.kem')):
        fn = ''
        for no, ham in enumerate(yol.read_text(encoding='utf-8').splitlines(), 1):
            s = ham.strip()
            if m := re.match(r'(?:genel )?işlev (\w+)\(', s):
                fn = m[1]
            if not fn or s.startswith('//') or fn.startswith(('web_', 'arsiv_', 'galeri_', 'arama_',
                    'takvim_', 'muzik_', 'masa_hesapla', 'masa_ilk_')):
                continue
            ad = ADLAR.get(fn.removeprefix('masa_').split('_')[0], 'Pencere')
            if 'tarama_' in fn or 'b.resim' in s:
                ad = 'Görüntüleyici'
            if 'MENU_' in s:
                for k, v in ADLAR.items():
                    if 'MENU_'+k.upper() in s:
                        ad = v
            for anahtar, (islem, kapi) in EYLEM.items():
                if anahtar in s:
                    yield ad, 'eylem', islem, yol, no, fn, kapi
                    break
            else:
                if kodlar := KOD.findall(s):
                    yield ad, 'tuş', ' '.join(TUS.get(int(k), 'kod='+k) for k in kodlar), yol, no, fn, ''
            if FARE.search(s) and ('eğer' in s or '(' in s):
                yield ad, 'fare', s, yol, no, fn, ''
            for metin in METIN.findall(s):
                if len(metin) > 2 and not metin.startswith('/'):
                    yield ad, 'metin', metin, yol, no, fn, ''


def envanter():
    rehber = KILAVUZ.read_text(encoding='utf-8').replace('`', '').splitlines()
    test = {k: p.read_text(encoding='utf-8') for k, ad in KAPILAR.items()
            if (p := Path('tests/qemu', ad+'.py')).exists()}
    yield 'Alan\tTür\tGirdi veya metin\tKaynak\tİşlev\tKapı\tKılavuz'
    for ad, tur, metin, yol, no, fn, kapi in satirlar():
        kapilar = {kapi} if kapi in test else set()
        if tur == 'metin' and len(metin) >= 6:
            kapilar.update(k for k, t in test.items() if repr(metin) in t)
        yer = next((f'{KILAVUZ}:{n}' for n, s in enumerate(rehber, 1)
                    if n >= 162 and metin in s), 'belgelenmedi')
        yield '\t'.join([ad, tur, metin.replace('\t', ' '), f'{yol}:{no}', fn,
                         ','.join('calistir_'+k for k in sorted(kapilar)) or 'sınanmadı', yer])


if __name__ == '__main__':
    print('\n'.join(envanter()))
