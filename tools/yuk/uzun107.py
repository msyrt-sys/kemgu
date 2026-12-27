"""H5 kabul sürücüsü. Açık seri kabuk ve yönlendirilmiş HTTP dışında gözlemci gerekmez."""
import argparse
import json
from pathlib import Path
import re
import socket
import sys
from time import monotonic, sleep

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK/'tools/g6'))
sys.path.insert(0, str(KOK/'tools'))
from yuk.kabul_turu import alan, komut, dogrula
from yuk.kabul_egilim import egilim
from yuk.seri108 import baglan, Kopma

DOSYA = 'h107.txt'
ICERIK = 'kemgu107'
CEVAP = (b'HTTP/1.1 200 OK\r\nContent-Length: 8\r\nContent-Type: text/plain\r\n'
         b'Vary: Accept-Encoding\r\nAccept-Ranges: bytes\r\nConnection: close\r\n\r\nkemgu107')
YON = {'heap': 1, 'cerceve': -1, 'fd': 1, 'soket': 1}


def istek(adres):
    with socket.create_connection(adres, timeout=10) as c:
        c.sendall(f'GET /{DOSYA} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n'.encode())
        veri = bytearray()
        son = monotonic()+15
        while len(veri) <= len(CEVAP):
            if monotonic() >= son:
                raise TimeoutError('HTTP tamamlanmadı')
            parca = c.recv(4096)
            if not parca:
                break
            veri.extend(parca)
        if veri != CEVAP:
            raise ValueError(f'HTTP bayt farkı {veri[:256]!r}')


def baslat(s, satir='sunucu http /ram &'):
    komut(s, f'yaz /ram/{DOSYA} {ICERIK}')
    veri = komut(s, satir)
    pid = re.search(rb'^pid=(\d+)$', veri, re.M)
    if not pid:
        raise ValueError(f'Süreç açılmadı {veri[-160:]!r}')
    if b'HTTP dinliyor 8080\n' not in veri:
        dogrula(s.bekle(b'HTTP dinliyor 8080\n', sure=15))
    return int(pid[1])


def durdur(s, pid):
    komut(s, f'oldur -SONLANDIR {pid}')
    komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')
    komut(s, 'sil /ram/'+DOSYA)


def yuk(s, tur):
    v = komut(s, f'merhaba tur{tur}', f'\ntur{tur}\n'.encode())
    if not re.search(rb'\[merhaba\.elf pid=\d+ cikis=2\]', v, re.I):
        raise ValueError(f'Çocuk sonlanmadı {v[-140:]!r}')
    komut(s, f'yaz /ram/is107.txt tur{tur}')
    komut(s, 'cat /ram/is107.txt', f'\ntur{tur}\n'.encode())
    komut(s, 'sil /ram/is107.txt')
    komut(s, 'calistir /ev/bin/a.ks', b'\noturum105\n')


def olc(s, pid):
    # Son FIN işlenene kadar geçici istemci FD'sini kalıcı sanma.
    son = monotonic()+10
    while True:
        v = komut(s, 'sistem durum')
        heap, tur, ms, bos, fd, soket = alan(v, rb'^CANLI heap tur (\d+) (\d+)\nCALISMA ms (\d+)\n'
                                       rb'SAYFA bos kullanilan tepe (\d+) \d+ \d+\n'
                                       rb'KAYNAK surec fd soket 1 (\d+) (\d+)$')
        if fd == soket == 1:
            break
        if monotonic() >= son:
            raise ValueError(f'Dinleyici dışında açık kaynak {fd} {soket}')
    ps = komut(s, 'ps')
    if not re.search(fr'^{pid} \S+ sunucu\.elf '.encode(), ps, re.M | re.I):
        raise ValueError(f'Hizmet kesildi {ps[-180:]!r}')
    if not 0 < tur < min(heap, 1024*1024):
        raise ValueError(f'Geçici bölge kapasitesi {tur}')
    return dict(heap=heap-tur, ham=heap, gecici=tur, ms=ms, cerceve=bos, fd=fd, soket=soket)


def karar(kayit, dakika):
    if dakika < 3 or len(kayit) != dakika:
        raise ValueError('Eksik kabul kaydı')
    for i, r in enumerate(kayit, 1):
        if r['tur'] != i or not 0 <= r['sn']-i*60 < 60 or (i > 1 and r['ms'] <= kayit[i-2]['ms']):
            raise ValueError('Kesinti veya konuk yeniden başladı')
    xs = [r['tur'] for r in kayit]
    sonuc = {ad: egilim(xs, [r[ad] for r in kayit]) for ad in YON}
    sorun = [ad for ad, yon in YON.items() if yon*sonuc[ad]['egim'] > sonuc[ad]['sinir']]
    return dict(durum='KIRMIZI' if sorun else 'YEŞİL', dakika=dakika, sorun=sorun, egilim=sonuc)


def tekrar(islem):
    for _ in range(3):
        try:
            return islem()
        except Kopma:
            continue
    raise ConnectionError('Seri bağlantı kararsız')


def sunucular(s):
    ps = komut(s, 'ps')
    return [int(pid) for pid in re.findall(rb'^(\d+) \S+ SUNUCU\.ELF ', ps, re.M | re.I)]


def hizmet_ac(s):
    # Yanıtı yitmiş başlatmayı tekrarlamadan önce yeni PID'yi ara.
    if tekrar(lambda: sunucular(s)):
        raise ValueError('Kabulden önce çalışan sunucu var')

    def ac():
        pidler = sunucular(s)
        if not pidler:
            return baslat(s)
        pid, = pidler
        olc(s, pid)
        return pid
    return tekrar(ac)


def hizmet_kapat(s, pid):
    def kapat():
        if pid in sunucular(s):
            komut(s, f'oldur -SONLANDIR {pid}')
        komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')
        if DOSYA.upper().encode() in komut(s, 'ls /ram').upper():
            komut(s, 'sil /ram/'+DOSYA)
    tekrar(kapat)


def kos(s, adres, dakika):
    pid = hizmet_ac(s)
    try:
        # İlk ELF yükleme ve kabuk geçmişinin sabit maliyeti örneklerin dışında.
        for tur in (-1, 0):
            tekrar(lambda: yuk(s, tur))
            tekrar(lambda: olc(s, pid))
        bas = monotonic()
        kayit = []
        for tur in range(1, dakika+1):
            sleep(max(0, bas+60*tur-monotonic()))
            istek(adres)
            if tur % 10 == 0:
                tekrar(lambda: yuk(s, tur))
            r = tekrar(lambda: olc(s, pid))
            r.update(tur=tur, sn=monotonic()-bas, pid=pid, kopma=getattr(s, 'kopma', 0))
            print(json.dumps(r), flush=True)
            if r['sn'] >= 60*(tur+1) or (kayit and r['ms'] <= kayit[-1]['ms']):
                raise ValueError('Dakika kaçtı veya konuk saati geri döndü')
            kayit.append(r)
        deger = karar(kayit, dakika)
        print(json.dumps(deger, ensure_ascii=False), flush=True)
        if deger['sorun']:
            raise ValueError('Kaynak eğimi '+str(deger['sorun']))
        return kayit
    finally:
        hizmet_kapat(s, pid)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seri', default='unix:build/seri.sock')
    p.add_argument('--konak', default='127.0.0.1')
    p.add_argument('--port', type=int, default=8080)
    p.add_argument('--dakika', type=int, default=1440)
    p.add_argument('--gunluk', type=Path, required=True)
    a = p.parse_args()
    if a.dakika < 3:
        p.error('En az üç dakika gerekli')
    try:
        with a.gunluk.open('x', encoding='utf-8') as log, baglan(a.seri, log) as seri:
            kos(seri, (a.konak, a.port), a.dakika)
    except (OSError, ValueError, RuntimeError) as hata:
        p.exit(1, f'KIRMIZI {hata}\n')
