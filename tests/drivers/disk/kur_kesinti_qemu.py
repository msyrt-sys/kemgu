"""Kurulum, sistem güncellemesi ve geri yükleme sırasında tohumlu güç kesintisi.

Her akış bir kez QEMU'da baştan sona koşar; sistem diskine giden her yazma ve FLUSH sırasıyla kaydedilir
(blklogwrites). Bir kesinti dört biçimde kurulur:
  sira    kaydın ilk n isteği diske ulaşmıştır. O anda öldürülen QEMU'nun bıraktığı imajın aynısıdır.
  onbellek  son FLUSH'tan önceki istekler tamdır, sonrakilerin rastgele bir altkümesi kaybolur (aygıt önbelleği).
  kritik  sira gibidir; nokta bir yayım yazmasının hemen ardından ya da FAT günlüğü etkinken seçilir.
  oldur   akış yeniden koşar ve QEMU rastgele bir anda SIGKILL alır; imaj QEMU'nun bıraktığı dosyadır.
Kesilen imaj QEMU'da yeniden açılır, akış yinelenir ve sonuç disk içeriğinden denetlenir.
`dolu` kesinti değildir: kurulum kaydı silinmeden kalmış, sonra kullanılmış disk `kur` ile değişmemelidir.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import random
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
from zipfile import ZipFile

TEST = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TEST / p) for p in ('qemu', 'drivers/fs')]

from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, SECTOR, Parti, gpt
from dalga12_kahin import boot, fsck, wait_for
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, cikti, imaj, komut, ozet, veri_yukle
from dalga51_yuva import kayit
from surec_elf import derle
from surec_imaj import dosyali_fat, kurulu_imaj
from uefi_imaj import hazirla_uefi

ISARET = 34                      # drivers/disk/kurulum.kem KUR_ISARET_LBA
SUNUCU = '10.0.2.100'
AG = 'ag ayarla 10.0.2.15/24 10.0.2.2'
KUR = 'kur nvme0 --evet'
GUNCELLE = f'guncelle http://{SUNUCU}/iyi'
GERI = 'geri_yukle /diskler/usb0p1/yedek.zip'
DEGISTIR = 'geri_yukle --degistir /diskler/usb0p1/yedek.zip'
AKISLAR = ('kur', 'guncelle', 'geri', 'degistir')
KIPLER = ('sira', 'onbellek', 'kritik', 'oldur')
FLUSH, FUA, AT, ISARETLI = 1, 2, 4, 8


def icerik(n, tohum):
    return random.Random(tohum).randbytes(n)


BELGE = {'belge': {'rapor uzun adlı dosya.bin': icerik(20011, 1), 'ağaç.bin': icerik(9000, 2),
                   'kısa.txt': b'kisa metin\n', 'bos.txt': b''},
         'resim': {f'r{i}.bin': icerik(700+512*i, 10+i) for i in range(6)}}
KORU = {'koru': {'dokunulmaz.bin': icerik(40000, 30), 'günlük.txt': 'Bu dosya aynen durur\n'.encode()}}


class Sunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Length', str(len(self.server.paket)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(self.server.paket)

    def log_message(self, *_):
        pass


# --- imaj ve kayıt ---------------------------------------------------------

def kopya(kaynak, hedef):
    subprocess.run(['cp', '--sparse=always', '--reflink=auto', str(kaynak), str(hedef)], check=True)


def kayit_oku(yol):
    """dm-log-writes biçimi: 512 baytlık üst blok, ardından başlık ve veri."""
    with yol.open('rb') as f:
        imza, surum, _, sektor = struct.unpack_from('<QQQI', f.read(512))
        assert (imza, surum, sektor) == (0x6a736677736872, 1, 512), (hex(imza), surum, sektor)
        istekler = []
        # Öldürülen QEMU'nun üst bloktaki sayısı eski olabilir; kayıtlar boş başlığa kadar okunur.
        while len(b := f.read(512)) == 512:
            lba, adet, bayrak, boy = struct.unpack_from('<QQQQ', b)
            if not (adet or bayrak):
                break
            assert bayrak & ~(FLUSH | FUA) == 0, ('beklenmeyen istek', bayrak)
            veri = f.read(adet*512) if adet else b''
            if len(veri) != adet*512:
                break
            istekler.append((lba, veri, bayrak, f.tell()))
    return istekler


def uygula(taban, hedef, istekler):
    kopya(taban, hedef)
    with hedef.open('r+b') as f:
        for lba, veri, *_ in istekler:
            if veri:
                f.seek(lba*512)
                f.write(veri)


SONRA = 'akış bittikten sonra'


def kritik(istekler, ilk):
    """Etkin günlük henüz yerine yazılmamışken ve her yayımdan (GPT, MBR, kurulum kaydı, yuva kaydı) hemen sonra."""
    son_lba = HEDEF_SEKTOR-33
    noktalar, acik, yayim = [], False, -1
    for i, (lba, veri, *_) in enumerate(istekler):
        if veri[:4] == b'KGJ1':
            acik = struct.unpack_from('<I', veri, 8)[0] == 1
        elif veri and veri[:8] != b'KEMKUR41' and (lba >= son_lba or lba <= ISARET or veri[:7] == b'KEMAB41'):
            yayim = i
        if i >= ilk and (acik or 0 <= yayim and i < yayim+40):
            noktalar.append(i+1)
    return noktalar


def ayni_mi(a, b, atla=()):
    """İki imajın farklı LBA'ları (en çok 8)."""
    fark = []
    with a.open('rb') as x, b.open('rb') as y:
        taban = 0
        while True:
            p, r = x.read(1 << 20), y.read(1 << 20)
            if p != r:
                assert len(p) == len(r)
                fark += [taban+i for i in range(len(p)//512) if p[i*512:i*512+512] != r[i*512:i*512+512]
                         and taban+i not in atla]
                if len(fark) >= 8:
                    return fark[:8]
            if not p:
                return fark
            taban += len(p)//512


def dosyalar(fat):
    sonuc = {}

    def gez(k, on):
        for ad, (kume, boy, dizin) in fat.directory(k).items():
            if ad in ('.', '..'):
                continue
            yol = f'{on}/{ad}'.casefold()
            if dizin:
                sonuc[yol+'/'] = None
                gez(kume, yol)
            else:
                veri = fat.chain(kume)[:boy] if boy else b''
                assert len(veri) == boy, (yol, len(veri), boy)
                sonuc[yol] = veri

    gez(fat.root, '')
    return sonuc


def beklenen(dizinler):
    return {f'/{d}/{ad}'.casefold(): veri for d, ds in dizinler.items() for ad, veri in ds.items()}


def icerir(var, istenen, ad):
    for yol, veri in istenen.items():
        assert yol in var, (ad, 'dosya yok', yol)
        assert var[yol] == veri, (ad, 'içerik farklı', yol)


# --- QEMU ------------------------------------------------------------------

@contextmanager
def ac(w, sistem, usb=None, *, acilis='nvme', ag=(), iz=None):
    """Sistem diski NVMe'dir, `acilis='cubuk'` ise USB bellektir; `iz` verilirse yazmaları kaydedilir."""
    surucu = f'driver=raw,file.driver=file,file.filename={sistem}'
    if iz:
        iz.write_bytes(b'')
        surucu = ('driver=blklogwrites,file.driver=file,'
                  f'file.filename={sistem},log.driver=file,log.filename={iz}')
    bos = w / 'bos.img'
    if not bos.exists():
        imaj(w, 'bos.img', 16384)
    usb_p, bos_p = Parti(usb or bos, 0, 0, 0, b'', 0), Parti(bos, 0, 0, 0, b'', 0)
    aygit = ['-device', 'nvme,serial=dalga12,drive=dsis' + (',bootindex=1' if acilis == 'nvme' else '')]
    if acilis == 'cubuk':
        aygit = ['-device', 'qemu-xhci,id=x', '-device', 'usb-storage,bus=x.0,drive=dsis,bootindex=1']
    diskler = (usb_p, bos_p) if acilis == 'usb' else (bos_p, usb_p)
    with boot(w, *diskler, bos_p, acilis='usb' if acilis == 'usb' else 'nvme', klavye='ps2', xhci=usb is not None, nvme_takili=False,
              ag_aygitlari=ag or ('-nic', 'none'),
              qemu_ek=('-drive', f'if=none,id=dsis,{surucu}', *aygit)) as v:
        yield v


def kapat(c):
    c.expected = c.output()
    c.shutdown()


class Ortam:
    def __init__(self, w, derleyici):
        self.w, self.derleyici = w, derleyici
        self.ana = w / 'ana'
        self.akis = {}
        self.sunucu = None

    def alt(self, ad):
        w = self.w / ad
        shutil.rmtree(w, ignore_errors=True)
        w.mkdir()
        for ad in ('k.elf', 'esp'):
            (w / ad).symlink_to(self.ana / ad)
        return w

    def ag(self):
        return ('-netdev', f'user,id=n0,restrict=on,guestfwd=tcp:{SUNUCU}:80-cmd:nc -N 127.0.0.1 '
                f'{self.sunucu.server_port}', '-device', 'e1000,netdev=n0')

    def hazirla(self, akislar):
        ana = self.ana
        if not (ana / 'k.elf').exists():
            subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
                **os.environ, 'UEFI_DERLEYICI': self.derleyici, 'UEFI_CALISMA_DIZINI': str(ana),
                'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem'})
        self.elf = (ana / 'k.elf').read_bytes()
        aday = ana / 'aday.elf'
        aday.write_bytes(self.elf + b'KEMGU KESINTI v2')
        self.aday = aday.read_bytes()
        ozel, acik = ana / 'paket.key', ana / 'paket.pub'
        indir, ornek = ana / 'indir.elf', ana / 'merhaba.elf'
        if not ornek.exists():
            subprocess.run([sys.executable, '-B', 'tools/codex/dalga41_paket.py', 'anahtar', ozel, acik], check=True)
            derle(self.derleyici, Path('test/kullanici/indir.kem'), indir)
            derle(self.derleyici, Path('test/kullanici/merhaba.kem'), ornek)
        self.ornek = ornek.read_bytes()
        paket = ana / 'paket.kgu'
        paket.unlink(missing_ok=True)
        subprocess.run([sys.executable, '-B', 'tools/guncelleme/paketle.py', '--anahtar', ozel, '--mimari', 'x86_64',
                        '--surum', '2', '--cekirdek', aday, '--uygulama', ornek, paket], check=True)
        self.sunucu = ThreadingHTTPServer(('127.0.0.1', 0), Sunucu)
        self.sunucu.paket = paket.read_bytes()
        threading.Thread(target=self.sunucu.serve_forever, daemon=True).start()

        esp, veri = ana / 'esp-ilk.img', ana / 'usb-veri.fat'
        hazirla_uefi(esp, ana / 'esp/EFI/BOOT/BOOTX64.EFI', ana / 'k.elf', yayinci_anahtari=acik.read_bytes(),
                     guncel_indir=indir.read_bytes(), tani_ayar=b'cekirdek_yuvasi=otomatik\n',
                     esp_yuvalar=((self.elf, kayit(1, len(self.elf), 0, 2)),
                                  (self.elf.ljust(((len(self.elf)+8191)//512)*512, b'\0'),
                                   kayit(1, len(self.elf), 0, 3))))
        dosyali_fat(veri, {})
        self.usb = ana / 'kurulum-usb.img'
        gpt(self.usb, [(esp, 2048, ESP), (veri, 0, DATA)])
        self.kur_kaydet()
        if 'guncelle' in akislar:
            self.guncelle_kaydet()
        for ad, satir in (('geri', GERI), ('degistir', DEGISTIR)):
            if ad in akislar:
                self.geri_kaydet(ad, satir)

    def ekle(self, ad, taban, parcalar, son, komut_iz, sure, bitis=None):
        istekler = [i for yol in parcalar for i in kayit_oku(yol)]
        ilk = sum(i[3] <= komut_iz for i in kayit_oku(parcalar[0]))
        sinama = self.ana / 'yeniden.img'
        uygula(taban, sinama, istekler)
        assert not ayni_mi(sinama, son), (ad, 'yazma kaydı son imajı üretmiyor')
        sinama.unlink()
        if bitis:       # kapanış akışın parçası değil
            istekler = [i for i in istekler if i[3] <= bitis]
        self.akis[ad] = (taban, istekler, ilk, son, sure)
        print(f'KESINTI325 KAYIT {ad}: {len(istekler)} istek, akış {ilk}. istekten başlar, '
              f'{sum(bool(i[2] & FLUSH) for i in istekler)} FLUSH, {sum(len(i[1]) for i in istekler)} bayt, '
              f'komut {sure:.1f} sn', flush=True)

    def kur_kaydet(self):
        w = self.alt('kur-kayit')
        taban = imaj(w, 'bosdisk.img', HEDEF_SEKTOR).disk
        disk, usb, iz = w / 'sistem.img', w / 'usb.img', w / 'iz'
        kopya(taban, disk)
        kopya(self.usb, usb)
        with ac(w, disk, usb, acilis='usb', iz=iz) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            bas, t = iz.stat().st_size, time.monotonic()
            sonuc = komut(c, KUR)
            sure = time.monotonic() - t
            assert b'KUR TAMAM\n' in sonuc, sonuc
            q.call('quit')
            p.wait(timeout=10)
        self.kurulu = disk
        self.ekle('kur', taban, [iz], disk, bas, sure)

    def sistem_kur(self, ad, dizinler, acilis='nvme'):
        """Kullanıcı dosyaları olan kurulu sistem; ilk açılışı temiz biter."""
        w = self.alt(ad)
        disk = w / 'sistem.img'
        if acilis == 'cubuk':
            kopya(self.kurulu, disk)
            veri = bolumler(disk)[3]
        else:
            # `kur` iç diskte yazmaya kapalı bir veri bölümü bırakır (LOOP G770); yazılabilir KEMGU bölümü kullanılır.
            self.ic_bolumler = kurulu_imaj(w, ad=disk.name)
            veri = self.ic_bolumler[1]
        veri_yukle(w, veri, dizinler)
        with ac(w, disk, acilis=acilis) as (q, p, ser):
            kapat(acilis_konsolu(w, q, p, ser))
        return disk

    def guncelle_kaydet(self):
        # Kurulu iç diskte ESP yazmaya kapalıdır (LOOP G770); güncelleme USB'deki kurulu sistemde ölçülür.
        self.dolu = self.sistem_kur('dolu', {**BELGE, **KORU}, 'cubuk')
        w = self.alt('guncelle-kayit')
        disk = w / 'sistem.img'
        kopya(self.dolu, disk)
        izler = [w / 'iz1', w / 'iz2']
        with ac(w, disk, acilis='cubuk', ag=self.ag(), iz=izler[0]) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            assert b'KEMGU EFI ESP A IMI' in ser.read_bytes()
            assert b'AG AYAR OK' in komut(c, AG)
            bas, t = izler[0].stat().st_size, time.monotonic()
            sonuc = komut(c, GUNCELLE)
            sure = time.monotonic() - t
            assert b'GUNCELLE ESP HAZIR 2' in sonuc, sonuc
            kapat(c)
        # Yeni sürümün ilk açılışı (deneme hakkı ve sağlık kaydı) akışın parçasıdır.
        with ac(w, disk, acilis='cubuk', iz=izler[1]) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            assert b'GUNCELLE ESP SAGLIKLI 2' in ser.read_bytes()
            kapat(c)
        # Kurulum iki yuvaya aynı çekirdeği koyar. Yeni çekirdek aynı kümelere düşünce yazılmayan
        # veri fark edilmez; eski yuvanın bu sektörleri tabanda sıfırlanır.
        ayni = 0
        with self.dolu.open('r+b') as f:
            for lba, veri, *_ in [i for yol in izler for i in kayit_oku(yol)]:
                if len(veri) > 32768:
                    f.seek(lba*512)
                    if f.read(len(veri)) == veri:
                        f.seek(lba*512)
                        f.write(bytes(len(veri)))
                        ayni += 1
        print(f'KESINTI325 eski yuvada aynı kalan {ayni} yazma sıfırlandı', flush=True)
        self.ekle('guncelle', self.dolu, izler, disk, bas, sure)

    def geri_kaydet(self, ad, satir):
        if not hasattr(self, 'cubuk'):
            w = self.alt('yedek')
            bos = w / 'bos.fat'
            dosyali_fat(bos, {})
            self.cubuk = w / 'cubuk.img'
            self.cubuk_veri, = gpt(self.cubuk, [(bos, 0, DATA)])
            kaynak = self.sistem_kur('yedek-kaynak', BELGE)
            with ac(w, kaynak, self.cubuk) as (q, p, ser):
                c = acilis_konsolu(w, q, p, ser)
                assert b'HATA' not in komut(c, 'bagla --yazilabilir usb0p1')
                sonuc = komut(c, 'yedekle /diskler/usb0p1/yedek.zip')
                assert b'YEDEK TAMAM' in sonuc, sonuc
                kapat(c)
            arsiv = w / 'yedek.zip'
            arsiv.write_bytes(dosyalar(Fat(self.cubuk_veri.read()))['/yedek.zip'])
            self.arsiv = {}
            with ZipFile(arsiv) as z:
                assert z.testzip() is None
                for g in z.infolist():
                    if g.filename.startswith('ev/') and not g.is_dir():
                        self.arsiv['/'+g.filename[3:].casefold()] = z.read(g)
                print('KESINTI325 ARSIV', z.namelist(), flush=True)
            icerir(self.arsiv, beklenen(BELGE), 'arşiv')
            del self.arsiv['/.gecmis']        # kabuk, geri yüklemeden sonraki komutu da ekler
        eski = dict(KORU)
        if ad == 'degistir':
            eski['resim'] = {'r1.bin': b'eski kisa', 'r4.bin': icerik(5000, 99), 'fazla.txt': b'arsivde yok'}
        taban = self.sistem_kur(f'{ad}-taban', eski)
        w = self.alt(f'{ad}-kayit')
        disk, iz = w / 'sistem.img', w / 'iz'
        kopya(taban, disk)
        with ac(w, disk, self.cubuk, iz=iz) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            bas, t = iz.stat().st_size, time.monotonic()
            sonuc = komut(c, satir)
            sure, bitis = time.monotonic() - t, iz.stat().st_size
            assert b'GERI YUKLE TAMAM' in sonuc, sonuc
            kapat(c)
        self.ekle(ad, taban, [iz], disk, bas, sure, bitis)
        self.geri_denetle(w, ad, disk)

    # --- kesinti ve denetim ------------------------------------------------

    def kes(self, w, ad, tohum, kip, disk):
        """Kesilmiş imajı `disk`e yazar, kesme noktasının açıklamasını döndürür."""
        taban, istekler, ilk, _, sure = self.akis[ad]
        if kip == 'bozma':
            taban, istekler, n = self.boz(ad)
            uygula(taban, disk, istekler[:n])
            return f'BOZMA n={n}/{len(istekler)}'
        r = random.Random(f'{ad}:{tohum}:{kip}')
        if kip == 'dolu':
            return 'kullanılmış disk'
        if kip == 'oldur':
            return self.oldur(w, ad, r, disk, sure)
        # Yarısı bütün akışa, yarısı FLUSH aralıklarına eşit yayılır: kısa ama kritik aralıklar da sınanır.
        sinirlar = [ilk] + [i+1 for i in range(ilk, len(istekler)) if istekler[i][2] & FLUSH] + [len(istekler)]
        if kip == 'kritik':
            n = r.choice(kritik(istekler, ilk))
        elif r.random() < .5:
            n = r.randint(ilk, len(istekler))
        else:
            a = r.randrange(len(sinirlar)-1)
            n = r.randint(sinirlar[a], sinirlar[a+1])
        secili = istekler[:n]
        ek = ''
        if kip == 'onbellek':
            son = max((i+1 for i in range(n) if istekler[i][2] & FLUSH), default=0)
            oran = r.choice((0, .2, .5, .8))
            kalan = []
            for i in secili[son:]:
                lba, veri, bayrak, yer = i
                if bayrak & FUA or r.random() < oran:
                    kalan.append(i)
                elif veri and r.random() < .3:      # sektör sınırında yarım kalan istek
                    k = r.randrange(len(veri)//512+1)
                    kalan.append((lba, veri[:k*512], bayrak, yer))
            ek = f', son FLUSH {son}, kalan {len(kalan)}/{n-son}'
            secili = secili[:son] + kalan
        uygula(taban, disk, secili)
        return f'n={n}/{len(istekler)}{ek}'

    def oldur(self, w, ad, r, disk, sure):
        taban, istekler, ilk, *_ = self.akis[ad]
        kopya(taban, disk)
        usb = None
        if ad == 'kur':
            usb = w / 'usb-kes.img'
            kopya(self.usb, usb)
        elif ad != 'guncelle':
            usb = w / 'usb-kes.img'
            kopya(self.cubuk, usb)
        # Yazma sayısı yoğun bölümü, süre akışın tamamını örnekler.
        sayiyla = r.random() < .6
        hedef = r.randint(1, max(1, sum(bool(i[1]) for i in istekler[ilk:])-1)) if sayiyla else r.uniform(0, sure)
        with ac(w, disk, usb, acilis={'kur': 'usb', 'guncelle': 'cubuk'}.get(ad, 'nvme'),
                ag=self.ag() if ad == 'guncelle' else ()) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            if ad == 'guncelle':
                assert b'AG AYAR OK' in komut(c, AG)

            def yazma():
                return next(v['stats']['wr_operations'] for v in q.call('query-blockstats')
                            if v.get('device') == 'dsis' or v.get('qdev', '').endswith('dsis') or v.get('inserted', {}).get('file') == str(disk))

            bas, yer = yazma(), ser.stat().st_size
            c.input({'kur': KUR, 'guncelle': GUNCELLE, 'geri': GERI, 'degistir': DEGISTIR}[ad])
            t = time.monotonic()
            while cikti(ser, yer) is None and time.monotonic()-t < 120:
                if (yazma()-bas if sayiyla else time.monotonic()-t) >= hedef:
                    break
                time.sleep(.002)
            n, bitti = yazma()-bas, cikti(ser, yer) is not None
            p.kill()
            assert p.wait(timeout=5) == -signal.SIGKILL
        if usb:
            usb.unlink()
        return f'SIGKILL {"yazma" if sayiyla else "süre"} {hedef if sayiyla else round(hedef, 2)}, yazılan {n}' + \
            (', akış bitmişti' if bitti else '')

    def boz(self, ad):
        """Yazma sırası bozulmuş bir kayıt ve kesme noktası. Denetim bunu kırmızı saymalıdır."""
        taban, istekler, ilk, *kalan = self.akis[ad]
        if ad == 'kur':                 # MBR, bölümlerden önce
            k = next(i for i, x in enumerate(istekler) if x[1] and x[0] == 0)
            istekler = [istekler[0], istekler[1], istekler[k], *istekler[2:k], *istekler[k+1:]]
            n = len(istekler)//2
        elif ad == 'guncelle':          # çekirdek, yuva kaydından ve FLUSH'ından sonra
            k = [i for i, x in enumerate(istekler) if i >= ilk and len(x[1]) > 32768]
            assert k, 'çekirdek yazması bulunamadı'
            istekler = [x for i, x in enumerate(istekler) if i not in k] + [istekler[i] for i in k]
            n = len(istekler) - len(k)
        else:                           # etkin günlük başlığı hiç yazılmaz, meta veri yarım kalır
            n = kritik(istekler, ilk)
            n = next(i for i in n if i-4 >= ilk and istekler[i-1][1] and istekler[i-1][1][:4] != b'KGJ1')
            secili = [x for x in istekler[:n] if not (x[1][:4] == b'KGJ1' and x[1][8] == 1)]
            return taban, secili, len(secili)
        return taban, istekler, n

    def dene(self, ad, tohum, kip):
        w = self.alt(f'{ad}-{kip}-{tohum}')
        disk = w / 'sistem.img'
        bas = time.monotonic()
        nokta = '?'
        try:
            nokta = self.kes(w, ad, tohum, kip, disk)
            if kip == 'dolu':
                sonuc = self.dolu_dene(w, ad, disk, tohum, kip)
                print(f'KESINTI325 DOLU OK {sonuc}', flush=True)
                shutil.rmtree(w)
                return sonuc
            kopya(disk, w / 'kesik.img')
            sonuc = {'kur': self.kur_dene, 'guncelle': self.guncelle_dene}.get(ad, self.geri_dene)(w, ad, disk, tohum, kip)
        except Exception as e:      # tek deneme ötekileri durdurmasın; imajı saklanır ve sayılır
            if kip == 'bozma':
                print(f'KESINTI325 BOZMA YAKALANDI {ad} [{nokta}]: {str(e)[:160]}', flush=True)
                shutil.rmtree(w)
                return 'bozma yakalandı'
            print(f'KESINTI325 HATA {ad} {kip} tohum={tohum} [{nokta}]: {type(e).__name__}: {str(e)[-600:]}\n'
                  f'  imaj {w}/kesik.img', flush=True)
            return None
        if kip == 'bozma':
            print(f'KESINTI325 HATA {ad} [{nokta}]: bozma yakalanmadı ({sonuc})', flush=True)
            return None
        if 'akış bitmişti' in nokta:
            sonuc = SONRA
        print(f'KESINTI325 {ad} {kip} tohum={tohum} [{nokta}] {sonuc}, {time.monotonic()-bas:.0f} sn', flush=True)
        shutil.rmtree(w)
        return sonuc

    def kur_dene(self, w, ad, disk, tohum, kip):
        son = self.akis['kur'][3]
        with disk.open('rb') as f:
            mbr = f.read(512)
            f.seek(ISARET*512)
            isaret = f.read(512)
        if mbr[510:] == b'\x55\xaa':
            # Yayımlanmış disk bitmiş kurulumdur: her bayt aynıdır. Yalnız kurulum kaydı silinmemiş olabilir.
            # SIGKILL denemesi kendi kimlik tohumuyla kurar; orada bölüm içerikleri karşılaştırılır.
            fark = icerik_farki(disk, son, isaretli=True) if kip == 'oldur' else ayni_mi(disk, son, {ISARET})
            assert not fark, ('yarım kurulum sağlam görünüyor', fark)
            self.ac_ve_kapat(w, disk)
            return 'tam kurulum açıldı'
        assert mbr == bytes(512), 'yarım MBR'
        if kip == 'kritik' or tohum % 8 == 0:
            self.acilmaz(w, disk)
        surer = isaret[:8] == b'KEMKUR41'
        usb = w / 'usb.img'
        kopya(self.usb, usb)
        with ac(w, disk, usb, acilis='usb') as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            sonuc = komut(c, KUR)
            assert b'KUR TAMAM\n' in sonuc, ('yeniden kurulamadı', sonuc[-300:])
            q.call('quit')
            p.wait(timeout=10)
        usb.unlink()
        fark = icerik_farki(disk, son)
        assert not fark, ('yeniden kurulum farklı', fark)
        if tohum % 4 == 0:
            self.ac_ve_kapat(w, disk)
        return 'kurulum sürdü' if surer else 'baştan kuruldu'

    def dolu_dene(self, w, ad, disk, tohum, kip):
        """Kayıt silinmeden kesilen kurulum kullanılmış, sonra MBR'si silinmiştir. Yarım kurulum sanılıp ezilmemelidir."""
        taban, istekler, *_ = self.akis['kur']
        k = next(i for i, x in enumerate(istekler) if x[1] and x[0] == 0)
        uygula(taban, disk, istekler[:k+1])
        yedek, veri = bolumler(disk)[2:]
        veri_yukle(w, veri, {**BELGE, **KORU})
        son = HEDEF_SEKTOR-33
        bos = w / 'bosveri.img'
        uygula(taban, bos, istekler[:k])
        with bos.open('r+b') as f:      # kurulumun hiç yazmadığı yedek sistem bölümünde tek sektör
            f.seek((yedek.start+9)*512)
            f.write(b'x')
        usb = w / 'usb.img'
        kopya(self.usb, usb)
        for imaj_, silinen in ((disk, ((0, 1),)), (disk, ((0, 34), (son, 33))), (bos, ())):
            with imaj_.open('r+b') as f:
                for lba, n in silinen:
                    f.seek(lba*512)
                    f.write(bytes(n*512))
                f.seek(ISARET*512)
                assert f.read(8) == b'KEMKUR41', 'kurulum kaydı yok; deneme geçersiz'
            ilk = ozet(imaj_)
            with ac(w, imaj_, usb, acilis='usb') as (q, p, ser):
                c = acilis_konsolu(w, q, p, ser)
                for _ in range(2):      # ikinci ret, aygıt durumunun ilk retten sonra korunduğunu da ölçer
                    sonuc = komut(c, KUR)
                    assert b'kur: yarim kurulum veri bolumu dolu' in sonuc, ('dolu disk reddedilmedi', silinen, sonuc[-300:])
                q.call('quit')
                p.wait(timeout=10)
            assert ozet(imaj_) == ilk, ('dolu disk değişti', silinen)
        return 'dolu disk korundu'

    def acilmaz(self, w, disk):
        """Yarım disk tek başına KEMGU açmamalı; firmware kendi kabuğuna düşer."""
        with ac(w, disk) as (q, p, ser):
            wait_for(p, lambda: ser.exists() and (b'Shell>' in ser.read_bytes() or
                                                  b'KEMGU EFI' in ser.read_bytes()), seconds=90)
            assert b'KEMGU EFI' not in ser.read_bytes(), 'yarım sistem açıldı'

    def ac_ve_kapat(self, w, disk):
        with ac(w, disk) as (q, p, ser):
            kapat(acilis_konsolu(w, q, p, ser))
        esp, _, _, veri = bolumler(disk)
        fsck(w, esp, 'esp')
        fsck(w, veri, 'veri')

    def guncelle_dene(self, w, ad, disk, tohum, kip):
        with ac(w, disk, acilis='cubuk', ag=self.ag()) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            seri = ser.read_bytes()
            a, b = b'KEMGU EFI ESP A IMI' in seri, b'KEMGU EFI ESP B IMI' in seri
            assert a != b, ('açılan yuva', a, b)
            assert b'salt okunur' not in c.output(), c.output()[:600]
            sonuc = b''
            if a:
                assert b'AG AYAR OK' in komut(c, AG)
                sonuc = komut(c, GUNCELLE)
                assert b'GUNCELLE ESP HAZIR 2' in sonuc or b'yeniden baslatma bekleniyor' in sonuc, sonuc[-300:]
            kapat(c)
        self.guncelle_denetle(w, disk, (1, 2, 0) if a else (2,))
        if a and tohum % 3 == 0:
            with ac(w, disk, acilis='cubuk') as (q, p, ser):
                c = acilis_konsolu(w, q, p, ser)
                assert b'KEMGU EFI ESP B IMI' in ser.read_bytes(), 'yinelenen güncelleme açılmadı'
                kapat(c)
            self.guncelle_denetle(w, disk, (2,))
        return 'yeni sürüm açıldı' if b else 'eski açıldı, ' + (
            'güncelleme yinelendi' if b'HAZIR 2' in sonuc else 'yeni sürüm bekliyordu')

    def guncelle_denetle(self, w, disk, durumlar):
        esp, sistem, yedek, veri = bolumler(disk)
        ilk = bolumler(self.dolu)
        assert sistem.read() == ilk[1].read() and yedek.read() == ilk[2].read(), 'sistem bölümü değişti'
        fsck(w, esp, 'esp')
        fsck(w, veri, 'veri')
        d = dosyalar(Fat(esp.read()))
        assert d['/efi/kemgu/kern-a.elf'] == self.elf and d['/efi/kemgu/yuva-a.dat'] == kayit(1, len(self.elf), 0, 2)
        b = d['/efi/kemgu/yuva-b.dat']
        uygun = [kayit(2, len(self.aday), 0, 2)] if 2 in durumlar else []
        if 1 in durumlar:
            uygun += [kayit(2, len(self.aday), k, 1) for k in (2, 1, 0)]
        assert b in uygun, ('yuva B kaydı', b[:28].hex())
        kern = d['/efi/kemgu/kern-b.elf']
        assert kern == self.aday.ljust(len(kern), b'\0'), 'yuva B çekirdeği farklı'
        assert d['/efi/kemgu/b/merhaba.elf'] == self.ornek
        assert d['/efi/kemgu/b/program.txt'] == b'MERHABA.ELF\n', d['/efi/kemgu/b/program.txt']
        ilk_esp = dosyalar(Fat(ilk[0].read()))
        for yol, x in ilk_esp.items():
            if not yol.startswith(('/efi/kemgu/yuva-', '/efi/kemgu/kern-', '/efi/kemgu/gunluk', '/efi/kemgu/donanim')):
                assert d.get(yol, 0) == x, ('ESP dosyası değişti', yol)
        icerir(dosyalar(Fat(veri.read())), beklenen({**BELGE, **KORU}), 'kullanıcı dosyası')

    def geri_dene(self, w, ad, disk, tohum, kip):
        usb = w / 'usb.img'
        kopya(self.cubuk, usb)
        with ac(w, disk, usb) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            assert b'salt okunur: ' not in c.output(), c.output()[:600]
            onarim = b'FAT32 GUNLUK ONARILDI' in ser.read_bytes()
            sonuc = komut(c, GERI if ad == 'geri' else DEGISTIR)
            assert b'GERI YUKLE TAMAM' in sonuc, ('geri yükleme yinelenemedi', sonuc[-300:])
            kapat(c)
        self.geri_denetle(w, ad, disk)
        return 'yinelendi' + (', günlük onarıldı' if onarim else '')

    def geri_denetle(self, w, ad, disk):
        esp, veri = (replace(b, disk=disk) for b in self.ic_bolumler)
        fsck(w, esp, 'esp')
        fsck(w, veri, 'veri')
        fat = Fat(veri.read())
        fat.verify_info()
        d = dosyalar(fat)
        icerir(d, self.arsiv, 'arşiv dosyası')
        icerir(d, beklenen(KORU), 'kullanıcı dosyası')
        fazla = {y for y in d if y.startswith(('/belge/', '/resim/')) and not y.endswith('/')} - set(self.arsiv)
        assert fazla == ({'/resim/fazla.txt'} if ad == 'degistir' else set()), fazla


def icerik_farki(disk, son, isaretli=False):
    """Kimlik tohumu farklı olabilen iki kurulumun bölüm içerikleri."""
    fark = []
    for i, (x, y) in enumerate(zip(bolumler(disk), bolumler(son), strict=True)):
        if (x.start, x.count) != (y.start, y.count):
            return [f'bölüm {i+1} yeri']
        if i < 3:
            if x.read() != y.read():
                fark.append(f'bölüm {i+1}')
            continue
        a, b = bytearray(x.read()), bytearray(y.read())
        for v in (a, b):                # birim seri numarası kurulum kimliğinden gelir
            for s in (0, 6):
                v[s*512+67:s*512+71] = bytes(4)
        if a != b:
            fark.append(f'bölüm {i+1}')
    with disk.open('rb') as f:
        f.seek(ISARET*512)
        if not isaretli and f.read(512) != bytes(512):
            fark.append('kurulum kaydı duruyor')
    return fark


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('derleyici')
    p.add_argument('--adet', type=int, help='akış başına kesinti; verilmezse kısa sabit küme')
    p.add_argument('--tohum', type=int, default=325000)
    p.add_argument('--isci', type=int, default=3)
    p.add_argument('--akis', choices=AKISLAR, action='append')
    p.add_argument('--kip', choices=(*KIPLER, 'bozma', 'dolu'), action='append')
    p.add_argument('--dizin', type=Path, help='çalışma dizini; `ana` altındaki derleme yeniden kullanılır')
    a = p.parse_args()
    if not 1 <= a.isci <= 6:
        p.error('bir ile altı arasında işçi gerekli')
    if shutil.which('fsck.fat') is None:        # ortak `fsck` yardımcısı araç yokken yalnız yazı basıp geçer
        p.error('fsck.fat gerekli')
    if a.kip and 'dolu' in a.kip and a.akis != ['kur']:
        p.error('dolu kipi yalnız `--akis kur` ile koşar')
    akislar = a.akis or list(AKISLAR)
    Path('build').mkdir(exist_ok=True)
    kok = (a.dizin or Path(tempfile.mkdtemp(prefix='kes-', dir='build'))).resolve()
    (kok / 'ana').mkdir(parents=True, exist_ok=True)
    o = Ortam(kok, a.derleyici)
    o.hazirla(akislar)
    isler = []
    for ad in akislar:
        if a.adet:
            kipler = a.kip or KIPLER
            isler += [(ad, a.tohum+i, kipler[i % len(kipler)]) for i in range(a.adet)]
        else:
            isler += KISA[ad]
    random.Random(a.tohum).shuffle(isler)
    bas = time.monotonic()
    with ThreadPoolExecutor(max_workers=a.isci) as havuz:
        sonuclar = list(havuz.map(lambda i: o.dene(*i), isler))
    hata = 0
    for ad in akislar:
        hata += sum(s is None for i, s in zip(isler, sonuclar, strict=True) if i[0] == ad and i[2] in ('bozma', 'dolu'))
        bu = [s for i, s in zip(isler, sonuclar, strict=True) if i[0] == ad and i[2] not in ('bozma', 'dolu')]
        sonra = bu.count(SONRA)         # kesinti değil; sınıra katılmaz
        bu = [s for s in bu if s != SONRA]
        if not bu:
            if sonra:                   # hiç kesinti ölçülmedi: yeşil sayılmaz
                hata += 1
                print(f'KESINTI325 KIRMIZI {ad}: bütün denemeler akış bittikten sonra kesildi', flush=True)
            continue
        kotu = bu.count(None)
        hata += kotu
        dagilim = {s: bu.count(s) for s in sorted({s for s in bu if s})}
        sinir = f', %95 üst sınır {300/len(bu):.2f}%' if not kotu else ''
        print(f'KESINTI325 {"OK" if not kotu else "KIRMIZI"} {ad}: {len(bu)} kesinti, hata={kotu}{sinir}, {dagilim}, {SONRA}={sonra}', flush=True)
    print(f'KESINTI325 BITTI {len(isler)} kesinti, hata={hata}, tohum={a.tohum}, {time.monotonic()-bas:.0f} sn', flush=True)
    o.sunucu.shutdown()
    if hata:
        sys.exit(1)
    if a.dizin is None:
        shutil.rmtree(kok)


# Kısa küme: (akış, tohum, kip). Kayıt uzunluğu değişse de noktalar akışa yayılı kalır. `bozma` kırmızı vermelidir.
KISA = {ad: [(ad, 325000+i, kip) for i, kip in enumerate(('sira', 'onbellek', 'kritik', 'kritik', 'oldur', 'bozma'))]
        for ad in AKISLAR}
KISA['kur'].append(('kur', 325000, 'dolu'))                 # kullanılmış disk ezilmez (D-1783)
KISA['guncelle'].append(('guncelle', 101, 'onbellek'))      # ESP günlüğü açıkken kesinti (D-1766)


if __name__ == '__main__':
    main()
