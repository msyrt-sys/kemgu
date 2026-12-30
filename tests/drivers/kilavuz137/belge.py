"""İlk günü üret ve denetle. Depo kökünde bu betiği --yaz ile çalıştır."""
import argparse
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(KOK / 'tools/belge'))
import kullanici

SABLON = Path(__file__).with_name('ilk_gun.md.in')
HEDEF = KOK / 'belgeler/kullanici/ilk_gun.md'
BASVURU = kullanici.yardim.KILAVUZ
AYRAC = '<div style="break-before: page"></div>'
UYGULAMALAR = ['Terminal', 'Dosyalar', 'Düzenle', 'Görüntüleyici', 'Ayarlar', 'Görev yöneticisi']
SAYFALAR = ['Başlarken', 'USB hazırlama ve açma', 'İlk açılış ve hesap',
            'İnternete bağlanma', 'Dosyalarım nerede?', *UYGULAMALAR,
            'Ses, ekran, klavye ve saat', 'Kapatma', 'Sorun giderme']
YASAK = re.compile(r'\b(?:make|qemu|elf|uart|pxe|mavlink|ovmf|qmp|gop|bootstrap|llvm|'
                   r'fat32|nvme|abi|ps/2|ramfb|x86_64|arm64)\b|depo kökü', re.I)
TUS = re.compile(r'(?<!\w)(?:(?:Alt|Ctrl|Super|Shift)\+)*(?:F\d+|Boşluk|Enter|Esc|Delete|'
                 r'Backspace|PgUp|PgDn|Tab|Sol|Sağ|Aşağı|[A-Z]|0|[+-])(?!\w)')
# Sol sütun şablondaki eylem. Tuş adı, başvurunun işlev sütunuyla bulunur.
# Aynı F tuşunun başka bir penceredeki varlığı kanıt sayılmaz.
SATIRLAR = {
    'menu onay': 'Uygulama menüsünü açar',
    'kapat_pencere': 'Odaktaki pencereyi kapatır',
    'gec': 'Etkin masaüstündeki pencerelerin küçük',
    'kilit': 'Masaüstünü kilitler',
    'kilit_diger': 'Super+L gibi',
    'duzen': 'Masaüstünde Türkçe Q',
    'cikis': 'Giriş alanı veya panel',
    'adres _ _': 'Adresi düzenler, geri',
    'ust': 'Üst dizine döner',
    'klasor': 'Klasör adı ister',
    '_ dosya_kopya tasi': 'Görünümü değiştirir',
    'cop cop_ac geri_al _': 'Çöpe taşır, çöpü açar',
    'cikar': 'USB diskini eşitleyip',
    'kaydet': 'Belgeyi kaydeder',
    'farkli': 'Yeni bir adla kaydeder',
    'geri _': 'Son değişikliği geri alır',
    'kopyala yapistir': 'Terminal ve Düzenle arasında',
    'sayfa_geri sayfa_ileri': 'Geçmişte gezinir',
    'buyut kucult olcek': 'Yaklaşır, uzaklaşır',
    'ag': 'Ağ sekmesini açar',
    'yazi tema': 'İçerik yazısını',
    'golge': 'Gölge ve animasyonu',
    'parlaklik bekleme': 'Parlaklığı ve boşta',
    'durdur': 'Seçilen süreci durdurmak',
}
# İşleyicinin değiştirici ve tuş kodları. Dalga 127'deki kaynak çapalarını
# kullanıcı sayfalarında geçen bağlamlarla sınırla.
KOD = {
    ('menu', 'Alt+F1'): 'ham_kod==59 ve (ham_mod&4)!=0',
    ('kapat_pencere', 'Alt+F4'): 'ham_kod==62 ve ham_mod==4',
    ('gec', 'Alt+Tab'): 'ham_kod==15 ve (ham_mod&4)!=0',
    ('asagi', 'Aşağı'): 'ham_kod==336 veya ham_kod==15',
    ('onay', 'Enter'): 'ham_kod==28 { eylem=dizi_al(menu.sira',
    ('cikis', 'Esc'): 'değil menu_tusu ve tur==1 ve ham_kod==1',
    ('kilit', 'Super+L'): 'ham_kod==38 ve (ham_mod==6 veya (ham_mod==0 ve super!=0))',
    ('kilit_diger', 'Ctrl+Alt+L'): 'ham_kod==38 ve (ham_mod==6',
    ('duzen', 'Ctrl+Alt+Boşluk'): 'ham_kod==57 ve ham_mod==6',
    ('kaydet', 'Ctrl+S'): 'kod==31 {\n        eğer metin_uzunluk(b.yol)==0 { b.girdi=BELGE_KAYDET',
    ('farkli', 'Ctrl+Shift+S'): 'yaz ve mod==3 ve kod==31 {\n        b.girdi=BELGE_KAYDET',
    ('geri', 'Ctrl+Z'): 'kod==44 veya kod==21',
    ('adres', 'Ctrl+L'): 'mod==2 ve kod==38 { web_girdi_ac(t,WEB_ADRES)',
    ('kopyala', 'Ctrl+C'): 'denetimler ve mod==2 ve t.sec_bas!=t.sec_son)) ve kod==46',
    ('yapistir', 'Ctrl+V'): 't.tur==MENU_DUZENLE ve mod==2 ve kod==47',
    ('sayfa_geri sayfa_ileri', 'PgUp/PgDn'): 'kod==329 veya kod==337 {\n',
    ('ust', 'Backspace'): 'kod==14 { dosya_ac',
    ('cikar', 'F3'): 'kod==61 ve dosya_usb_mi',
    ('klasor dosya_kopya tasi cop', 'F4/F5/F6/Delete'): 'kod==62 veya ((kod==63 veya kod==64 veya kod==339)',
    ('cop_ac', 'F7'): 'kod==65 ve t.dosya.kurulu',
    ('geri_al', 'F8'): 'kod==66 ve t.dosya.sec',
    ('durdur', 'Delete'): 'kod==339 ve t.gorev.sec>0',
    ('sol sag', 'Sol/Sağ'): 'kod!=331 ve kod!=333 ve kod!=327 ve kod!=335 ve kod!=329 ve kod!=337 { ver; }',
    ('evet', 'E'): 'harf==69 veya harf==101',
    ('hayir', 'H'): 'harf==72 veya harf==104',
    ('onceki', 'F2'): 'tus==60 { ver -2; }',
}


def oku(p):
    return p.read_text(encoding='utf-8')


def girdiler(basvuru):
    masa = basvuru.split('## Masaüstü\n')[1].split('\n### ')[0]
    satirlar = re.findall(r'^\| (.+?) \| (.+?) \| (?:Tuş|İşlem) \|$', masa, re.M)
    tablo = dict(satirlar)
    if len(tablo) != len(satirlar):
        raise ValueError('Yinelenen girdi')
    tuslar = {}
    for eylemler, islev in SATIRLAR.items():
        satir = [g for g, i in satirlar if i.startswith(islev)]
        if len(satir) != 1:
            raise ValueError('Eksik veya çift işlev ' + islev)
        for ad, tus in zip(eylemler.split(), TUS.findall(satir[0]), strict=True):
            if ad != '_':
                tuslar[ad] = tus
    tuslar['onceki'] = tablo['İlk açılış'].split()[0]
    tuslar['evet'], tuslar['hayir'] = TUS.findall(tablo['Kapatma düğmesi'])[-2:]
    tuslar['sol'], tuslar['sag'] = TUS.findall(tablo["Görüntüleyici'de +, -, 0"])
    tuslar['asagi'] = TUS.findall(tablo['Ctrl+Alt+Ok'])[-1]
    return tuslar


def kaynaklar():
    masa = kullanici.oku('test/kullanici/masaustu.kem')
    menu = kullanici.oku('drivers/uygulama/masa_menu.kem')
    adlar = set(re.findall(r'kimlik==MENU_\w+ \{ ver "([^"]+)"', menu))
    if 'Terminal' in adlar and '"Terminal "' in masa:
        adlar.add('Terminal 1')
    kaynak = '\n'.join([masa, kullanici.oku('drivers/uygulama/ilk_acilis.kem'),
                         kullanici.oku('test/ornekler/kem_os_x86_kabuk.kem')])
    iletiler = {s.strip() for s in re.findall(r'"([^"\n]+)"', kaynak)}
    return masa, adlar, iletiler


def uret(sablon, basvuru, komutlar):
    alan = {ad: '**' + tus + '**' for ad, tus in girdiler(basvuru).items()}
    alan['sayfa'] = AYRAC
    for komut, ek in [('kapat', ''), ('masaustu', ' ac'), ('echo', ' merhaba')]:
        if komut not in komutlar:
            raise ValueError('Komut eksik ' + komut)
        alan['komut:' + komut] = '`' + komut + ek + '`'
    if set(re.findall(r'{{([^{}]+)}}', sablon)) != alan.keys():
        raise ValueError('Şablon alanları uyuşmuyor')
    return re.sub(r'{{([^{}]+)}}', lambda m: alan[m[1]], sablon)


def parcalar(s):
    # Satır kaydırma, bağlantı biçimi veya madde imleri kopyayı gizlemesin.
    for p in re.split(r'\n\s*\n|\n(?=[|*-] )', s):
        soz = re.findall(r'\w+', re.sub(r'\]\([^)]+\)', '', p).casefold())
        for i in range(len(soz) - 11):
            yield tuple(soz[i:i+12])


def denetle(s, beklenen, basvuru, masa, adlar, iletiler):
    gorunen = re.sub(r'\]\([^)]+\)', ']', s)
    if YASAK.search(gorunen):
        raise ValueError('Teknik terim')
    if set(parcalar(gorunen)) & set(parcalar(basvuru)):
        raise ValueError('Başvurudan yinelenen anlatım')
    sayfalar = s.split(AYRAC)
    if (re.findall(r'^## (.+)$', s, re.M) != SAYFALAR or len(sayfalar) != len(SAYFALAR)
            or len(sayfalar) > 25 or any(len(p.split()) > 250 for p in sayfalar)):
        raise ValueError('Sayfa sırası veya boyutu')
    beklenen_tus = {}
    for (eylemler, tus), iz in KOD.items():
        if iz not in masa:
            raise ValueError('İşleyici eksik ' + tus)
        beklenen_tus.update(zip(eylemler.split(), tus.split('/'), strict=True))
    if 'menu_cik: mantıksal=eylem==MENU_KAPAT' not in masa:
        raise ValueError('Kapat işleyicisi eksik')
    ayar = masa.split('işlev masa_ayar_tus(')[1].split('\nişlev ')[0]
    for no, ad in enumerate('ag yazi tema golge parlaklik bekleme'.split(), 1):
        if f'kod=={58+no} ' not in ayar:
            raise ValueError('Ayarlar tuşu eksik')
        beklenen_tus[ad] = f'F{no}'
    tarama = kullanici.oku('drivers/ekran/tarama.kem')
    for ad, t in zip(('buyut', 'kucult', 'olcek'), '+-0', strict=True):
        if f'u=={ord(t)} ' not in tarama:
            raise ValueError('Resim ölçeği tuşu')
        beklenen_tus[ad] = t
    if girdiler(basvuru) != beklenen_tus:
        raise ValueError('Kısayol tablosu ve kaynak farklı')
    tuslar = set(beklenen_tus.values())
    imler = set(re.findall(r'\*\*([^*\n]+)\*\*', s))
    if (imler | set(UYGULAMALAR)) - tuslar - adlar:
        raise ValueError('Menü veya tuş bilinmiyor')
    mesajlar = set(re.findall(r'“([^”\n]+)”', s))
    if mesajlar - iletiler:
        raise ValueError(f'İleti kaynakta yok {mesajlar - iletiler}')
    if imler & tuslar != tuslar:
        raise ValueError('Kısayol eksik')
    if s != beklenen:
        raise ValueError('Kılavuz şablondan farklı')
    return len(imler & tuslar), len((imler | set(UYGULAMALAR)) & adlar), len(mesajlar)


def sabotaj(iyi, basvuru, masa, adlar, iletiler):
    # Depoya yazmadan tek tarafı boz. Başka bir hataya düşen örneği sayma.
    deneyler = [
        ('tuş', 'Alt+F1', 'Alt+F13', 'Menü veya tuş'),
        ('menü', '**Düzenle**', '**Yazı masası**', 'Menü veya tuş'),
        ('ileti', '“Kaydedildi”', '“Kayıt tamam”', 'İleti kaynakta yok'),
        ('terim', 'İlk notunu', 'QEMU ile ilk notunu', 'Teknik terim'),
        ('sayfa', '## Kapatma', '## Uyku', 'Sayfa sırası'),
        ('bağlam', 'F7** ile çöpü', 'F4** ile çöpü', 'Kılavuz şablondan'),
        ('sıra', 'okuna iki kez', 'okuna üç kez', 'Kılavuz şablondan'),
        ('yol', '/ram/not.txt', '/ev/not.txt', 'Kılavuz şablondan'),
        ('ileti kaynağı', 'Kaydedildi', '', 'İleti kaynakta yok'),
        ('eylem kaynağı', 'kod==65 ve t.dosya.kurulu', 'kod==69 ve t.dosya.kurulu', 'İşleyici eksik F7'),
        ('tablo', "Dosyalar'da Delete, F7, F8", "Dosyalar'da Delete, F8, F7", 'Kısayol tablosu'),
        ('yineleme', '', '', 'Başvurudan yinelenen'),
    ]
    for ad, eski, yeni, neden in deneyler:
        belge, kod, metinler = iyi, masa, iletiler
        tablo = basvuru
        if ad == 'tablo':
            tablo = basvuru.replace(eski, yeni, 1)
        elif ad == 'ileti kaynağı':
            metinler = iletiler - {eski}
        elif ad == 'eylem kaynağı':
            kod = masa.replace(eski, yeni, 1)
        elif ad == 'yineleme':
            belge += basvuru.split('### Pencereli masaüstü\n')[1].split('\n###')[0]
        else:
            belge = iyi.replace(eski, yeni, 1)
        if (belge, kod, metinler, tablo) == (iyi, masa, iletiler, basvuru):
            raise ValueError('Bozma uygulanmadı ' + ad)
        try:
            denetle(belge, iyi, tablo, kod, adlar, metinler)
        except ValueError as hata:
            if not str(hata).startswith(neden):
                raise
            print(f'Sabotaj reddedildi · {ad} · {hata}')
        else:
            raise ValueError('Bozma kaçtı ' + ad)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz', action='store_true')
    yaz = p.parse_args().yaz
    basvuru = oku(BASVURU)
    komutlar = dict(kullanici.yardim.tablo())
    beklenen = uret(oku(SABLON), basvuru, komutlar)
    kaynak = kaynaklar()
    sayi = denetle(beklenen if yaz else oku(HEDEF), beklenen, basvuru, *kaynak)
    sabotaj(beklenen, basvuru, *kaynak)
    if yaz:
        HEDEF.write_text(beklenen, encoding='utf-8', newline='')
    print(f'{len(SAYFALAR)} sayfa, {len(komutlar)} komut, %d tuş, %d ad, %d ileti' % sayi)


if __name__ == '__main__':
    main()
