"""H6 etkileşim dökümü. Depo kökünde python3 -B tools/codex/envanter127.py."""
from pathlib import Path
import ast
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
    'kag_esit(ad,"ssh") veya kag_esit(ad,"indir")': ('ssh indir', ''),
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
    'MENU_DOSYALAR ve mod==2 ve kod==33': ('Ctrl+F', ''),
    'mod==2 ve kod==47 ve t.dosya.islem': ('Ctrl+V', ''),
    'kod==62 veya ((kod==63': ('F4 F5 F6 Delete', 'x86_masa100'),
    'kod==87 { ver dosya_zip': ('F11', ''),
    'kod==61 ve dosya_usb': ('F3', ''),
    'eğer kod==31 {': ('Ctrl+S', 'masa_eslik117'),
    'b.girdi=BELGE_BUL': ('Ctrl+F', 'gunluk_masa127'),
    'b.girdi=BELGE_ARANAN': ('Ctrl+H', 'x86_masa100'),
    'b.girdi=BELGE_SATIR': ('Ctrl+G', 'gunluk_masa127'),
    'b.numara=değil': ('Ctrl+L', ''),
    'b.katla=değil': ('Ctrl+I', ''),
    'b.t.yer=du_sozcuk_adim(': ('Ctrl+Shift+Sol Ctrl+Shift+Sağ', ''),
    'du_geri_al(&değişken b.t': ('Ctrl+Z Ctrl+Y', 'x86_masa100'),
    'yaz ve mod==3 ve kod==31': ('Ctrl+Shift+S', 'gunluk_masa127'),
    'yaz ve mod==3 ve kod==49': ('Ctrl+Shift+N', ''),
    'yaz ve mod==0 ve kod==65': ('F7', ''),
    'belge_calistir(&değişken b': ('F5 Shift+F5', ''),
    't.galeri.yakin=tarama_yakinlik(': ('+ - 0', 'x86_masa100'),
    'kod!=331 ve kod!=333 { ver; }': ('Sol Sağ', 'x86_masa100'),
    'pnc_kapat(m,i);': ('Kapatma düğmesi', 'masa_eslik117'),
    'pnc_kucult(m,i);': ('Başlıktaki çizgi', 'masa_eslik117'),
    'pnc_buyut(m,p.kimlik)': ('Başlığı çift tıklama', ''),
    'pnc_tut(m,p,dx,dy,zaman)': ('Başlığı sürükleme', 'masa_eslik117'),
    'pnc_dose_konum(m,i,tx,ty)': ('Kenara sürükleme', 'masa_eslik117'),
    'belge_fare(&değişken': ('Düzenle seçim', ''),
    't.tur==MENU_AYARLAR ve tiklandi': ('Ayar satırına tıklama', ''),
    't.tur==MENU_IZLEYICI ve tiklandi': ('Süreç satırına tıklama', ''),
    'dosya_fare(&değişken': ('Dosya seçimi', ''),
    'term_fare_teker(&değişken': ('Tekerlek', ''),
    'term_kaydir(&değişken t,0-teker': ('Tekerlek', ''),
    't.tur==MENU_DUZENLE ve t.belge.girdi==0 ve mod==2 ve kod==46': ('Ctrl+C', ''),
    't.tur==MENU_DUZENLE ve mod==2 ve kod==47': ('Ctrl+V', ''),
    '(mod==3 veya (denetimler ve mod==2 ve t.sec_bas!=t.sec_son)) ve kod==46': ('Ctrl+C Ctrl+Shift+C', 'x86_masa100'),
    '(mod==3 veya (denetimler ve mod==2)) ve kod==47': ('Ctrl+V Ctrl+Shift+V', 'x86_masa100'),
    'denetimler ve mod==2 ve kod==46 ve değil t.uzak': ('Ctrl+C', 'x86_masa100'),
    'ham_kod==24 ve ham_mod==3': ('Ctrl+Shift+O', ''),
    'ham_kod==311 ve ham_mod==0': ('PrintScreen Alt+PrintScreen', ''),
    'masa_kisayol_ilk() ->': ('Alt+T Alt+D Alt+A', ''),
    't.gorev.on_dakika=değil': ('F2', 'gunluk_masa127'),
    'kod==339 ve t.gorev.sec': ('Delete', 'masa_eslik117'),
    'ham_kod==62 ve ham_mod==4': ('Alt+F4', 'masa_eslik117'),
    'değişken menu_cik: mantıksal=eylem==MENU_KAPAT': ('Kapat', 'gunluk_masa127'),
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
            18: 'E', 35: 'H', 46: 'C', 47: 'V', 38: 'L', 50: 'M', 347: 'Super', 348: 'Super',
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
            if s == '}' and ham == s:
                fn = ''
            if not fn or s.startswith('//') or fn.startswith(('web_', 'arsiv_', 'galeri_', 'arama_',
                    'takvim_', 'muzik_', 'masa_hesapla', 'masa_ilk_')):
                continue
            ad = ADLAR.get(fn.removeprefix('masa_').split('_')[0], 'Pencere')
            if fn.startswith('term_glif') or 'MENU_TARAYICI' in s or '.web.' in s:
                continue
            if 'tarama_' in fn or 'b.resim' in s:
                ad = 'Görüntüleyici'
            if 't.dosya.' in s:
                ad = 'Dosyalar'
            if fn == 'term_tus' and (tus := re.match(r'(\d+) =>', s)):
                yield ad, 'tuş', TUS[int(tus[1])], yol, no, fn, ''
            if 'MENU_' in s:
                for k, v in {**ADLAR, 'duzenle': 'Düzenle', 'dosyalar': 'Dosyalar',
                             'izleyici': 'İzleyici', 'goruntuleyici': 'Görüntüleyici'}.items():
                    if 'MENU_'+k.upper() in s:
                        ad = v
            for anahtar, (islem, kapi) in EYLEM.items():
                if anahtar == 'eğer kod==31 {' and fn != 'belge_kisayol':
                    continue
                if anahtar in s:
                    if islem == 'Düzenle seçim':
                        ad = 'Düzenle'
                    elif islem == 'Dosya seçimi':
                        ad = 'Dosyalar'
                    elif islem == 'Tekerlek' or 'denetimler ve mod==' in anahtar:
                        ad = 'Terminal'
                    yield ad, 'eylem', islem, yol, no, fn, kapi
                    break
            else:
                if fn != 'belge_kisayol' and '(*p).kod' not in s:
                    for k in dict.fromkeys(KOD.findall(s)):
                        yield ad, 'tuş', TUS.get(int(k), 'kod='+k), yol, no, fn, ''
            fare = fn.endswith(('fare', 'fare_zaman', '_tut')) or fn == 'masa_yurut'
            if fare and FARE.search(s) and ('eğer' in s or '(' in s):
                yield ad, 'fare', s, yol, no, fn, ''
            for metin in METIN.findall(s):
                if len(metin) > 2 and not metin.startswith('/'):
                    yield ad, 'metin', metin, yol, no, fn, ''


def belge_kaniti():
    # Kılavuz denetiminin girdi-kapı tablosunu ikinci bir kopya tutmadan al.
    agac = ast.parse(Path('tools/belge/iddialar.py').read_text(encoding='utf-8'))
    for atama in agac.body:
        if isinstance(atama, ast.Assign) and getattr(atama.targets[0], 'id', '') == 'GIRDI':
            return ast.literal_eval(atama.value)
    raise ValueError('Kılavuz girdi tablosu bulunamadı')


def envanter():
    rehber = KILAVUZ.read_text(encoding='utf-8').replace('`', '').splitlines()
    ilk = rehber.index('## Masaüstü')+1
    son = rehber.index('## Güncelleme')
    konak = Path('tests/drivers/gunluk127/onarim.py').read_text(encoding='utf-8')
    girdi = belge_kaniti()
    test = {k: p.read_text(encoding='utf-8') for k, ad in KAPILAR.items()
            if (p := Path('tests/qemu', ad+'.py')).exists()}
    yield 'Alan\tTür\tGirdi veya metin\tKaynak\tİşlev\tKapı\tKılavuz'
    for ad, tur, metin, yol, no, fn, kapi in satirlar():
        if ad == 'Ayarlar' and fn == 'masa_ayar_tus':
            if metin == 'F3':
                kapi = 'masa_eslik117'
            if metin == 'F1':
                kapi = 'masa_kabul120'
        kapilar = {kapi} if kapi in test else set()
        if tur == 'metin' and len(metin) >= 6:
            kapilar.update(k for k, t in test.items() if repr(metin) in t)
            if f'kag_esit(b.ileti,"{metin}")' in konak:
                kapilar.add('gunluk_konak127')
        if tur == 'eylem' and metin in ('F4 F5 F6 Delete', 'Ctrl+Z Ctrl+Y', 'Alt+Ok Alt+Shift+Ok',
                                        'Ctrl+Alt+Ok Ctrl+Alt+Shift+Ok', 'F5 Shift+F5',
                                        'PrintScreen Alt+PrintScreen', 'Alt+T Alt+D Alt+A', 'ssh indir',
                                        'Ctrl+C Ctrl+Shift+C', 'Ctrl+V Ctrl+Shift+V', 'Sol Sağ', '+ - 0',
                                        'Ctrl+Shift+Sol Ctrl+Shift+Sağ'):
            parcalar = metin.split()
        else:
            parcalar = [metin]
        for metin in parcalar:
            kanit = kapilar.copy()
            if metin in ('Ctrl+Shift+C', 'Ctrl+Shift+V', 'Alt+Shift+Ok'):
                kanit.discard('x86_masa100')
                kanit.discard('masa_eslik117')
            if (ad, metin) in {('Görüntüleyici', '+'), ('Görüntüleyici', '0'),
                               ('Pencere', 'Ctrl+Alt+Ok'), ('Ayarlar', 'F3')}:
                kanit.add('gunluk_masa127')
            if tur == 'fare' or metin.startswith('kod='):
                yer = 'belgelenmedi'
            else:
                uygun = [n for n, s in enumerate(rehber, 1)
                         if ilk <= n <= son and metin.strip() in s
                         and (len(metin)>5 or metin.strip() in re.findall(r'[\w+]+', s))]
                ilgili = [n for n in uygun if ad in rehber[n-1]]
                yer = f'{KILAVUZ}:{(ilgili or uygun)[0]}' if uygun else 'belgelenmedi'
            kapilar_tam = {'calistir_'+k for k in kanit}
            if tur in ('eylem', 'tuş'):
                for baslik, hedef in girdi.items():
                    if ((ad == 'Pencere' and baslik == metin) or
                            (baslik.startswith(ad+"'da ") or baslik.startswith(ad+"'de ")) and
                            metin in re.findall(r'[\w+]+', baslik) or
                            (ad in ('Terminal', 'Düzenle') and baslik == 'Ctrl+C, Ctrl+V'
                             and metin in ('Ctrl+C', 'Ctrl+V'))):
                        kapilar_tam.add(hedef)
            if metin == 'Program bulunamadı. Yolu denetle':
                kapilar_tam.add('calistir_gunluk_konak127')
            if metin == 'Kaydetmeden kapat? E/H':
                kapilar_tam.update(('dalga42-pano', 'dalga42-surukle'))
            yield '\t'.join([ad, tur, metin.replace('\t', ' '), f'{yol}:{no}', fn,
                         ','.join(sorted(kapilar_tam)) or 'sınanmadı', yer])


if __name__ == '__main__':
    print('\n'.join(envanter()))
