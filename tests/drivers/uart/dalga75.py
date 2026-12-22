"""H5. İmzalı PXE, seri kabuk ve QMP ile bağımsız sayaç ölçümü."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import os
from threading import Event
from pathlib import Path
import re
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from dalga73_pxe import derle, pxe, qemu_pty, SeriKosucu, uret
from dalga12_imaj import DATA, gpt
from ramdisk import oku
from kapi_denetle import denetle as kapi_denetle
from bekle import bekle
from usb_hub_kahin import hmp_agaci
from dayanim_ag import istemci
from dayanim_olcut import KISA, cozumle, denetle
from surec_elf import derle as elf


class Bellek:
    def __init__(self, w, q):
        self.yol = w/'ornek.bin'
        self.q = q
        tablo = subprocess.check_output(['nm', '-n', w/'k.elf'], text=True)
        self.adres = {s[2]: int(s[0], 16) for s in map(str.split, tablo.splitlines()) if len(s) == 3}

    def oku(self, adres, boy):
        self.q.call('pmemsave', dict(val=adres, size=boy, filename=str(self.yol)))
        veri = self.yol.read_bytes()
        assert len(veri) == boy
        return veri

    def sayi(self, ad, boy=8):
        return int.from_bytes(self.oku(self.adres[ad], boy), 'little')

    def dogrula(self, ornek):
        # Kabuk boşta, liste ile üst sınırı aynı anda dondur.
        self.q.call('stop')
        try:
            # Çalışan süreç bir sonraki dilimde tahsis yapabilir. Çekirdek
            # karşılaştırması için ayrı iki boşta an ve yük sonunu kullan.
            if not ornek.surec:
                alt = self.adres['__heap_start']
                ust = self.sayi('kem_bump')
                blok = self.sayi('kem_bos')
                kullanilan = ust-alt
                gorulen = set()
                while blok:
                    assert alt <= blok <= ust-16 and blok not in gorulen
                    gorulen.add(blok)
                    boy, blok = struct.unpack('<QQ', self.oku(blok, 16))
                    assert 0 < boy <= kullanilan
                    kullanilan -= boy
                assert ornek[1] == kullanilan > 0, (ornek, kullanilan)
            # Sekiz süreç kaydı, durum +160 ve ELF girişi +256.
            tablo = self.oku(self.adres['kdl_dilim_tablo'], 8*272)
            girisler = [struct.unpack_from('<Q', tablo, i+256)[0] for i in range(0, len(tablo), 272)
                        if struct.unpack_from('<Q', tablo, i+160)[0] not in (0, 3, 4)]
            assert ornek[2:4] == (sum(978944 if g < 0x54200000 else 8 << 20 for g in girisler),
                                  len(girisler)), ornek
            assert ornek[4:6] == (self.sayi('ag_tcp_etkin', 4), self.sayi('ag_tcp_bitti'))
            assert ornek[6] == 0
        finally:
            self.q.call('cont')


def sayac(s, m):
    assert b'dayanim <sn>' in s.komut('yardim dayanim')
    for arg in ('', '0', '-1', '86401', '1x', '9223372036854775808'):
        assert b'HATA dayanim ' in s.komut('dayanim '+arg)
    assert b'dayanim saniye 1\n' in s.komut('dayanim 1')
    once = 0
    for _ in range(2):
        s.sonraki()
        ornek = s.ornekler[-1]
        assert not once or 1000 <= ornek[0]-once <= 1200, (once, ornek)
        once = ornek[0]
        assert 0 <= m.sayi('kem_tik')*10-once < 500, ornek
        m.dogrula(ornek)
    # Canlı bir ELF ile sıfırdan farklı eşlemeyi de QMP'den doğrula.
    cevap(s, 'baslat /mnt/agram/hesap.elf uzun &', b'pid=1\n')
    s.sonraki()
    o = s.ornekler[-1]
    assert o.surec == 1 and o.kullanici_heap == 8 << 20, o
    m.dogrula(o)
    cevap(s, 'sonlandir 1')
    cevap(s, 'bekle 1', b'pid=1 SONLANDIRILDI:')
    assert b'dayanim durdu\n' in s.komut('dayanim dur')
    son = m.sayi('kem_tik') + 120
    bekle('durdurma sonrası bir dönem', lambda: m.sayi('kem_tik') >= son, aralik=.05)
    assert b'DAYANIM ' not in s.komut('echo durdu')
    print('Boşta sayaçlar, süre, dur ve QMP OK', ornek, flush=True)


def cevap(s, komut, beklenen=b'', silindi=False):
    veri = s.komut(komut, sure=15)
    if beklenen not in veri or (not silindi and b'HATA ' in veri):
        raise AssertionError((komut, beklenen, veri[-180:]))
    return veri


def tur(s, i):
    # Her seferinde yeni veri. Ön planda dönüş ve çıkış kodu beklenir.
    damga = f'tur{i:08d}'
    cikti = cevap(s, 'calistir /mnt/agram/is.elf '+damga, f'\n/mnt/agram/is.elf\n{damga}\n'.encode())
    assert re.search(rb'\[is.elf pid=[1-9][0-9]* cikis=2\]\n', cikti), cikti[-150:]
    cevap(s, 'yaz /mnt/agram/t.txt '+damga)
    cevap(s, 'cat /mnt/agram/t.txt', f'\n{damga}\n'.encode())
    cevap(s, 'sil /mnt/agram/t.txt')
    cevap(s, 'cat /mnt/agram/t.txt', b'\nHATA bulunamadi\n', silindi=True)


class Kayit(SeriKosucu):
    """24 saatte komut düzenleyicisinin tüm ANSI ekosunu diske yazma."""
    def __init__(self, hedef):
        super().__init__(hedef, None)
        self.kalan = b''
        self.ornekler = []

    def kaydet(self, yon, veri):
        if yon != 'al':
            return
        *satirlar, self.kalan = (self.kalan+veri).split(b'\n')
        for satir in satirlar:
            if satir.startswith(b'DAYANIM'):
                self.ornekler.append(cozumle(satir+b'\n'))
            if b'PANIK:' in satir or b'KEMGU EFI GIRIS' in satir and self.ornekler:
                raise ValueError('panik veya yeniden açılış')

    def sonraki(self):
        self.bekle(b'DAYANIM ', 15)
        self.bekle(b'\n', 5)


def klavye_turu(s, m):
    # Önce QEMU ağacındaki portu, ardından konuğun seçimini doğrula.
    q = m.q

    def secim(tak):
        bekle('Hub 1.1 klavye', lambda: hmp_agaci(q).get((1, 1)),
              lambda sinif: sinif == (3 if tak else None))
        bekle('Konuk HID seçimi', lambda: m.sayi('kl_hid_indeksi', 4),
              lambda indeks: (indeks < 0x80000000) == tak)

    secim(True)
    q.call('device_del', {'id': 'ilk'})
    secim(False)
    cevap(s, 'echo ayrildi', b'\nayrildi\n')
    q.call('device_add', {'driver': 'usb-kbd', 'id': 'ikinci', 'bus': 'x.0', 'port': '1.1'})
    secim(True)
    # Yeni aygıttan gelen basma ve bırakma raporları tüketilmeden
    # sonraki tuşu gönderme. Seri komut yolunu burada kullanma.
    for ad in ('e', 'c', 'h', 'o', 'spc', 'u', 's', 'b', 'ret'):
        for bas in (True, False):
            once = m.sayi('kl_rapor_sayisi')
            q.call('input-send-event', {'events': [dict(type='key', data=dict(
                down=bas, key=dict(type='qcode', data=ad)))]})
            bekle('USB raporu '+ad, lambda: m.sayi('kl_rapor_sayisi') > once, aralik=.002)
    veri = s.bekle(sure=15)
    assert b'usb' in veri.splitlines() and b'HATA' not in veri, veri[-240:]
    print('H5 USB çıkar-tak ve ilk yankı OK', flush=True)


def yuk(s, m, sure):
    q = m.q
    ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
    port, = re.findall(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9001\b', ag)
    cevap(s, 'ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK\n')
    cevap(s, 'ag tcp dinle', b'TCP dinle 9001\n')
    s.ornekler.clear()
    cevap(s, 'dayanim 1', b'dayanim saniye 1\n')
    dur = Event()
    i = 0
    with ThreadPoolExecutor(1) as havuz:
        islem = havuz.submit(istemci, '127.0.0.1', int(port), dur)
        try:
            while len(s.ornekler) < sure:
                if islem.done():
                    islem.result()
                    raise ValueError('istemci erken durdu')
                if i == 1:
                    klavye_turu(s, m)
                tur(s, i)
                s.sonraki()
                i += 1
        finally:
            dur.set()
        adet = islem.result()
    # EOF dönüşünden sonra son FIN onayı da konağa ulaşsın.
    bekle('TCP kapanışları', lambda: m.sayi('ag_tcp_bitti') == adet and m.sayi('ag_tcp_etkin', 4) == 0)
    s.sonraki()
    son = s.ornekler[-1]
    assert son.tcp_biten == adet >= i and not son.tcp_acik, (son, adet, i)
    assert not son.surec and not son.kullanici_heap, son
    m.dogrula(son)
    cevap(s, 'dayanim dur', b'dayanim durdu\n')
    cevap(s, 'echo yasiyor', b'\nyasiyor\n')
    print(f'tur={i}', denetle(s.ornekler), flush=True)


def kos(w, c, sure=KISA):
    derle(w, c)
    deney(w, c, sure)


def acilis_kapisi(acilis):
    satirlar = acilis.splitlines(keepends=True)
    rapor = kapi_denetle(satirlar, qemu=True)
    print('PXE', rapor.ozet(), flush=True)
    assert not rapor.eksik and not rapor.yasak, rapor.ozet()
    # Canlı kaydın iki kopyasında farklı ret nedenlerini ayrı doğrula.
    eksik = kapi_denetle((s for s in satirlar if not s.startswith(b'RAMDISK bagli ')), qemu=True)
    assert len(eksik.eksik) == 1 and 'RAMDISK' in eksik.eksik[0] and not eksik.yasak
    yasak = kapi_denetle([*satirlar, b'PANIK: deneme\n'], qemu=True)
    assert len(yasak.yasak) == 1 and not yasak.eksik


def deney(w, c, sure):
    rd = w/'rd'
    rd.mkdir()
    elf('build/'+c, Path('test/kullanici/merhaba.kem'), rd/'is.elf')
    elf('build/'+c, Path('test/kullanici/hesap.kem'), rd/'hesap.elf')
    (w/'test.key').write_bytes(os.urandom(32))
    uret(w/'k.elf', w/'tftp', w/'test.key', 3, '10.0.2.2', c, ramdisk=rd)
    # Disksiz açılış kabuğun disk hatası üretmesine yol açar. G6 gibi
    # NVMe tak, iş yükünü yine yalnız /mnt/agram üzerinde çalıştır.
    (w/'bos').mkdir()
    (w/'bos.fat').write_bytes(oku(w/'bos'))
    gpt(w/'nvme.img', [(w/'bos.fat', 0, DATA)])
    a = pxe(w, w/'tftp') + ['-no-reboot',
        '-drive', f'if=none,file={w}/nvme.img,format=raw,id=n',
        '-device', 'nvme,drive=n,serial=K75',
        '-device', 'usb-hub,id=hub,bus=x.0,port=1,ports=4,port-power=on',
        '-device', 'usb-kbd,id=ilk,bus=x.0,port=1.1']
    a[a.index('-netdev')+1] += ',hostfwd=tcp:127.0.0.1:0-:9001'
    with qemu_pty(w, a) as (_, q, h), Kayit(h) as s:
        q.call('cont')
        acilis = s.bekle(sure=150)
        assert acilis.count(b'KEMGU EFI GIRIS') == 1
        assert b'RAMDISK bagli /mnt/agram yazilabilir' in acilis
        acilis_kapisi(acilis)
        m = Bellek(w, q)
        sayac(s, m)
        yuk(s, m, sure)
    print('H5', c, 'OK', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sure', type=int, default=KISA, help='en az 32 konuk saniyesi')
    args = ap.parse_args()
    if args.sure < KISA:
        ap.error('süre kısa kapıdan az olamaz')
    if not shutil.which('qemu-system-x86_64') or not Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists():
        print('ATLANDI (QEMU veya OVMF yok)')
    else:
        with TemporaryDirectory(dir='build', prefix='dayanim-') as tmp:
            with ThreadPoolExecutor(max_workers=2) as havuz:
                isler = [havuz.submit(kos, Path(tmp).resolve()/c, c, args.sure) for c in ('kemgu', 'codegen')]
                for islem in isler:
                    islem.result()
