"""Kurulu iki masaüstünde gerçek klavye, PSF pikselleri ve bağımsız FAT okuması."""
import argparse
import subprocess
import struct
from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic

import gorunum139 as g
import masa117 as m
import surec_elf
from ag104 import IP
from bekle import bekle
from masa104 import kayit, parola_komut
from dalga47_dayanik import wav_muzik_denetle, wav_ornek
from kosucu.masa120 import ciz
from piksel139 import eslesme
from psf_kahin import ekran_metni, screendump
from uefi_kabuk_kahin import keys

KOK = Path('test/kullanici')
DER = 'build/codegen'
ASLI = bytes(range(256))*17
RESIM = m.PNG[1]
WAV = wav_ornek()


def masa_kaynagi(w):
    # Yalnız ölçüm ELF'inde, olay döngüsünün sonunda tüm masalardaki açık
    # pencereleri say.
    s = (KOK/'masaustu.kem').read_text(encoding='utf-8')
    son = 'değilse eğer tur!=0 ve değil masa_menu_ciz(&değişken h,&m,&menu,tur==2 ve değil yenile) { ver 3; }'
    assert s.count(son) == 1
    s = s.replace(son, son+'''
        eğer tur==1 ve sis_alan(olay,3)==1 {
            değişken adet184: tam32=0;
            için p: m.pencereler { eğer p.acik { adet184=adet184+1; } }
            sis_metin("A184 "); kag_satir(masa_izleme_sayi(adet184 olarak tam64,is+928));
        }''')
    yol = w/'masaustu.kem'
    yol.write_text(s, encoding='utf-8')
    return yol


def bos_kume(fat):
    return struct.unpack_from('<I', fat.data, fat.info*512+488)[0]


def hazirla(w, arm, isler):
    uygulamalar = {'masaustu': masa_kaynagi(w), 'y': Path('tests/qemu/akis184_yaz.kem'),
                   'kemgu': KOK/'kemgu.kem', 'ir': KOK/'parcalar/ir_elf.kem', 'indir': KOK/'indir.kem'}
    veri = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}, 'is': {'a.bin': ASLI, 'a.png': RESIM},
            'yeni': {}, 'album': {'ses.wav': WAV}, 'bin': {}, '': {}}
    if 'b' in isler:
        uygulamalar['yer'] = Path('tests/qemu/akis184_yer.kem')
        veri['is']['yer.bin'] = bytes(256*1024)
    if 'c' not in isler:
        for ad in ('kemgu', 'ir', 'y'):
            del uygulamalar[ad]
    if 'd' not in isler:
        del veri['album']
    if 'e' not in isler:
        del uygulamalar['indir']
    elif arm:
        uygulamalar['kedi'] = KOK/'kedi.kem'
    for ad, yol in uygulamalar.items():
        elf = w/(ad+'.elf')
        if arm and 'e' in isler and ad == 'masaustu':
            # C184-002. Ağ halkalarıyla birlikte yükleyiciye sığması için
            # yalnız bu ELF'te boyuta göre derle ve simge tablosunu çıkar.
            bayrak = surec_elf.IR_BAYRAKLARI
            try:
                surec_elf.IR_BAYRAKLARI = (*bayrak, '-Oz', '-mllvm', '-enable-machine-outliner=always')
                m.derle(DER, yol, elf, arm=True)
            finally:
                surec_elf.IR_BAYRAKLARI = bayrak
            subprocess.run(['llvm-strip', elf], check=True)
            surec_elf.yuklemeyi_denetle(elf, arm=True)
        else:
            m.derle(DER, yol, elf, arm=arm)
        dizin = '' if ad == 'masaustu' and not arm else 'bin'
        veri[dizin][elf.name] = elf.read_bytes()
    if not arm:
        m.cekirdek_derle(w, DER, m.CEKIRDEK)
        esp, bolum = m.kurulu_imaj(w)
        veri['sistem'] = {'kullanicilar': kayit('yon', 0, 0, 'deneme43')}

    def kur():
        if arm:
            disk = m.disk_kur(w, veri, yonetici=True)
            return disk, lambda: m.veri_fat(disk)
        m.veri_yukle(w, bolum, veri)
        return esp, lambda: m.Fat(bolum.read())

    disk, oku = kur()
    if 'b' in isler:
        veri['is']['dolgu.bin'] = bytes(bos_kume(oku()) * 512)
        disk, oku = kur()
        assert bos_kume(oku()) == 0
    return disk, oku


def dosya(fat, yol):
    kok = '/'
    for ad in yol.split('/'):
        isim, = [k for k in (fat.directory(fat.root) if kok == '/' else fat.get(kok)) if k.lower() == ad]
        kok += isim+'/'
    return fat.get(kok)


def dogrula(fat, yol, beklenen):
    veri = dosya(fat, yol)
    ozet = sha256(veri).hexdigest()
    assert ozet == sha256(beklenen).hexdigest() and veri == beklenen, (yol, len(veri), ozet)
    print(yol, len(veri), ozet)


def hucre(c, xy, yazi, arka=g.IC, on=g.ON, satir=1):
    x, y = xy
    j, ozet = eslesme(c, x, y, len(yazi)*8, 16, ciz(yazi, arka, on), yazi, satir)
    print(yazi, x, j, ozet[:12])
    return j


def kapat(c, ad='Terminal 1', no=1):
    c.vurus('f4', 'alt')
    hucre(c, g.baslik(no), ad, g.ODAK)


def klasor(c, ad, once=0):
    m.menu(c, 1, once, False)
    hucre(c, g.baslik(2), 'Dosyalar', g.ODAK)
    m.ac(c, ad+'/', True)
    hucre(c, g.dosya(satir=0), '/ev/'+ad, g.ALT)


def yok(fat, dizin, *adlar):
    liste = fat.directory(fat.root) if dizin == '/' else fat.get(dizin)
    assert set(adlar).isdisjoint(ad.lower() for ad in liste), (dizin, adlar, list(liste))


def dosyalar(c, oku):
    klasor(c, 'IS')
    m.sec(c, 'a.bin')
    c.vurus('f5')
    hucre(c, g.istem(), 'Kopyala hedefi:', g.ALT)
    c.input('a.png')
    hucre(c, g.kutu(1280, 800), 'Hedef zaten var', g.HATA, g.HATA_ON)
    dogrula(oku(), 'is/a.png', RESIM)
    c.vurus('ret')

    def islem(ad, tus, hedef):
        if ad:
            m.sec(c, ad)
        c.vurus(tus)
        hucre(c, g.istem(), 'Kopyala hedefi:' if tus == 'f5' else 'Taşı hedefi:', g.ALT)
        c.input(hedef)
        hucre(c, g.durum(), 'İşlem tamamlandı', g.ALT)
    islem(None, 'f5', 'b.bin')
    dogrula(oku(), 'is/b.bin', ASLI)
    islem('b.bin', 'f6', '/ev/yeni/b.bin')
    yok(oku(), '/IS', 'b.bin')
    dogrula(oku(), 'yeni/b.bin', ASLI)
    c.vurus('backspace')
    m.ac(c, 'YENI/', True)
    hucre(c, g.dosya(satir=0), '/ev/YENI', g.ALT)
    islem('b.bin', 'f6', 'son.bin')
    yok(oku(), '/YENI', 'b.bin')
    dogrula(oku(), 'yeni/son.bin', ASLI)
    m.sec(c, 'son.bin')
    c.vurus('delete')
    hucre(c, g.kutu(1280, 800), 'Çöpe taşınsın mı? E/H', g.BOLME, g.BEYAZ)
    c.vurus('e')
    hucre(c, g.durum(), 'Çöpe taşındı', g.ALT)
    yok(oku(), '/YENI', 'son.bin', 'b.bin')
    c.vurus('f7')
    hucre(c, g.dosya(satir=0), 'Çöp kutusu', g.ALT)
    m.sec(c, 'son.bin')
    c.vurus('f8')
    hucre(c, g.durum(), 'Geri alındı', g.ALT)
    c.vurus('f7')
    hucre(c, g.dosya(), 'son.bin', satir=6)
    kapat(c)
    return {'is/a.bin': ASLI, 'yeni/son.bin': ASLI}


def belge(c, oku):
    m.menu(c, 2, 0, False)
    hucre(c, g.baslik(2), 'Düzenle', g.ODAK)
    c.input('çığ ışık çığ')
    hucre(c, g.belge(2), 'çığ ışık çığ')
    c.vurus('f', 'ctrl')
    hucre(c, g.istem(), 'Bul:', g.ALT)
    c.input('ışık')
    hucre(c, g.durum(), 'Bulundu', g.ALT)
    c.vurus('h', 'ctrl')
    for istem, yanit in [('Aranan:', 'çığ'), ('Yerine:', 'göl'), ('1 tek, 2 tümü:', '2')]:
        hucre(c, g.istem(), istem, g.ALT)
        c.input(yanit)
    hucre(c, g.durum(), 'Değiştirilen 2', g.ALT)
    assert bos_kume(oku()) == 0
    esp = 'virtio0p1' if isinstance(c, m.Tablet) else 'nvme0p1'
    for yol, hata in [('/ev/is/dolu.txt', 'Yer açıp Ctrl+S ile kaydedin'),
                      (f'/diskler/{esp}/salt.txt', 'Salt okunur. Ctrl+Shift+S'),
                      ('/ev/is/a.bin', 'Ad kullanımda. Ctrl+Shift+S')]:
        c.vurus('s', 'ctrl')
        hucre(c, g.istem(), 'Kaydet:', g.ALT)
        c.input(yol)
        hucre(c, g.kutu(1280, 800), 'Belge kaydedilemedi.', g.HATA, g.HATA_ON)
        hucre(c, g.kutu(1280, 800, aciklama=True), hata, g.HATA, g.HATA_ON)
        fat = oku()
        yok(fat, '/IS', 'dolu.txt')
        assert bos_kume(fat) == 0
        dogrula(fat, 'is/a.bin', ASLI)
        c.vurus('ret')
    c.vurus('tab', 'alt')
    hucre(c, g.baslik(), 'Terminal 1', g.ODAK)
    c.input('calistir /ev/bin/yer.elf')
    hucre(c, g.hucre(satir=1), 'Yer açıldı')
    assert bos_kume(oku()) == 512
    c.vurus('tab', 'alt')
    hucre(c, g.baslik(2), 'Düzenle', g.ODAK)
    c.vurus('s', 'ctrl')
    hucre(c, g.istem(), 'Kaydet:', g.ALT)
    c.input('/ev/yeni/not.txt')
    hucre(c, g.durum(), 'Kaydedildi', g.ALT)
    kapat(c)
    son = 'göl ışık göl'
    veri = (son+'\n').encode()
    dogrula(oku(), 'yeni/not.txt', veri)
    klasor(c, 'YENI', 2)
    m.ac(c, 'not.txt')
    hucre(c, g.baslik(3), 'Düzenle', g.ODAK)
    hucre(c, g.belge(3, 1), son[1:])
    kapat(c, 'Dosyalar', 2)
    kapat(c)
    return {'yeni/not.txt': veri}


def yaz(c, s):
    # Türkçe Q fiziksel konumları. AltGr ve Shift gerçek QMP değiştiricileri.
    ozel = {'(': ('8', 'shift'), ')': ('9', 'shift'), '>': ('1', 'alt_r'),
            '-': ('equal',), '{': ('7', 'alt_r'), '}': ('0', 'alt_r'),
            ';': ('backslash', 'shift'), '_': ('equal', 'shift'), '"': ('grave_accent',)}
    for ch in s+'\n':
        k, ust = keys(ch)
        c.vurus(*ozel.get(ch, (k, 'shift') if ust else (k,)))


def terminal(c, oku):
    derle = 'calistir /ev/bin/kemgu.elf derle /ev/is/p.kem'
    def kaynak(deger):
        s = 'işlev main()->tam32 { yazdir_metin("deneme"); ver '+deger+'; }'
        yaz(c, 'calistir /ev/bin/y.elf '+s)
        veri = (s+'\n').encode()
        hucre(c, g.hucre(satir=1 if deger == 'yok' else 4), 'Kaynak yazıldı', satir=5)
        dogrula(oku(), 'is/p.kem', veri)
        return veri
    kaynak('yok')
    c.input(derle)
    hucre(c, g.hucre(satir=2), 'Program hata koduyla sonlandı. Kod 1', satir=9)
    yok(oku(), '/IS', 'p.elf', 'p.ll')
    veri = kaynak('0')
    c.input(derle)
    hucre(c, g.hucre(satir=4), '/ev/is/p.elf', satir=18)
    elf = dosya(oku(), 'is/p.elf')
    hedef = c.w/'p.elf'
    hedef.write_bytes(elf)
    surec_elf.yuklemeyi_denetle(hedef, isinstance(c, m.Tablet))
    c.input('calistir /ev/is/p.elf')
    j = hucre(c, g.hucre(satir=5), 'deneme', satir=20)
    hucre(c, (104, j+16), '> ')
    yok(oku(), '/IS', 'p.ll')
    return {'is/p.kem': veri, 'is/p.elf': elf}


def medya(c, oku):
    klasor(c, 'IS')
    m.ac(c, 'a.png')
    hucre(c, g.baslik(3), 'Görüntüleyici', g.ODAK)
    for z in (1, 2):
        if z == 2:
            c.vurus('4', 'shift')
        def renk(x, y):
            return m.PNG[2][(y+220*(z-1))*3//(440*z)][(x+392*(z-1))*4//(784*z)]
        m.piksel_alani(c, *g.tuval(1280, 800), renk, f'PNG {z}x')
    c.vurus('left', 'meta_l')
    hucre(c, (8, 8), 'Görüntüleyici', g.ODAK)
    # Döşenen başlığın sağ kenarı Alt+Shift+Sağ ile sekiz piksel ilerler.
    def kenar(x):
        eslesme(c, x, 12, 1, 8, g.KENAR.to_bytes(3, 'big')*8, 'sağ kenar')
    kenar(639)
    c.vurus('right', 'alt', 'shift')
    kenar(647)
    c.vurus('left', 'alt', 'shift')
    kenar(639)
    c.vurus('m', 'ctrl', 'alt')
    hucre(c, g.yalin(4, True), 'Müzik', g.PNC_ODAK)
    c.vurus('l', 'ctrl')
    c.input('/ev/album')
    hucre(c, g.yalin(4, satir=2), 'ses.wav', g.ODAK)
    c.vurus('ret')
    if isinstance(c, m.Tablet):
        hucre(c, g.yalin(4, satir=13), 'Bu sistemde ses çalma desteklenmiyor')
        print('C184-001 ARM64 ses hizmeti yok')
    else:
        hucre(c, g.yalin(4, satir=1), 'Oynatılıyor')
        hucre(c, g.yalin(4, satir=13), 'Liste bitti', satir=4)
    c.vurus('right', 'meta_l')
    hucre(c, (648, 4), 'Müzik', g.PNC_ODAK)
    c.vurus('tab', 'alt')
    hucre(c, (8, 8), 'Görüntüleyici', g.ODAK)
    c.vurus('right', 'ctrl', 'alt')
    m.menu(c, 0, 1, False)
    m.odak(c, 5)
    c.vurus('f4', 'alt')
    c.vurus('left', 'ctrl', 'alt')
    hucre(c, (8, 8), 'Görüntüleyici', g.ODAK)
    c.vurus('f4', 'alt')
    hucre(c, (648, 4), 'Müzik', g.PNC_ODAK)
    kapat(c, 'Dosyalar', 2)
    kapat(c)
    return {'is/a.png': RESIM, 'album/ses.wav': WAV}


INDIR = 'İğde çiçeği'.encode()+b'\n'


class Sunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.istek.append(self.path)
        self.send_response(200)
        self.send_header('Content-Length', str(len(INDIR)))
        self.end_headers()
        self.wfile.write(INDIR[:3] if self.path == '/kes' else INDIR)
        self.close_connection = True


@contextmanager
def yerel(arm):
    with ThreadingHTTPServer(('127.0.0.1', 0), Sunucu) as srv:
        srv.istek = []
        t = Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            yon = f'user,id=n0,restrict=on,guestfwd=tcp:{IP}:80-cmd:nc -N 127.0.0.1 {srv.server_port}'
            aygit = 'virtio-net-device' if arm else 'e1000'
            yield ('-netdev', yon, '-device', aygit+',netdev=n0'), srv.istek
        finally:
            srv.shutdown()
            t.join()


def ag(c, oku):
    c.input('cd /ev/bin')
    hucre(c, g.hucre(satir=1), '> ')
    def indir(yol):
        c.input(f'indir http://{IP}/{yol} /ev/yeni/ag.txt')
    indir('kes')
    hucre(c, g.hucre(satir=1), 'indir hata ', satir=6)
    yok(oku(), '/YENI', 'ag.txt')
    hucre(c, g.hucre(satir=1), 'İndirme tamamlanamadı', satir=6)
    indir('tam')
    hucre(c, g.hucre(satir=3), f'indir tamam {len(INDIR)}', satir=8)
    dogrula(oku(), 'yeni/ag.txt', INDIR)
    if isinstance(c, m.Tablet):
        c.input('calistir /ev/bin/kedi.elf /ev/yeni/ag.txt')
        hucre(c, g.hucre(satir=6), INDIR.decode().rstrip(), satir=8)
    else:
        klasor(c, 'YENI')
        m.ac(c, 'ag.txt')
        hucre(c, g.baslik(3), 'Düzenle', g.ODAK)
        hucre(c, g.belge(3, 1), INDIR.decode()[1:-1])
        kapat(c, 'Dosyalar', 2)
        kapat(c)
    return {'yeni/ag.txt': INDIR}


def ayar(c, oku):
    m.menu(c, 4, 0, False)
    hucre(c, g.baslik(2), 'Ayarlar', g.ODAK)
    hucre(c, g.ayar(2, 1, deger=True), 'Normal  F3')
    c.vurus('f3')
    hucre(c, g.ayar(2, 1, deger=True), 'Karşıt  F3', 0, g.BEYAZ)
    c.vurus('f4', 'alt')
    hucre(c, g.baslik(), 'Terminal 1', 0x0648b0, g.BEYAZ)
    return {'sistem/masa-0': bytes([1, 0])}


def donus(c, oku):
    hucre(c, g.baslik(), 'Terminal 1', 0x0648b0, g.BEYAZ)
    m.menu(c, 4, 0, False)
    hucre(c, g.ayar(2, 1, deger=True), 'Karşıt  F3', 0, g.BEYAZ)
    c.vurus('f4', 'alt')
    hucre(c, g.baslik(), 'Terminal 1', 0x0648b0, g.BEYAZ)
    return {}


ISLER = {'a': dosyalar, 'b': belge, 'c': terminal, 'd': medya, 'e': ag, 'f': ayar, 'dönüş': donus}


def tanila(c):
    w, h, b = screendump(c.q.f, c.w/'son.ppm', c.q.response)
    if (w, h) != (1280, 800):
        print('Masaüstü kapandı', w, h)
        return
    for x, y in (g.hucre(), g.hucre(2)):
        ham = b''.join(b[3*(w*i+x):3*(w*i+x+784)] for i in range(y, y+448))
        print([s for s in ekran_metni(ham, 784, 448, kenar=0, arka=g.IC) if s])


def oturum(c, oku, isler, s=None):
    beklenen = {}
    seri = s.seri if s else c.ser
    if s:
        # ARM çerçeve havuzunu ilk süreç kurar. Oturumu bir kez ısıt.
        m.yonetici_giris(s)
        m.odak(c, 1)
        c.vurus('esc')
        s.bekle(m.ISTEM)
        s.komut('sonuc', b'0\n')
        assert m.arm_kaynak(c) == (0, 0, 0)
    else:
        parola_komut(c, 'giris yon', 'deneme43', b'GIRIS yon\n')
        assert b'KAYNAK surec fd soket 0 0 0\n' in m.komut(c, 'sistem durum')
        c.expected = c.output()
    bos = c.bos_cerceve()
    assert bos > 0 and (not s or bos == 3584), bos
    for kod in [*isler]+(['dönüş'] if 'f' in isler else []):
        print('Başlıyor', kod)
        ilk = seri.stat().st_size
        if s:
            if kod == 'dönüş':
                s.komut('cikis', b'GIRIS HAZIR\n')
                m.yonetici_giris(s)
            else:
                s.yaz(b'baslat masaustu oturum\n')
        else:
            if kod == 'dönüş':
                assert b'GIRIS HAZIR\n' in m.komut(c, 'cikis')
                c.expected = c.output()
                parola_komut(c, 'giris yon', 'deneme43', b'GIRIS yon\n')
            c.input('baslat /ev/masaustu.elf oturum')
        try:
            if kod == 'dönüş':
                m.hucre(c, *g.baslik(), 'Terminal 1', arka=0x0648b0, on=g.BEYAZ)
            else:
                m.odak(c, 1)
            c.vurus('left')
            bekle('Başlangıç penceresi', lambda: seri.read_bytes()[ilk:],
                  lambda b: b.rstrip().endswith(b'A184 1'), sure=4, surec=c.p)
            beklenen.update(ISLER[kod](c, oku))
            for yol, veri in beklenen.items():
                dogrula(oku(), yol, veri)
            iz = bekle('Tek pencere', lambda: seri.read_bytes()[ilk:],
                       lambda b: b.rstrip().endswith(b'A184 1'), sure=4, surec=c.p)
            if kod == 'c':
                assert b'T002 1 ' in iz and b'kemgu: derleme basarisiz' in iz, iz[-500:]
            adet = [int(t.splitlines()[0]) for t in iz.split(b'A184 ')[1:]]
            tepe = {'a': 2, 'b': 3, 'd': 5, 'e': 1 if s else 3, 'c': 1, 'f': 2, 'dönüş': 2}
            assert adet[0] == adet[-1] == 1 and max(adet) == tepe[kod], (kod, adet)
            if s:
                c.vurus('esc')
                s.bekle(m.ISTEM)
                s.komut('sonuc', b'0\n')
                assert m.arm_kaynak(c) == (0, 0, 0)
            else:
                m.kapat(c, len(c.output()))
                assert b'KAYNAK surec fd soket 0 0 0\n' in m.komut(c, 'sistem durum')
                c.expected = c.output()
            assert c.bos_cerceve() == bos, (kod, bos, c.bos_cerceve())
            print('AKIS184 OK', kod, 'pencere=1 süreç=fd=soket=0 boş=', bos)
        except Exception:
            print(seri.read_bytes()[-400:])
            tanila(c)
            raise
    return beklenen


def esp_ozet(disk, arm):
    if not arm:
        return sha256(disk.read()).digest()
    # ARM imajı doğrudan GPT diski. İlk bölümün başlangıç ve son LBA'sı.
    with disk.open('rb') as f:
        f.seek(2*512+32)
        ilk, son = struct.unpack('<QQ', f.read(16))
        assert 0 < ilk <= son < disk.stat().st_size//512
        f.seek(ilk*512)
        return sha256(f.read((son-ilk+1)*512)).digest()


def kos(w, arm, isler):
    # Önce dolu diskte belge kaydını dene, yer açtıktan sonra sıradakilere geç.
    if 'b' in isler:
        isler = 'b'+isler.replace('b', '')
    disk, oku = hazirla(w, arm, isler)
    esp = esp_ozet(disk, arm)
    with yerel(arm) as (net, istek):
        son = sanal(w, arm, isler, disk, oku, net)
        assert istek == (['/kes', '/tam'] if 'e' in isler else []), istek
    assert esp_ozet(disk, arm) == esp, 'EFI bölümü değişti'
    fat = oku()
    fat.verify_info()
    for yol, veri in son.items():
        dogrula(fat, yol, veri)


def sanal(w, arm, isler, disk, oku, net):
    if arm:
        img = Path('build/kem_os.img').resolve()
        with m.kabuk_ac(w/'vm', img, True, disk=disk, ag=net if 'e' in isler else ('-nic', 'none'), ek=(*m.EK, '-no-reboot')) as (s, q, _):
            c = m.Tablet(w, s, q, img)
            son = oturum(c, oku, isler, s)
    else:
        sata = m.imaj(w, 'sata.img', 32*2048)
        ses = w/'ses.wav'
        aygit = (*net, '-audiodev', f'wav,id=ses,path={ses},out.frequency=48000,out.channels=2,out.format=s16',
                 '-device', 'ich9-intel-hda,msi=on', '-device', 'hda-output,audiodev=ses')
        with m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': aygit},
                    gop_coz=(1280, 800)) as (q, p, seri):
            c = m.acilis_konsolu(w, q, p, seri)
            son = oturum(c, oku, isler)
            if 'b' in isler:
                # Açılışta tek boş küme bile yok. /kayit kurulamadığı için
                # kapanış uyarısı da birebir beklenir (Dalga 43).
                assert b'UYARI acilis kaydi disk dolu' in seri.read_bytes()
                c.expected += b'UYARI kapanis kaydi bulunamadi\n'
            c.shutdown()
        if 'd' in isler:
            wav_muzik_denetle(ses, 1)
            print('HDA çıkışı 500 Hz, en az 3 saniye')
    return son


if __name__ == '__main__':
    kilavuz = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md').read_text(encoding='utf-8')
    for tus in ('Alt+F1', 'Alt+F4', 'Alt+Tab', 'F2, F5, F6', 'Delete, F7, F8', 'Ctrl+F, Ctrl+H',
                'Ctrl+S', 'Ctrl+Alt+M', 'Ctrl+L', 'Super+Ok', 'Alt+Shift+Ok', 'Ctrl+Alt+Ok',
                "Ayarlar'da F2 ve F3"):
        assert tus in kilavuz, tus
    p = argparse.ArgumentParser()
    p.add_argument('--mimari', choices=['arm', 'x86'])
    p.add_argument('--isler', default='abcdef')
    a = p.parse_args()
    if not a.isler or set(a.isler) - set('abcdef'):
        p.error('İşler a-f arasında olmalı')
    bas = monotonic()
    for mimari in ([a.mimari] if a.mimari else ['arm', 'x86']):
        gruplar = [a.isler]
        if mimari == 'arm' and 'e' in a.isler:
            gruplar = [a.isler.replace('e', ''), 'e']
        for isler in filter(None, gruplar):
            with TemporaryDirectory(dir='build', prefix='a184-') as td:
                kos(Path(td).resolve(), mimari == 'arm', isler)
        print('Bitti', mimari, round(monotonic()-bas, 2), 'sn')
