"""Yalnız gözlemleri yorumla. Duvar saati, ağ ve git bu karara girmez."""
from ipaddress import IPv4Address
import re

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
SABIT = {EFI, PXE, DEVIR, KABUK, 'AG DURUM bagli', 'AG DURUM baglantisiz',
         'G157 I219', 'G157 DHCP YOK', 'G157 TCP YOK', 'G157 AG YOK', 'DHCP OK',
         'TCP dinle 9001', 'RAMDISK kok /ev salt okunur', 'RAMDISK bagli /mnt/agram yazilabilir'}


def ayikla(ham):
    # Yalnız ölçüm protokolü saklanır. Hata metni ve kabuk çıktısı serbest metindir.
    s = ham.removesuffix(b'\n').removesuffix(b'\r').decode('ascii', 'replace')
    if any(k in s for k in ('PANIK:', 'KERNEL PANIC', 'ISTISNA', 'EFI HATA')):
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


def sonuc(v, ayar, olay):
    durum, bilgi = acilis(v, ayar['beklenen'])
    if durum != GECTI:
        return dict.fromkeys(MADDELER, (durum, bilgi))
    r = dict.fromkeys(MADDELER, (YOK, 'kanıt eksik'))
    if PXE in v:
        r['H5.1'] = GECTI, 'imzalı PXE, kabuk hazır'
        r['H5.2'] = YOK, 'USB için ayrı açılış gerekli'
    elif ayar['fiziksel']:
        usb = olay.get('usb', YOK)
        r['H5.2'] = (GECTI if usb == GECTI else YOK), f'yerel kabuk, USB seçimi {usb}'
    if ayar['fiziksel']:
        giris = [olay.get(ad, YOK) for ad in ('klavye', 'fare')]
        durum = KALDI if KALDI in giris else YOK if YOK in giris else GECTI
        r['H5.9'] = durum, f'insan gözlemi, klavye {giris[0]}, fare {giris[1]}'
    hazir = tek(v, HAZIR)
    yol = 'PXE' if PXE in v else 'yerel'
    ekran = hazir[0] if hazir and sirali(v, KABUK, hazir[0]) else 'hazır satırı eksik'
    r['H5.3'] = YOK, f'{yol} {ekran}, iki yol birlikte gerekli'
    ram = next((s for s in v if s.startswith('RAMDISK ')), 'RAM diski görülmedi')
    r['H5.4'] = YOK, ram+', ayrılmış bölüme yazılmadı'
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
