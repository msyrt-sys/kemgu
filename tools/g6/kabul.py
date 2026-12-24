"""H5 kabul tablosu. Açılıştan önce seri hatta bağlanır."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from hashlib import sha256
from ipaddress import IPv4Address
import json
import os
from pathlib import Path
import re
import secrets
import socket
import sys
from threading import Event
from time import monotonic, sleep

from dayanim_ag import istemci
from dayanim_olcut import KISA, cozumle, denetle
from kapi_denetle import aciklamali_kurallar as kurallar
from masaustu_oyna import baglan, adimlar, oyna
from seri_kosucu import dosya_atomik_yaz

GECTI, KALDI, YOK = 'GEÇTİ', 'KALDI', 'ÖLÇÜLMEDİ'
OZEL = [(d, ad) for d, _, kapsam, ad in kurallar() if kapsam == 'yalniz_g6']
SATIR = ['Açılış', *(ad for _, ad in OZEL), 'RAM diski', 'DHCP', 'TCP',
         'Ad çözümleme ve saat', 'Türkçe klavye', 'Masaüstü', 'Dayanım', 'İç disk', 'USB bellek', 'KEMGU bölümü']


def gerekli(kosul, bilgi):
    if not kosul:
        raise ValueError(bilgi)


def komut(s, metin, beklenen=None):
    ham = s.komut(metin, sure=25)
    gerekli(b'HATA ' not in ham and b'PANIK:' not in ham, ham[-200:])
    if beklenen is not None:
        gerekli(ham.splitlines().count(beklenen) == 1, (metin, ham[-180:]))
    return ham


def ram(s):
    kod = secrets.token_hex(4)
    yol = '/mnt/agram/'+kod+'.tmp'
    komut(s, 'yaz '+yol+' '+kod)
    komut(s, 'cat '+yol, kod.encode())
    komut(s, 'sil '+yol)
    return yol+' yazıldı, geri okundu ve silindi'


def kira(s):
    komut(s, 'ag dhcp', b'DHCP OK')
    son = monotonic()+25
    while monotonic() < son:
        v = komut(s, 'ag durum')
        m = re.search(rb'^DHCP 3 ip ([0-9.]+) dns .*$', v, re.M)
        if m and b'AG DURUM bagli' in v.splitlines() and int(IPv4Address(m[1].decode())):
            return m[0].decode()
    raise ValueError(f'kira yok {v[-160:]!r}')


def aktar(adres, port):
    veri = secrets.token_bytes(1024)
    with socket.create_connection((adres, port), timeout=10) as c:
        c.sendall(veri)
        alinan = bytearray()
        son = monotonic()+12
        while len(alinan) < len(veri) and monotonic() < son:
            b = c.recv(len(veri)-len(alinan))
            if not b:
                break
            alinan.extend(b)
        gerekli(alinan == veri, 'yankı eksik veya bozuk')
        c.shutdown(socket.SHUT_WR)
        gerekli(not c.recv(1), 'fazladan TCP verisi')
    return f'{len(alinan)} bayt SHA256 {sha256(alinan).hexdigest()}'


def saat(s):
    m = re.search(rb'^AG SAAT ms (\d+)$', komut(s, 'ag saat'), re.M)
    gerekli(m, 'ağ saati yok')
    return int(m[1])


def ad_saat(s, a):
    once = saat(s)
    komut(s, 'ag dns temizle', b'DNS ONBELLEK BOS')
    komut(s, 'ag dns tcp '+str(a.dns), f'DNS TCP {a.dns}'.encode())
    komut(s, 'cozumle '+a.ad, str(a.yanit).encode())
    sonra = saat(s)
    gerekli(sonra > once, 'ağ saati ilerlemedi')
    return f'{a.ad} → {a.yanit}, {once} → {sonra} ms'


def klavye(s):
    harfler = 'ığüşöç'
    komut(s, 'dayanim klavye', ('TR-Q '+' '.join(str(ord(k)) for k in harfler)).encode())
    return 'TR-Q '+harfler


def masa(s):
    komut(s, 'masaustu ac')
    try:
        v = s.bekle(b'MASAUSTU HAZIR 1024x768\n', sure=45)
    except TimeoutError as hata:
        raise ValueError('masaüstü hazır satırı yok') from hata
    gerekli(b'HATA' not in v, v[-180:])
    beklenen = adimlar()[0][2]
    for emir in ('echo H6', 'ekran ozet'):
        veri = komut(s, emir)
        ozet = [b for b in veri.splitlines() if b.startswith(b'EKRAN OZET')]
        gerekli(ozet == beklenen and b'MASAUSTU HAZIR' not in veri, 'eksik veya yanlış bölge özeti')
    return 'MASAUSTU HAZIR 1024x768, 2 × 4 bölge'


def dayan(s, a):
    ornekler = []
    komut(s, 'dayanim 1', b'dayanim saniye 1')
    dur = Event()
    with ThreadPoolExecutor(1) as havuz:
        islem = havuz.submit(istemci, str(a.adres), a.port, dur)
        try:
            for i in range(KISA):
                if islem.done():
                    break
                ham = s.bekle(b'DAYANIM ', sure=15)+s.bekle(b'\n', sure=5)
                gerekli(b'PANIK' not in ham and b'KEMGU EFI' not in ham, 'yeniden açılış veya panik')
                ornekler.append(cozumle(ham[ham.index(b'DAYANIM '):]))
                if i % 8 == 0:
                    komut(s, 'echo kabul', b'kabul')
        finally:
            dur.set()
        try:
            adet = islem.result()
        except OSError as hata:
            raise ValueError(f'dayanım TCP {hata}') from hata
    komut(s, 'dayanim dur', b'dayanim durdu')
    gerekli(len(ornekler) == KISA and adet > 0, 'TCP işçisi erken durdu')
    return ornekler, denetle(ornekler)


def dayanim(s, a):
    if not a.uzun:
        return dayan(s, a)[1]
    for saat_no in range(1, a.uzun+1):
        bitis = monotonic()+3600
        ornekler = []
        while monotonic() < bitis:
            yeni, _ = dayan(s, a)
            ornekler.extend(yeni)
            with redirect_stdout(sys.stderr):
                oyna(s)
        bilgi = denetle(ornekler)
        print(f'SAAT {saat_no} {bilgi}', flush=True)
    return f'{saat_no} saat, {bilgi}'


def disk(s, no):
    veri = komut(s, 'dayanim disk')
    sayilar = re.findall(rb'^YAZMA ic usb (\d+) (\d+)$', veri, re.M)
    gerekli(len(sayilar) == 1, 'aygıt sayacı eksik')
    sayi = int(sayilar[0][no])
    gerekli(sayi == 0, f'{sayi} yazma')
    return 'konuk yazma isteği 0'


def bolum(s):
    v = komut(s, 'bolum durum')
    say = re.findall(rb'^BOLUM kabul (\d+) ret (\d+) son_bosaltma (-?\d+)$', v, re.M)
    gerekli(len(say) == 1, 'bölüm sayacı eksik')
    kabul, ret, son = map(int, say[0])
    if b'BOLUM YOK' in v.splitlines():
        gerekli(ret == kabul == 0, f'bölüm yok, kabul {kabul} ret {ret}')
        return None
    gerekli(re.search(rb'^BOLUM /diskler/\S+ [A-F0-9-]{36} bos \d+ dolu \d+$', v, re.M)
            and ret == 0 and son == kabul, 'bölüm kimliği veya boşaltma')
    return f'kabul {kabul} ret {ret} son {son}' if kabul else None


def tablo(satirlar, adlar=SATIR, *, cikti=None):
    metin = ['Ölçüt | Sonuç | Kanıt']
    for ad in adlar:
        durum, kanit = satirlar.get(ad, (YOK, 'tamamlanmadı'))
        metin.append(' | '.join((ad, durum, kanit)))
    durumlar = [satirlar.get(ad, (YOK,))[0] for ad in adlar]
    sonuc = KALDI if KALDI in durumlar else YOK if YOK in durumlar else GECTI
    metin.append(f'Genel | {sonuc} | {durumlar.count(YOK)} ölçülmedi')
    print('\n'.join(metin), file=cikti, flush=True)
    return {GECTI: 0, KALDI: 1, YOK: 2}[sonuc]


def arm_prova(s, acilis_verisi, port, dns, ad, yanit):
    """Virt kabuğunun ortak satırları. GOP ve G6 aygıtları burada ölçülmez."""
    def baslat():
        satirlar = acilis_verisi.splitlines()
        for im in (b'[1] BOOT OK', b'ARM FAT BAGLI 2', b'ACILIS_ASAMA KABUK'):
            gerekli(satirlar.count(im) == 1, im)
        gerekli(b'HATA' not in acilis_verisi and acilis_verisi.endswith(b'kemgu> '), 'ARM istemi')
        return 'BOOT OK, iki FAT bölümü, kemgu>'

    def dhcp():
        komut(s, 'ag dhcp istemci', b'DHCP IP 10.0.2.15')
        kayit = komut(s, 'ag durum')
        gerekli(re.fullmatch(rb'DHCP 3 ip 10\.0\.2\.15 dns [0-9.]+', kayit.strip()), kayit)
        return kayit.decode().strip()

    def tcp():
        komut(s, 'ag tcp dinle', b'TCP dinle 9001')
        return aktar('127.0.0.1', port)

    def dns_saati():
        # ARM'da ag saat yok. Süreyi ağ saatinden düşen TTL ile ölç.
        komut(s, 'ag dns temizle', b'DNS ONBELLEK BOS')
        komut(s, 'ag dns tcp '+dns, f'DNS TCP {dns}'.encode())
        komut(s, 'cozumle '+ad, f'DNS {yanit}'.encode())
        ilk = komut(s, 'ag dns').strip()
        gerekli(ilk in [f'DNS ONBELLEK {yanit} {n}'.encode() for n in (1, 2, 3)], ilk)
        son = monotonic()+10
        while monotonic() < son:
            sleep(.1)
            if komut(s, 'ag dns').strip() == b'DNS ONBELLEK BOS':
                return f'{ad} → {yanit}, {ilk.decode()} → BOS'
        raise ValueError('DNS kaydının süresi dolmadı')

    deneyler = {'Açılış': baslat, 'RAM diski': lambda: ram(s), 'DHCP': dhcp,
                'TCP': tcp, 'Ad çözümleme ve saat': dns_saati}
    sonuc = {}
    for isim, dene in deneyler.items():
        try:
            sonuc[isim] = GECTI, dene()
        except (ValueError, OSError, EOFError) as hata:
            sonuc[isim] = KALDI, str(hata)
            break
    return tablo(sonuc, deneyler)


def acilis(s, a, sonuc):
    try:
        v = s.bekle(sure=150)
    except TimeoutError as hata:
        raise ValueError('KABUK_HAZIR yok') from hata
    satirlar = v.decode(errors='replace').splitlines()
    gerekli(v.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in v,
            'tek imzalı açılış bekleniyor')
    for desen, tur, kapsam, ad in kurallar():
        es = next((t for t in satirlar if desen.search(t)), None)
        if kapsam == 'yalniz_g6':
            sonuc[ad] = (YOK, 'QEMU') if a.qemu else (
                (GECTI, es) if es else (KALDI, 'açılış satırı yok'))
        elif ad == 'PXE RAM diski yazılabilir':
            if not es:
                sonuc['RAM diski'] = (KALDI, 'RAM diski yazılabilir bağlanmadı')
        elif tur == 'yasak':
            gerekli(not es, es)
        else:
            gerekli(es, ad+' eksik')
    gerekli('GOP 1024 768 4096 1' in satirlar, 'GOP düzeni yanlış')
    return 'KABUK_HAZIR, NVME YOL, AHCI port 0, GOP'


def kos(s, a, *, cikti=None):
    kimlik = [str(a.adres), a.port, str(a.dns), a.dns_port, a.ad,
              str(a.yanit), a.qemu, a.uzun]
    sonuc = {}
    oturum = secrets.token_hex(8)
    if not a.surdur and a.durum.exists():
        raise ValueError('durum dosyası var, --surdur veya yeni bir yol gerekli')
    if a.surdur:
        once = json.loads(a.durum.read_text(encoding='utf-8'))
        gerekli(once['kimlik'] == kimlik, 'kabul parametreleri farklı')
        sonuc = once['sonuc']
        gerekli(isinstance(sonuc, dict) and set(sonuc).issubset(SATIR) and
                all(isinstance(v, list) and len(v) == 2 and v[0] in (GECTI, KALDI, YOK)
                    and isinstance(v[1], str) for v in sonuc.values()), 'bozuk durum')
        if sonuc.get('Açılış', [None])[0] == KALDI:
            return tablo(sonuc, cikti=cikti)
        if 'Açılış' in sonuc and len(sonuc) < len(SATIR):
            oturum = once['oturum']
            gerekli(re.fullmatch('[0-9a-f]{16}', oturum), 'oturum damgası bozuk')
            # Yeniden açılan konukta önceki aygıt ve bellek sayaçları geçersizdir.
            komut(s, 'echo $KABUL78', oturum.encode())

    def sakla():
        veri = json.dumps(dict(kimlik=kimlik, oturum=oturum, sonuc=sonuc), ensure_ascii=False)
        dosya_atomik_yaz(a.durum, veri.encode())

    def baslat():
        kanit = acilis(s, a, sonuc)
        komut(s, 'ayarla KABUL78='+oturum)
        return kanit

    def tcp():
        komut(s, 'ag tcp dinle', b'TCP dinle 9001')
        try:
            return aktar(str(a.adres), a.port)
        except OSError as hata:
            raise ValueError(f'TCP {hata}') from hata

    adimlar78 = [
        ('Açılış', baslat),
        ('RAM diski', lambda: ram(s)),
        ('DHCP', lambda: kira(s)),
        ('TCP', tcp),
        ('Ad çözümleme ve saat', lambda: ad_saat(s, a)),
        ('Türkçe klavye', lambda: klavye(s)),
        ('Masaüstü', lambda: masa(s)),
        ('Dayanım', lambda: dayanim(s, a)),
        ('İç disk', lambda: disk(s, 0)),
        ('USB bellek', lambda: disk(s, 1)),
        ('KEMGU bölümü', lambda: bolum(s)),
    ]
    for ad, dene in adimlar78:
        if ad in sonuc:
            continue
        try:
            kanit = dene()
            sonuc[ad] = (YOK, 'yazma ölçülmedi') if kanit is None and ad == 'KEMGU bölümü' else (GECTI, kanit)
        except (EOFError, OSError) as hata:
            print(f'{ad} bağlantı kesildi, --surdur ile sürdürün. {hata}', file=sys.stderr)
            sakla()
            tablo(sonuc, cikti=cikti)
            return 3
        except ValueError as hata:
            sonuc[ad] = KALDI, str(hata)
        sakla()
        # İmzalı açılışı doğrulamadan hiçbir kabuk komutu gönderme.
        if ad == 'Açılış' and sonuc[ad][0] == KALDI:
            break
    return tablo(sonuc, cikti=cikti)


def parametre(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baglanti', required=True, help='seri yol veya unix:/soket')
    p.add_argument('--adres', required=True, type=IPv4Address, help='TCP yankı hedefine giden adres')
    p.add_argument('--port', required=True, type=int, help='9001 hizmetine giden port')
    p.add_argument('--dns', required=True, type=IPv4Address)
    p.add_argument('--dns-port', required=True, type=int, choices=[53])
    p.add_argument('--ad', required=True)
    p.add_argument('--yanit', required=True, type=IPv4Address)
    p.add_argument('--durum', required=True, type=Path)
    p.add_argument('--surdur', action='store_true')
    p.add_argument('--uzun', type=int)
    p.add_argument('--qemu', action='store_true')
    a = p.parse_args(argv)
    if not 1 <= a.port <= 65535 or (a.uzun is not None and a.uzun <= 0):
        p.error('port veya saat geçersiz')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]{0,252}', a.ad):
        p.error('DNS adı geçersiz')
    if not a.baglanti or not a.durum.parent.is_dir():
        p.error('bağlantı yolu ve var olan durum dizini gerekli')
    if a.qemu and str(a.adres) != '127.0.0.1':
        p.error('prova yalnız 127.0.0.1 üzerinde')
    return a


def tam_hd(s, gozle=None):
    from masa_tam import GOP, HAZIR, adimlar, denetle as bolge_denetle

    acilis = s.bekle(sure=150)
    gerekli(acilis.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in acilis
            and GOP in acilis.splitlines(), 'Tek imzalı 1920x1080 açılışı gerekli')
    komut(s, 'kopyala /mnt/agram/KEMGU/RESIM.PNG /ram/resim.png')
    komut(s, 'cd /ram')
    komut(s, 'masaustu ac')
    s.bekle(HAZIR+b'\n', sure=45)
    ilk = komut(s, 'masa kayit ac', b'MASA KAYIT ACIK')
    try:
        for adim in adimlar():
            ad, _, _, _, olaylar = adim
            for olay in olaylar:
                komut(s, 'masa '+olay, b'MASA KUYRUK')
                gerekli(b'HATA' not in s.bekle(b'MASA ISLENDI\n', sure=30), olay)
            v = komut(s, 'ekran ozet')
            gelen = [t for t in v.splitlines() if t.startswith(b'EKRAN OZET')]
            bolge_denetle(adim, gelen)
            if not olaylar:
                gerekli(gelen == [t for t in ilk.splitlines() if t.startswith(b'EKRAN OZET')],
                        'İlk kare farklı')
            if gozle:
                gozle(adim, gelen)
            print(ad, 'OK', flush=True)
    finally:
        komut(s, 'masa kayit kapat', b'MASA KAYIT KAPALI')
    print('H6 1920x1080 aç/taşı/kapat OK', flush=True)


def main():
    if '--tam-hd' in sys.argv[1:]:
        p = argparse.ArgumentParser(description='Yalnız H6, imzalı açılıştan önce bağlan')
        p.add_argument('--tam-hd', action='store_true')
        p.add_argument('--baglanti', required=True)
        p.add_argument('--gunluk', type=Path, required=True)
        a = p.parse_args()
        try:
            with a.gunluk.open('x', encoding='utf-8') as log, baglan(a.baglanti, log) as s:
                tam_hd(s)
        except (ValueError, EOFError, OSError) as hata:
            p.exit(3, f'{hata}\n')
        return 0
    a = parametre()
    try:
        with open(os.devnull, 'w') as log, baglan(a.baglanti, log) as s:
            return kos(s, a)
    except (ValueError, EOFError, OSError, KeyError) as hata:
        print(hata, file=sys.stderr)
        return 3


if __name__ == '__main__':
    sys.exit(main())
