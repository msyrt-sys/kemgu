"""Yalnız gözlemleri yorumla. Duvar saati, ağ ve git bu karara girmez."""
from ipaddress import IPv4Address
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kosucu import masa120
from yuk.kabul_egilim import egilim

GECTI, KALDI, YOK = 'geçti', 'kaldı', 'ölçülemedi'
MADDELER = ('H5.1', 'H5.2', 'H5.3', 'H5.4', 'H5.6', 'H5.7', 'H5.8', 'H5.9',
            'H6.1', 'H6.2', 'H6.5')
EFI = 'KEMGU EFI GIRIS'
PXE = 'KEMGU EFI AG IMZA OK'
# OVMF hem seri hem konsol yolundan DEVIR yazabilir. SONRASI yalnız seri yoldadır.
DEVIR = 'KEMGU EFI SONRASI'
KABUK = 'KABUK_HAZIR'
IMAJ = re.compile(r'G157 IMAJ ([0-9a-f]{40})')
HAZIR = re.compile(r'MASAUSTU HAZIR ([0-9]{3,4})x([0-9]{3,4})')
KIRA = re.compile(r'DHCP 3 ip ([0-9.]{7,15}) dns [0-9.]{7,15}(?: ntp [0-9.]{7,15})?')
SANAL = 'G157 SANAL'
SABIT = {SANAL, EFI, PXE, DEVIR, KABUK, 'AG DURUM bagli', 'AG DURUM baglantisiz',
         'G157 I219', 'G157 DHCP YOK', 'G157 TCP YOK', 'G157 AG YOK', 'DHCP OK',
         'TCP dinle 9001', 'RAMDISK kok /ev salt okunur', 'RAMDISK bagli /mnt/agram yazilabilir'}


def ayikla(ham):
    # Yalnız ölçüm protokolü saklanır. Hata metni ve kabuk çıktısı serbest metindir.
    s = ham.removesuffix(b'\n').removesuffix(b'\r').decode('utf-8', 'replace')
    if (s.startswith('CPU ') and 'QEMU Virtual CPU' in s
            or s.startswith('ACPI_TABLO ') and s.endswith(' OEM BOCHS')):
        return SANAL
    if any(k in s for k in ('PANIK:', 'KERNEL PANIC', 'ISTISNA', 'İSTİSNA', 'EFI HATA')):
        return 'ACILIS HATASI'
    if s in SABIT or IMAJ.fullmatch(s) or HAZIR.fullmatch(s) or KIRA.fullmatch(s):
        return s
    if re.fullmatch(r'G157 (?:ONCE|SONRA) [0-9]{1,19} [0-9]{1,19}', s):
        return s
    if s.startswith('M120 '):
        if re.fullmatch(r'M120 [0-9]+ HATA .*', s):
            return 'M120 HATA'
        if re.fullmatch(r'M120 [0-9]{1,10} (?:MASAUSTU HAZIR [0-9]{3,4}x[0-9]{3,4}|'
                        r'[a-z0-9-]{1,20} [0-9a-f]{64}|(?:TUR|SON)(?: [0-9]{1,19}){5}) [0-9]{1,10}', s):
            return s
        return 'M120 BOZUK'
    if s.startswith(('G157 IMAJ', 'G157 ONCE', 'G157 SONRA', 'MASAUSTU HAZIR')):
        return 'BOZUK ISARET'
    return None


def tek(satirlar, desen):
    esler = [m for s in satirlar if (m := desen.fullmatch(s))]
    return esler[0] if len(esler) == 1 else None


def sirali(v, *adlar):
    return all(v.count(ad) == 1 for ad in adlar) and all(
        v.index(a) < v.index(b) for a, b in zip(adlar, adlar[1:]))


def acilis(v, beklenen):
    imaj = tek(v, IMAJ)
    if not imaj:
        return YOK, 'imaj bilinmiyor'
    if imaj[1] != beklenen:
        return KALDI, 'beklenen commit ile imaj farklı'
    if any(v.count(ad) > 1 for ad in (EFI, PXE, DEVIR, KABUK)) or 'ACILIS HATASI' in v:
        return KALDI, 'tekrar açılış veya çekirdek hatası'
    if 'BOZUK ISARET' in v or not sirali(v, EFI, DEVIR, imaj[0], KABUK):
        return YOK, 'tek açılış dizisi eksik veya bozuk'
    if PXE in v and not sirali(v, EFI, PXE, DEVIR):
        return KALDI, 'imza sırası yanlış'
    return GECTI, 'KABUK_HAZIR'


ONCE = re.compile(r'G157 ONCE ([0-9]{1,19}) ([0-9]{1,19})')
SONRA = re.compile(r'G157 SONRA ([0-9]{1,19}) ([0-9]{1,19})')


def yazma(v, turlar):
    once, sonra = tek(v, ONCE), tek(v, SONRA)
    for ornek in (once, sonra):
        if ornek and any(map(int, ornek.groups())):
            return KALDI, ornek[0]
    if not once or not sonra or not turlar:
        return YOK, 'C157-001, ilk veya son sayaç eksik'
    if not sirali(v, tek(v, IMAJ)[0], once[0], KABUK, turlar[-1], sonra[0]):
        return YOK, 'sayaç sırası yanlış'
    iletiler = [s for s in v if s.startswith('M120 ')]
    for i, s in enumerate(iletiler, 1):
        ham, _, toplam = s.encode().rpartition(b' ')
        if s.split()[1] != str(i) or masa120.saglama(ham) != toplam:
            return YOK, 'sayaç sağlaması yanlış'
    for s in turlar:
        if any(map(int, s.split()[4:6])):
            return KALDI, 'turda disk yazma isteği'
    if ([s.split()[2] for s in turlar] != ['TUR']*(len(turlar)-1)+['SON']
            or len(iletiler) != 1+len(turlar)*(len(masa120.ADIMLAR)+1)):
        return YOK, 'eksik tur veya sayaç dizisi'
    return GECTI, f'çekirdek girişinde iç/USB 0/0, {len(turlar)} tur ve sonda 0/0'


def ekran_karari(v, dakika, turlar):
    # Kâhin hem ürünün hazır satırını hem M120 sırasını ve sağlamalarını okur.
    hazir = tek(v, HAZIR)
    ilk = next((s for s in v if s.startswith('M120 ')), None)
    if 'M120 HATA' in v:
        return (KALDI, 'M120 konuk hatası'), (KALDI, 'oturum kesildi')
    if not hazir or not ilk or not sirali(v, KABUK, hazir[0], ilk):
        eksik = YOK, 'hazır satırı veya tur başlangıcı yok'
        return eksik, eksik
    kod, bilgi = masa120.karar(('\n'.join(v)+'\n').encode(), dakika)
    piksel = (GECTI, KALDI, YOK)[kod], bilgi
    if kod:
        return piksel, piksel
    if dakika < 480:
        return piksel, (YOK, '5 dk prova, 480 dk gerekli')

    # Tek bir uzun duraklama, 8 saat betikli kullanıcı yükü sayılamaz.
    zaman, heap, bos = zip(*(tuple(int(s.split()[i]) for i in (3, 6, 7)) for s in turlar))
    if any(b-a > 180000 for a, b in zip((0, *zaman), zaman)):
        return piksel, (YOK, '180 saniyeden uzun örnek aralığı')
    # Dalga 107 ile aynı yönde eğilim ve dört standart hata sınırı.
    for ad, deger, yon in (('heap', heap, 1), ('boş sayfa', bos, -1)):
        olcum = egilim(zaman, deger)
        if yon*olcum['egim'] > olcum['sinir']:
            return piksel, (KALDI, f'{ad} tüketimi artıyor')
    return piksel, (GECTI, bilgi)


def sonuc(v, ayar, olay):
    durum, bilgi = acilis(v, ayar['beklenen'])
    if durum != GECTI:
        r = dict.fromkeys(MADDELER, (YOK, bilgi))
        if durum == KALDI:
            r['H5.1' if PXE in v else 'H5.2'] = KALDI, bilgi
        return r
    r = dict.fromkeys(MADDELER, (YOK, 'kanıt eksik'))
    if PXE in v:
        r['H5.1'] = GECTI, 'imzalı PXE, kabuk hazır'
        r['H5.2'] = YOK, 'USB için ayrı açılış gerekli'
    elif ayar['fiziksel'] and SANAL not in v:
        usb = olay.get('usb', YOK)
        r['H5.2'] = (GECTI if usb == GECTI else YOK), f'yerel kabuk, USB seçimi {usb}'
    if ayar['fiziksel'] and SANAL not in v:
        giris = [olay.get(ad, YOK) for ad in ('klavye', 'fare')]
        durum = KALDI if KALDI in giris else YOK if YOK in giris else GECTI
        r['H5.9'] = durum, f'insan gözlemi, klavye {giris[0]}, fare {giris[1]}'
    hazir = tek(v, HAZIR)
    yol = 'PXE' if PXE in v else 'yerel'
    ekran = hazir[0] if hazir and sirali(v, KABUK, hazir[0]) else 'hazır satırı eksik'
    r['H5.3'] = YOK, f'{yol} {ekran}, iki yol birlikte gerekli'
    ram = next((s for s in v if s.startswith('RAMDISK ')), 'RAM diski görülmedi')
    r['H5.4'] = YOK, ram+', ayrılmış bölüme yazılmadı'
    turlar = [s for s in v if re.match(r'M120 [0-9]+ (TUR|SON) ', s)]
    r['H5.6'] = yazma(v, turlar)
    piksel, oturum = ekran_karari(v, ayar['dakika'], turlar)
    r['H6.1'] = r['H6.2'] = piksel
    r['H6.5'] = oturum
    kira = tek(v, KIRA)
    try:
        bagli = kira and int(IPv4Address(kira[1])) and sirali(v, KABUK, 'DHCP OK', kira[0], 'AG DURUM bagli')
    except ValueError:
        bagli = False
    if 'G157 I219' in v:
        if bagli and sirali(v, 'G157 I219', kira[0]):
            r['H5.7'] = GECTI, 'I219, DHCP 3, bağlı'
        elif 'G157 DHCP YOK' in v or 'AG DURUM baglantisiz' in v:
            r['H5.7'] = KALDI, 'I219 kira veya bağlantı hatası'
    elif bagli:
        r['H5.7'] = YOK, 'DHCP 3, bağlı, I219 doğrulanmadı'
    tcp = olay.get('tcp', YOK)
    r['H5.8'] = (KALDI if tcp == KALDI else YOK), f'TCP {tcp}, SSH ve Spark Gizli Hat ölçülmedi'
    return r
