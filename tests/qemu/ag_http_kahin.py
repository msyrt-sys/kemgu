"""Konuk HTTP istemcisi ve sunucusu için bağımsız HTTP/1.1 ve FAT32 ölçümü."""
import hashlib
import gzip
import os
import re
import socket
import struct
import http.client
import subprocess
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from contextlib import contextmanager, closing

from ag_arac_kahin import komut
from bekle import BeklemeAsimi, bekle
from pcap_oku import pcap_kayitlari
from uefi_kabuk_kahin import keys
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, wait_for
from surec_imaj import GUNLUK, imajlar
from surec_kahin import SurecConsole

BUYUK = bytes((i * 43 + i // 197) & 255 for i in range(65536)) * 128
KUCUK = bytes(range(255, -1, -1)) * 7 + b'HTTP dosya sonu'
STANDART = BUYUK[:1048576+713]
GZIP_VERI = KUCUK * 47
GZIP_GOVDE = gzip.compress(GZIP_VERI, mtime=0)
ARALIK_VERI = BUYUK[:57317]
YARIM = ARALIK_VERI[:20493]
ARALIK_DOSYALARI = {ad: YARIM for ad in ('devam.bin', 'eksik.bin', 'yanlis.bin', 'tam.bin')}


class HttpKonsol(SurecConsole):
    def input(self, text):
        tr = {':': ('slash', True), '-': ('equal', False), '&': ('6', True)}
        for char in text + '\n':
            ad, shift = tr.get(char, keys(char))
            self.vurus(ad,'shift' if shift else None)


@contextmanager
def http_es(geciken=None, *, gzip_govde=GZIP_GOVDE):
    if geciken is None:
        geciken={}
    kayit = []
    class Es(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *args):
            pass

        def do_GET(self):
            kayit.append((self.path, self.client_address[1], self.headers['Host']))
            if self.path.startswith('/devam'):
                assert self.headers.get('Accept-Encoding') == 'identity', self.headers
                istek = re.fullmatch(r'bytes=(\d+)-', self.headers.get('Range', ''))
                assert istek, self.headers
                bas = int(istek[1])
                if bas == len(ARALIK_VERI):
                    self.send_response(416)
                    self.send_header('Content-Range', f'bytes */{len(ARALIK_VERI)}')
                    self.send_header('Content-Length', '0')
                    self.end_headers()
                    return
                assert bas == len(YARIM), (bas, self.path)
                self.send_response(206)
                ofset = bas + int(self.path == '/devam-yanlis')
                self.send_header('Content-Range', f'bytes {ofset}-{len(ARALIK_VERI)-1}/{len(ARALIK_VERI)}')
                self.send_header('Content-Length', str(len(ARALIK_VERI)-ofset))
                self.end_headers()
                son = bas + 7 if self.path == '/devam-eksik' else len(ARALIK_VERI)
                self.wfile.write(ARALIK_VERI[ofset:son])
                if self.path == '/devam-eksik':
                    self.close_connection = True
            elif self.path in ('/gzip', '/gzip-parca', '/gzip-bozuk', '/gzip-diger'):
                if self.headers.get('Accept-Encoding') != 'gzip':
                    self.send_error(406)
                    return
                veri = gzip_govde
                if self.path == '/gzip-bozuk':
                    veri = veri[:-8] + bytes([veri[-8] ^ 1]) + veri[-7:]
                parcali = self.path == '/gzip-parca'
                self.send_response(200)
                self.send_header('Content-Encoding', 'br' if self.path == '/gzip-diger' else 'GZip')
                if parcali:
                    self.send_header('Transfer-Encoding', 'chunked')
                else:
                    self.send_header('Content-Length', str(len(veri)))
                self.end_headers()
                if parcali:
                    for i in range(0, len(veri), 37):
                        b = veri[i:i+37]
                        self.wfile.write(f'{len(b):x}\r\n'.encode() + b + b'\r\n')
                    self.wfile.write(b'0\r\nX-Son: evet\r\n\r\n')
                else:
                    self.wfile.write(veri)
            elif self.path.startswith('/tam') and self.path[4:].isdigit() and int(self.path[4:])<5:
                self.send_response(302)
                self.send_header('Location',f'/tam{int(self.path[4:])+1}')
                self.send_header('Content-Length','0')
                self.end_headers()
            elif self.path in geciken:
                if self.path=='/govde-bekle':
                    self.send_response(200)
                    self.send_header('Content-Length','4096')
                    self.end_headers()
                    self.wfile.write(b'tamamlanmamis')
                    self.wfile.flush()
                geciken[self.path].wait(60)
                self.close_connection=True
            elif self.path.startswith('/yon') and self.path[4:].isdigit():
                no=int(self.path[4:])
                self.send_response(302)
                self.send_header('Location',f'/yon{no+1}' if no<6 else '/son')
                self.send_header('Content-Length','0')
                self.end_headers()
            elif self.path=='/orta':
                veri=BUYUK[:73793]
                self.send_response(200)
                self.send_header('Content-Length',str(len(veri)))
                self.end_headers()
                self.wfile.write(veri)
            elif self.path=='/eksik':
                self.send_response(200)
                self.send_header('Content-Length','100')
                self.send_header('Connection','close')
                self.end_headers()
                self.wfile.write(b'eksik')
                self.close_connection=True
            elif self.path in ('/bir', '/iki'):
                self.send_response(301 if self.path=='/bir' else 307)
                self.send_header('Location','iki' if self.path=='/bir' else '/buyuk')
                self.send_header('Content-Length','0')
                self.end_headers()
            elif self.path=='/buyuk':
                self.send_response(200)
                self.send_header('Transfer-Encoding','chunked')
                self.end_headers()
                for i in range(0,len(BUYUK),49157):
                    b=BUYUK[i:i+49157]
                    self.wfile.write(f'{len(b):x};alan=evet\r\n'.encode()+b+b'\r\n')
                self.wfile.write(b'0\r\nX-Son: evet\r\n\r\n')
            else:
                self.send_response(200)
                self.send_header('Content-Length',str(len(KUCUK)))
                self.end_headers()
                self.wfile.write(KUCUK)
    with ThreadingHTTPServer(('127.0.0.1',0), Es) as sunucu:
        t=threading.Thread(target=sunucu.serve_forever,daemon=True); t.start()
        try:
            yield sunucu.server_port,kayit
        finally:
            for olay in geciken.values():
                olay.set()
            sunucu.shutdown(); t.join()


@contextmanager
def python_http(w):
    kok=w/'python-http'
    kok.mkdir(exist_ok=True)
    (kok/'standart.bin').write_bytes(STANDART)
    gunluk=w/'python-http.log'
    with gunluk.open('wb') as cikti:
        args=[sys.executable,'-u','-m','http.server','--bind','127.0.0.1','--protocol','HTTP/1.1',
              '--directory',str(kok),'0']
        with subprocess.Popen(args,stdout=cikti,stderr=subprocess.STDOUT) as surec:
            try:
                m=bekle('Python HTTP bağlama noktası',
                        lambda:re.search(rb'Serving HTTP on 127\.0\.0\.1 port (\d+)',gunluk.read_bytes()),
                        sure=10,surec=surec)
                yield int(m[1])
            finally:
                surec.terminate()
                try:
                    surec.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    surec.kill()
                    surec.wait(timeout=5)


def tcp_kapanis_tani(c, pcap):
    """Süre aşımı anındaki konuk sayaçlarını ve etkin yuva durumlarını ölç."""
    c.q.call('stop')
    try:
        tcp_durum_oku(c, pcap)
    finally:
        c.q.call('cont')


def tcp_durum_oku(c, pcap):
    def say32(ad, *, isaretli=False):
        return int.from_bytes(c.mem(c.symbols[ad], 4), 'little', signed=isaretli)

    sys_durum = c.q.call('human-monitor-command', {'command-line': 'info registers'})
    bayrak = re.search(r'\bRFL=([0-9a-f]+)', sys_durum, re.I)
    cpu_konumu = re.search(r'\bRIP=([0-9a-f]+)', sys_durum, re.I)
    konum = int(cpu_konumu[1], 16) if cpu_konumu else 0
    kaynak = max((ad for ad, adres in c.symbols.items() if 0 < adres <= konum),
                 key=c.symbols.get, default='bilinmiyor')
    print('HTTP kapanış CPU', kaynak, 'işlev içi bayt', konum - c.symbols.get(kaynak, konum),
          'HLT', 'HLT=1' in sys_durum,
          'kesmeler', bool(bayrak and int(bayrak[1], 16) & 512), flush=True)
    lapic = c.q.call('human-monitor-command', {'command-line': 'info lapic'})
    for satir in lapic.splitlines():
        if satir.split() and satir.split()[0] in ('ISR', 'IRR', 'LVTT'):
            print('HTTP LAPIC', satir.strip(), flush=True)
    ps2_irq = c.mem(c.symbols['ps2_irq_acik'], 1)[0]
    print('HTTP giriş USB klavye', say32('kl_hid_indeksi', isaretli=True),
          'PS/2 kesme', ps2_irq, flush=True)
    for ad in ('kap_lapic_tik', 'bm_cevrim_us', 'ag_rx_sayi', 'ag_tx_sayi', 'ag_rx_bildirim',
               'ag_tx_bildirim', 'ag_atilan', 'ag_tcp_bitti', 'ag_tcp_rst', 'ag_tcp_tekrar'):
        print('HTTP kapanış sayacı', ad, c.sayi(ad), flush=True)
    print('HTTP ARP bekleyen paket', say32('ag_bekleyen'), flush=True)
    vektor = say32('ag_vektor', isaretli=True)
    tablo = c.sayi('kesme_tablo')
    if tablo and 66 <= vektor < 80:
        kesmeler, = struct.unpack('<Q', c.mem(tablo + vektor * 32 + 8, 8))
        print('HTTP ağ kesmesi vektör', vektor, 'sayaç', kesmeler, flush=True)
    else:
        print('HTTP ağ kesmesi yoklama vektör', vektor, flush=True)
    dma, bar = c.sayi('ag_dma'), c.sayi('ag_bar')
    if say32('ag_model') == 1 and dma and bar:
        # E1000 32 × 16 baytlık legacy RX halkası, RDH/RDT ve konuk imleci.
        rx = c.mem(dma, 32 * 16)
        bas, _, kuyruk = struct.unpack('<III', c.mem(bar + 0x2810, 12))
        dolu = [(i, boy, durum, hata) for i, (boy, durum, hata) in
                enumerate(struct.iter_unpack('<8xH2xBB2x', rx)) if durum & 1]
        print('HTTP RX halka imleç', say32('ag_rx'), 'RDH', bas, 'RDT', kuyruk,
              'tamamlanan (indeks, boy, durum, hata)', dolu, flush=True)
        bas, _, kuyruk = struct.unpack('<III', c.mem(bar + 0x3810, 12))
        print('HTTP TX halka imleç', say32('ag_tx'), 'TDH', bas, 'TDT', kuyruk,
              'yayımlanmayan', say32('ag_tx_bekleyen'), flush=True)
    temel, ek = c.sayi('ag_tcp_alan'), c.sayi('ag_tcp_ek_alan')
    # LLVM yuva sayısı sabitlerini tek bitlik bayrağa indirgeyebiliyor.
    # Ek tablo varsa 24 ek yuva ayrılmıştır, ana tablo her zaman sekiz yuvadır.
    yuva_sayisi = 32 if ek else 8
    print('HTTP kapanış havuz yuvası', yuva_sayisi, 'etkin', say32('ag_tcp_etkin'), flush=True)
    assert temel, 'TCP havuzu bulunamadı'
    etkin = set()
    for i in range(yuva_sayisi):
        yuva = temel + i*1052672 if i < 8 else ek + (i-8)*1052672
        uyg = int.from_bytes(c.mem(yuva+576, 4), 'little')
        if uyg:
            # TcpBag ön eki, C ve self LLVM düzeninde aynı alanlara sahiptir.
            ham = c.mem(yuva, 264)
            durum, port, es, una, sonraki, beklenen, pencere, rx, tx, ucus = struct.unpack_from(
                '<i20xiiQQQi24xi4xii', ham)
            ack_ms, alarm = struct.unpack_from('<Q64xQ', ham, 184)
            etkin.add((port, es))
            print('HTTP kapanış yuvası', i, 'uygulama', uyg, 'durum', durum,
                  'port', port, 'eş', es, 'una', una, 'sonraki', sonraki,
                  'beklenen', beklenen, 'eş penceresi', pencere,
                  'RX bayt', rx, 'TX bayt', tx, 'onay bekleyen', ucus,
                  'gecikmeli ACK ms', ack_ms, 'RTO sonu ms', alarm, flush=True)

    # Konuk değişkenleriyle aynı akışın kablo üzerindeki son sıra/onaylarını eşleştir.
    tel = {}
    mac = c.sayi('ag_mac').to_bytes(6, 'little')
    with pcap.open('rb') as f:
        for paket in pcap_kayitlari(f):
            if paket.protokol != 6:
                continue
            giden = paket.kaynak == mac
            portlar = (paket.kaynak_port, paket.hedef_port)
            if not giden:
                portlar = portlar[::-1]
            if portlar in etkin:
                tel[portlar, giden] = (paket.sira, paket.onay, paket.bayrak)
    for (portlar, giden), (sira, onay, bayrak) in sorted(tel.items()):
        print('HTTP TCP tel', portlar, 'giden' if giden else 'gelen', 'sıra', sira,
              'onay', onay, 'bayrak', bayrak, flush=True)


def kos(w):
    from surec_elf import derle

    progs={'indir.elf':(w/'indir.elf').read_bytes(), **ARALIK_DOSYALARI}
    for ad in ('guven', 'tls'):
        elf = w / f'{ad}.elf'
        derle(os.environ.get('SUREC_KAHIN_DERLEYICI', 'build/kemgu'), Path(f'test/kullanici/{ad}.kem'), elf)
        progs[elf.name] = elf.read_bytes()
    usb,nvme,sata=imajlar(w,progs)
    pcap=w/'http-istemci.pcap'
    net=('-netdev','user,id=n0','-device','e1000,netdev=n0',
         '-object',f'filter-dump,id=f0,netdev=n0,file={pcap}')
    geciken={yol:threading.Event() for yol in ('/baslik-bekle','/govde-bekle')}
    with http_es(geciken) as (port,kayit), python_http(w) as standart_port, boot(
            w,usb[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
        c=HttpKonsol(w,q,p,seri)
        once=c.heap(),c.bos_cerceve()
        wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
        komut(c,'bagla --yazilabilir usb0p2')
        komut(c,'cd /diskler/usb0p2/bin')
        assert 'Güven deposu CA sayısı 0'.encode() in komut(c, 'guven listele')
        assert b'tls dene <ana_makine[:port]>' in komut(c, 'tls')
        url=f'http://10.0.2.2:{port}'
        s=komut(c,f'indir {url}/bir buyuk.bin {url}/son kisa.bin',120)
        assert f'indir tamam {len(BUYUK)}\n'.encode() in s and f'indir tamam {len(KUCUK)}\n'.encode() in s,s
        assert [r[0] for r in kayit]==['/bir','/iki','/buyuk','/son'],kayit
        assert kayit[2][1]==kayit[3][1],kayit
        assert all(r[2]==f'10.0.2.2:{port}' for r in kayit),kayit
        s=komut(c,f'indir {url}/son /ram/ufak.bin',35)
        assert f'indir tamam {len(KUCUK)}\n'.encode() in s,s
        # Bağımsız senaryolarda önceki FIN'ler dört saniyelik TIME_WAIT'te
        # sekiz TCP yuvasını tutabilir. Gerçek havuzun geri verilmesini ölç.
        def tcp_bos():
            return int.from_bytes(c.mem(c.symbols['ag_tcp_etkin'],4),'little')
        def kapanislari_bekle(senaryo):
            ilk = tcp_bos()
            ilk_tik = c.sayi('kap_lapic_tik')
            try:
                bekle('HTTP bağlantılarının TCP havuzuna iadesi', tcp_bos, lambda n:n==0,
                      sure=18, aralik=.05, surec=p)
            except BeklemeAsimi:
                print('HTTP kapanış zaman aşımı senaryosu', senaryo, 'ilk tik', ilk_tik, flush=True)
                if p.poll() is None:
                    try:
                        tcp_kapanis_tani(c, pcap)
                    except (OSError, AssertionError, RuntimeError, ValueError, struct.error) as hata:
                        print(f'HTTP kapanış tanısı okunamadı: {type(hata).__name__}', flush=True)
                raise
            print('HTTP TCP etkin yuva', ilk, '→ 0', senaryo, flush=True)
        kapanislari_bekle('ilk indirmeler')
        s=komut(c,f'indir {url}/yon0 korun.bin',35)
        assert b'indir hata -40' in s and [r[0] for r in kayit[-6:]]==[f'/yon{i}' for i in range(6)],(s,kayit)
        kapanislari_bekle('yönlendirme sınırı')
        s=komut(c,f'indir {url}/eksik kisa.bin',35)
        assert b'indir hata -74' in s and kayit[-1][0]=='/eksik',(s,kayit[-1])
        kapanislari_bekle('eksik gövde')
        ilk_kayit=len(kayit)
        s=komut(c,f'indir {url}/tam0 bes.bin',35)
        assert f'indir tamam {len(KUCUK)}\n'.encode() in s,s
        assert [r[0] for r in kayit[ilk_kayit:]]==[f'/tam{i}' for i in range(6)],kayit[ilk_kayit:]
        kapanislari_bekle('beş yönlendirme')
        s=komut(c,f'indir http://10.0.2.2:{standart_port}/standart.bin standart.bin',50)
        assert f'indir tamam {len(STANDART)}\n'.encode() in s,s
        assert b'GET /standart.bin HTTP/1.1' in (w/'python-http.log').read_bytes()
        for yol,hedef in (('/baslik-bekle','bekleyen.bin'),('/govde-bekle','kisa.bin')):
            ilk_tik=c.sayi('kap_lapic_tik')
            try:
                s=komut(c,f'indir {url}{yol} {hedef}',35)
            finally:
                geciken[yol].set()
            tik=c.sayi('kap_lapic_tik')-ilk_tik
            assert b'indir hata -110\n' in s and kayit[-1][0]==yol and tik>=950,(yol,tik,s)
            print('HTTP zaman aşımı',yol,'konuk tik',tik,flush=True)
        kapanislari_bekle('başlık ve gövde zaman aşımı')
        gzip_istemci(c, url)
        aralik_istemci(c, url)
        kapanislari_bekle('gzip ve aralıklı indirme')
        son=c.heap(),c.bos_cerceve()
        assert once[1]==son[1],(once,son)
        print('HTTP istemci heap/boş çerçeve',once,son,flush=True)
        c.expected=c.output()
        c.shutdown()
    fsck(w,usb[1],'http-istemci')
    fat=Fat(usb[1].read())
    for ad,veri in [('buyuk.bin',BUYUK),('kisa.bin',KUCUK),('bes.bin',KUCUK),('standart.bin',STANDART),
                    ('gzip.bin',GZIP_VERI),('parca.bin',GZIP_VERI)]:
        b=fat.get('/BIN/'+ad); assert b==veri
        print('HTTP FAT32',ad,len(b),hashlib.sha256(b).hexdigest(),flush=True)
    assert 'bekleyen.bin' not in fat.get('/BIN')
    assert 'diger.bin' not in fat.get('/BIN')
    aralik_fat(fat)
    tel_dogrula(pcap,port)

def gzip_istemci(c, url):
    s = komut(c, f'indir {url}/gzip gzip.bin {url}/gzip-parca parca.bin', 35)
    assert s.count(f'indir tamam {len(GZIP_VERI)}\n'.encode()) == 2, s
    for yol, hedef in (('/gzip-bozuk', 'gzip.bin'), ('/gzip-diger', 'diger.bin')):
        s = komut(c, f'indir {url}{yol} {hedef}', 35)
        assert b'indir hata -74\n' in s, (yol, s)

def aralik_istemci(c, url):
    for yol, hedef, bek in (
            ('devam', 'devam.bin', f'indir tamam {len(ARALIK_VERI)}'),
            ('devam', 'devam.bin', f'indir tamam {len(ARALIK_VERI)}'),
            ('devam-eksik', 'eksik.bin', 'indir hata -74'),
            ('devam-yanlis', 'yanlis.bin', 'indir hata -74'),
            ('son', 'tam.bin', 'indir hata -74')):
        s = komut(c, f'indir --devam {url}/{yol} {hedef}', 35)
        assert (bek + '\n').encode() in s, (yol, s)

def aralik_fat(fat):
    assert fat.get('/BIN/devam.bin') == ARALIK_VERI
    for ad in ('eksik.bin', 'yanlis.bin', 'tam.bin'):
        assert fat.get('/BIN/' + ad) == YARIM, ad

def gzip_kos(w, aralik=False):
    usb, nvme, sata = imajlar(w, {'indir.elf': (w/'indir.elf').read_bytes(), **ARALIK_DOSYALARI})
    net = ('-netdev', 'user,id=n0', '-device', 'e1000,netdev=n0')
    with http_es() as (port, _), boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, 'cd /diskler/usb0p2/bin')
        gzip_istemci(c, f'http://10.0.2.2:{port}')
        if aralik:
            aralik_istemci(c, f'http://10.0.2.2:{port}')
        c.expected = c.output()
        c.shutdown()
    fat = Fat(usb[1].read())
    for ad in ('gzip.bin', 'parca.bin'):
        assert fat.get('/BIN/' + ad) == GZIP_VERI, ad
    assert 'diger.bin' not in fat.get('/BIN')
    if aralik:
        aralik_fat(fat)
        print('HTTP --devam: doğru, 416, eksik, yanlış başlangıç ve aralıksız yanıt doğrulandı')
    print('HTTP gzip: uzunluklu ve parçalı gövde, CRC hatası ve bilinmeyen kod doğrulandı')

def gzip_sunucu(w, aralik=True):
    dosyalar = {'gzip.txt': GZIP_VERI, 'buyuk.txt': BUYUK[:122881], 'bos.txt': b''}
    usb, nvme, sata = imajlar(w, {'sunucu.elf': (w/'sunucu.elf').read_bytes()}, dosyalar=dosyalar)
    net = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
           '-device', 'e1000,netdev=n0')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
        yon = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080', yon)[1])
        c.input('sunucu http /diskler/usb0p2/veri')
        wait_for(p, lambda: b'HTTP dinliyor 8080\n' in seri.read_bytes(), seconds=20)
        r = subprocess.run(['curl', '--noproxy', '*', '-fsS', '--compressed', '--max-time', '15',
                            '-D', str(w/'gzip-baslik.txt'), f'http://127.0.0.1:{port}/gzip.txt'],
                           check=True, capture_output=True)
        assert r.stdout == GZIP_VERI
        baslik = (w/'gzip-baslik.txt').read_bytes().lower()
        assert b'content-encoding: gzip\r\n' in baslik and b'vary: accept-encoding\r\n' in baslik, baslik
        with closing(http.client.HTTPConnection('127.0.0.1', port, timeout=12)) as bag:
            for ad, kabul, kod in (('gzip.txt', 'br, gzip;q=0, *;q=1', None),
                                   ('gzip.txt', 'br, *;q=0.2', 'gzip'),
                                   ('gzip.txt', 'identity', None),
                                   ('bos.txt', 'gzip', 'gzip'),
                                   ('buyuk.txt', 'gzip', None)):
                bag.request('GET', '/' + ad, headers={'Accept-Encoding': kabul})
                yanit = bag.getresponse()
                assert (yanit.status, yanit.getheader('Content-Encoding')) == (200, kod), (ad, kabul, yanit.getheaders())
                ham = yanit.read()
                assert (gzip.decompress(ham) if kod else ham) == dosyalar[ad], ad
            if aralik:
                aralik_sunucu(bag, dosyalar['gzip.txt'])
    print('HTTP sunucu gzip: curl, q=0, joker, boş dosya, boy sınırı ve keep-alive doğrulandı')

def aralik_sunucu(bag, veri):
    n = len(veri)
    for aralik, kod, bek, govde in (
            ('bytes=124-531', 206, f'bytes 124-531/{n}', veri[124:532]),
            (f'bytes={n-34}-', 206, f'bytes {n-34}-{n-1}/{n}', veri[-34:]),
            ('bytes=-17', 206, f'bytes {n-17}-{n-1}/{n}', veri[-17:]),
            (f'bytes={n}-', 416, f'bytes */{n}', b''),
            ('bytes=0-1,5-6', 200, None, veri)):
        bag.request('GET', '/gzip.txt', headers={'Range': aralik, 'Accept-Encoding': 'gzip' if kod == 206 else 'identity'})
        yanit = bag.getresponse()
        assert (yanit.status, yanit.getheader('Content-Range'), yanit.getheader('Content-Encoding')) == (kod, bek, None), (aralik, yanit.getheaders())
        assert yanit.getheader('Accept-Ranges') == 'bytes' and yanit.read() == govde, aralik
    print('HTTP sunucu: sınırlı, açık uçlu ve sonek aralığı, 416 ve çoklu aralık doğrulandı')


def tel_dogrula(pcap,port):
    akislar={}
    with pcap.open('rb') as f:
        for p in pcap_kayitlari(f):
            if p.protokol!=6 or p.kaynak_port!=port:
                continue
            if p.bayrak&2:
                akislar[p.hedef_port]=(p.sira+1,[])
            if p.hedef_port not in akislar:
                continue
            bas,veri=akislar[p.hedef_port]
            b=p.yuk[(p.yuk[12]>>4)*4:]
            if b:
                ofs=(p.sira-bas)&0xffffffff
                # Aynı sıra numarasıyla yeniden iletim farklı uzunlukta olabilir.
                veri.append((ofs,b))
    for _,paket in akislar.values():
        tel=bytearray()
        for i,b in sorted(paket,key=lambda parca:parca[0]):
            assert i<=len(tel)
            ortak=min(len(tel)-i,len(b))
            assert tel[i:i+ortak]==b[:ortak], ('HTTP PCAP örtüşmesi farklı',i,ortak)
            tel.extend(b[ortak:])
        if b'Transfer-Encoding: chunked\r\n' not in tel[:512]:
            continue
        i=tel.index(b'\r\n\r\n')+4
        toplam=hashlib.sha256()
        while True:
            son=tel.index(b'\r\n',i)
            n=int(tel[i:son].split(b';')[0],16)
            i=son+2
            if not n:
                break
            toplam.update(tel[i:i+n])
            assert tel[i+n:i+n+2]==b'\r\n'
            i+=n+2
        assert toplam.digest()==hashlib.sha256(BUYUK).digest()
        i=tel.index(b'\r\n\r\n',i)+4
        assert tel[i:].startswith(b'HTTP/1.1 200 ')
        i=tel.index(b'\r\n\r\n',i)+4
        assert tel[i:]==KUCUK
        return
    raise AssertionError('pcap içinde iki yanıtlı HTTP bağlantısı bulunamadı')


def yuklemeler(w, port, al):
    ilk = bytes(range(256)) * 274 + b'PUT'
    son = b'ikinci govde\x00\xff' * 313

    def yukle(veri, durum):
        kaynak = w/'http-put.bin'
        kaynak.write_bytes(veri)
        r = subprocess.run(
            ['curl', '--noproxy', '*', '-sS', '--max-time', '15', '-T', kaynak,
             '-o', '-', '--write-out', '%{http_code}', f'http://127.0.0.1:{port}/gelen.bin'],
            check=True, capture_output=True)
        assert r.stdout == durum, r.stdout

    yukle(ilk, b'201')
    assert al('/gelen.bin', b'200', b'application/octet-stream') == ilk
    yukle(son, b'204')

    with socket.create_connection(('127.0.0.1', port), timeout=12) as soket:
        soket.sendall(b'PUT /gelen.bin HTTP/1.1\r\nHost: localhost\r\nContent-Length: 20\r\n\r\nkisa')
        soket.shutdown(socket.SHUT_WR)
        r = http.client.HTTPResponse(soket)
        r.begin()
        assert r.status == 400
        assert r.read() == b''
    assert al('/gelen.bin', b'200', b'application/octet-stream') == son

    for yol, baslik, beklenen in (('/buyuk-yuk.bin', 'Content-Length: 262145\r\n', 413),
                                   ('/boyutsuz.bin', '', 411)):
        with socket.create_connection(('127.0.0.1', port), timeout=12) as soket:
            soket.sendall(f'PUT {yol} HTTP/1.1\r\nHost: localhost\r\n{baslik}\r\n'.encode())
            r = http.client.HTTPResponse(soket)
            r.begin()
            assert r.status == beklenen
            assert r.read() == b''
        assert al(yol, b'404', b'text/plain') == b''
    print('HTTP PUT curl/GET, eksik gövde ve boy sınırı geçti', flush=True)
    return son


def sunucu_kos(w):
    dosyalar={f'd{i}.bin':bytes([i+51])* (1801+i*3491) for i in range(8)}
    program={'sunucu.elf':(w/'sunucu.elf').read_bytes(),'webbuyuk.bin':BUYUK,
             'sayfa.HTML':b'<!doctype html><title>KEMGU</title>\n', **dosyalar}
    usb,nvme,sata=imajlar(w,program)
    pcap=w/'http-sunucu.pcap'
    net=('-netdev','user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-10.0.2.15:9131,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
         '-device','e1000,netdev=n0','-object',f'filter-dump,id=f0,netdev=n0,file={pcap}')
    with boot(w,usb[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
        c=HttpKonsol(w,q,p,seri)
        wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
        yon=q.call('human-monitor-command',{'command-line':'info usernet'})
        port=int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9131',yon)[1])
        once=c.heap(),c.bos_cerceve()
        ilk=seri.stat().st_size
        c.input('sunucu 9131 /diskler/usb0p2/bin')
        wait_for(p,lambda:b'HTTP dinliyor 9131' in seri.read_bytes()[ilk:],seconds=20)
        # Sekiz ayrı soket yalnız başlığın son LF'sini eksik bırakır. Tümü bağlandıktan sonra tamamlarlar.
        geldi=threading.Barrier(8,timeout=20)
        sekiz_bitti=threading.Event()
        giris_sirasi=threading.Lock()
        class Bag(http.client.HTTPConnection):
            def send(self,data):
                if isinstance(data,bytes) and data.endswith(b'\r\n\r\n') and not data.startswith(b'GET /d7.bin '):
                    # Sonraki yönlendirilmiş bağlantıyı, önceki istek QEMU'nun
                    # konuk hattına düştükten sonra aç. Yedi istek son LF'yi bekler.
                    satir=data.split(b'\r\n',1)[0]+b'\r\n'
                    with giris_sirasi:
                        super().send(data[:-1])
                        wait_for(p,lambda:satir in pcap.read_bytes(),seconds=5)
                    geldi.wait()
                    assert sekiz_bitti.wait(20),'sekizinci istemci ilk yedisini bekledi'
                    return super().send(data[-1:])
                return super().send(data)
        class Istek(urllib.request.HTTPHandler):
            def http_open(self,req):
                return self.do_open(Bag,req)
        def al(ad):
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),Istek())
            with opener.open(f'http://127.0.0.1:{port}/{ad}',timeout=35) as r:
                b=r.read()
            assert hashlib.sha256(b).digest()==hashlib.sha256(dosyalar[ad]).digest(),ad
        with ThreadPoolExecutor(8) as havuz:
            bekleyen=[havuz.submit(al,ad) for ad in list(dosyalar)[:7]]
            geldi.wait()
            try:
                al('d7.bin')
            finally:
                sekiz_bitti.set()
            for istek in bekleyen:
                istek.result(20)
        with closing(http.client.HTTPConnection('127.0.0.1',port,timeout=15)) as h:
            for yol,durum,bek in [('/',200,b'd0.bin\n'),('/d3.bin',200,dosyalar['d3.bin']),
                                  ('/yok.txt',404,b''),('/../gizli',403,b''),('/%2e%2e/gizli',403,b'')]:
                h.request('GET',yol)
                yanit=h.getresponse(); b=yanit.read()
                assert yanit.status==durum and bek in b,(yol,yanit.status,b[:80])
        c.key('ctrl',True); c.key('c',True); c.key('c',False); c.key('ctrl',False)
        wait_for(p,lambda:seri.read_bytes()[ilk:].endswith(b'KABUK_HAZIR\n'),seconds=12)
        assert b'HTTP 403 Forbidden GET ' in seri.read_bytes()[ilk:]
        bekle('HTTP sunucu TCP yuvalarının iadesi',lambda:int.from_bytes(c.mem(c.symbols['ag_tcp_etkin'],4),'little'),
              lambda n:n==0,sure=18,aralik=.05,surec=p)

        c.expected=c.output()
        def olmayan(veri):
            assert re.fullmatch(rb'sunucu dizin bulunamadi\n\[sunucu\.elf pid=\d+ cikis=1\]\n',veri),veri
        c.run('sunucu http /ev/yok',olmayan)
        yeni=int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080',yon)[1])
        ilk=seri.stat().st_size
        c.input('sunucu http /ev')
        wait_for(p,lambda:b'HTTP dinliyor 8080\n' in seri.read_bytes()[ilk:],seconds=20)

        def curl(yol, durum, tur):
            sonuc=subprocess.run(['curl','--noproxy','*','--silent','--show-error','--path-as-is',
                                  '--connect-timeout','5','--max-time','55','--output','-',
                                  '--write-out','\n%{http_code} %{content_type}',f'http://127.0.0.1:{yeni}{yol}'],
                                 capture_output=True,check=True)
            govde, baslik = sonuc.stdout.rsplit(b'\n', 1)
            assert baslik == durum + b' ' + tur, (yol, baslik)
            return govde

        liste=curl('/',b'200',b'text/plain')
        assert {b'BIN/',b'NOTLAR/'}<=set(liste.splitlines()),liste
        liste=curl('/bin',b'200',b'text/plain')
        assert liste.splitlines()==sorted(k.encode() for k in program),liste
        assert curl('/bin/sayfa.HTML',b'200',b'text/html')==program['sayfa.HTML']
        assert curl('/notlar/g%C3%BCnl%C3%BCk.txt',b'200',b'text/plain')==GUNLUK
        assert curl('/yok.txt',b'404',b'text/plain')==b''
        assert curl('/%2e%2e/gizli',b'403',b'text/plain')==b''
        assert curl('/%C0%AFgizli',b'403',b'text/plain')==b''
        veri=curl('/bin/webbuyuk.bin',b'200',b'application/octet-stream')
        ozet=hashlib.sha256(veri).hexdigest()
        assert len(veri)==len(BUYUK) and ozet==hashlib.sha256(BUYUK).hexdigest(),(len(veri),ozet)
        print('HTTP /ev curl',len(veri),ozet,'dizin, UTF-8, 403/404',flush=True)
        yuklenen=yuklemeler(w,yeni,curl)
        c.key('ctrl',True); c.key('c',True); c.key('c',False); c.key('ctrl',False)
        wait_for(p,lambda:seri.read_bytes()[ilk:].endswith(b'KABUK_HAZIR\n'),seconds=12)
        son=c.heap(),c.bos_cerceve()
        assert once[1]==son[1],(once,son)
        print('HTTP sunucu heap/boş çerçeve',once,son,flush=True)
        c.expected=c.output(); c.shutdown()
    assert Fat(usb[1].read()).get('/gelen.bin') == yuklenen
    fsck(w,usb[1],'http-sunucu')
    with pcap.open('rb') as f:
        istekler={p.kaynak_port for p in pcap_kayitlari(f) if p.protokol==6 and p.hedef_port==9131 and p.bayrak&2}
    assert len(istekler)>=9
    print('HTTP sunucu 8 eşzamanlı urllib, SHA256, dizin, keep-alive, 403/404, Ctrl+C',flush=True)


def blok_kos(w):
    usb,nvme,sata=imajlar(w,{'indir.elf':(w/'indir.elf').read_bytes()}, yazilacak=('nvme','sata'))
    net=('-netdev','user,id=n0','-device','e1000,netdev=n0')
    with http_es() as (port,_), boot(w,usb[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
        c=HttpKonsol(w,q,p,seri)
        wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=15)
        once=c.heap(),c.bos_cerceve()
        for disk in ('nvme0p1','sata0p1'):
            komut(c,f'bagla --yazilabilir {disk}')
            s=komut(c,f'indir http://10.0.2.2:{port}/orta /diskler/{disk}/orta.bin')
            assert b'indir tamam 73793' in s,s
        son=c.heap(),c.bos_cerceve()
        assert once[1]==son[1],(once,son)
        print('HTTP NVMe/AHCI heap/boş çerçeve',once,son,flush=True)
        c.expected=c.output(); c.shutdown()
    for bolum,isim in [(nvme,'nvme'),(sata,'ahci')]:
        fsck(w,bolum,'http-'+isim)
        assert Fat(bolum.read()).get('/orta.bin')==BUYUK[:73793]
    print('HTTP NVMe ve AHCI 73793 bayt iki imajda birebir',flush=True)


if __name__=='__main__':
    w=Path(sys.argv[1]).resolve()
    if len(sys.argv)==2 or sys.argv[2]=='istemci':
        kos(w)
    if len(sys.argv)==2 or sys.argv[2]=='sunucu':
        sunucu_kos(w)
    if len(sys.argv)==2 or sys.argv[2]=='blok':
        blok_kos(w)
    if len(sys.argv)==3 and sys.argv[2]=='gzip':
        gzip_kos(w)
    if len(sys.argv)==2 or sys.argv[2]=='sunucu-gzip':
        gzip_sunucu(w, len(sys.argv)==2)
    if len(sys.argv)==3 and sys.argv[2]=='aralik':
        gzip_kos(w, True)
        gzip_sunucu(w)
