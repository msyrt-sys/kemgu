"""Tek açılışta yüz dilim. Disk ve sunucu her koşuya özeldir."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import re
from signal import SIGALRM, alarm, signal
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import sleep
from unittest.mock import patch

from denetim import boz, denetle, durgun

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, bekle, degis, m, oku
from dalga42_saglam_kahin import anlik_bellek, semboller, bolge_kullanimi
from dalga35_arm_omur_kahin import canli
from yigin105 import tek_is, kullanici_canli, kullanici_okuyucu
from smp_kahin import sayac, arm_soket_bos
from masa100 import kullanilabilir
import surec_imaj

D = Path(__file__).resolve().parent
IMG = Path('build/kem_os.img').resolve()


def kaynak(s):
    yer = 'değişken son_girdi: tam64=sis_tik();'
    s = degis(s, yer, yer+'''
    değişken adim284: tam64=0;
    değişken tur284: tam64=0;
    değişken komut284: tam64=0;
    değişken bitti284: mantıksal=yanlış;
    bildirimler=0;
    // Ölçümün kendi dizgileri ilk örnekten önce hazır olsun.
    değişken yazi284: tam64=kag_ayir(32);
    eğer yazi284==0 { ver 80; }
    değişken sayilar284: Dizi<metin> = [];
    değişken adresler284: Dizi<metin> = [];
    değişken yollar284: Dizi<metin> = [];
    değişken indir284: Dizi<metin> = [];
    iken tur284<102 {
        değişken n: metin=tam_metin(tur284);
        değişken url: metin=metin_birlestir("http://10.0.2.100/",n);
        dizi_ekle(sayilar284,n); dizi_ekle(adresler284,url);
        dizi_ekle(yollar284,metin_birlestir(metin_birlestir("/ev/is/n",n),".txt"));
        dizi_ekle(indir284,metin_birlestir(metin_birlestir(metin_birlestir("indir ",url),".bin /ev/is/i"),metin_birlestir(n,".bin")));
        tur284=tur284+1;
    }
    tur284=0;
    ''')
    s = degis(s, 'eğer m.giris>0 {', 'm.giris=0; eğer m.giris>0 {')
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    s = degis(s, 'eğer t.indirme_bitti {', 'eğer t.indirme_bitti { bitti284=doğru;')
    yer = 'term_komut_bolgeli(&değişken t,s,is);'
    s = degis(s, yer, yer+' eğer kag_esit(s,"pwd") veya kag_esit(s,"echo gun") { komut284=komut284+1; }')
    ac = oku(Path('tests/qemu/cizim135.kem.in'))
    ac = ac[ac.index('            eğer ac135!=0'):]
    ac = degis(ac, 'sira135=sira135+1;', 'adim284=adim284+1;')
    ek = oku(D/'gun.kem.in')
    return degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', ek+ac)


def derle(w, arm, yol):
    p = w/'masaustu.kem'
    p.write_text(kaynak(oku(yol)), encoding='utf-8', newline='')
    for dosya in (p, Path('test/kullanici/indir.kem')):
        m.derle('build/codegen', dosya, w/(dosya.stem+'.elf'), arm=arm)


def govde(yol):
    if yol.endswith('.bin'):
        return yol.encode()+bytes(range(256))
    return f'<title>{yol[1:]}</title><p>Günlük {yol}</p>'.encode()


class Sunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.istek.append(self.path)
        veri = govde(self.path)
        self.send_response(200)
        self.send_header('Content-Type', 'application/octet-stream' if self.path.endswith('.bin')
                         else 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def log_message(self, *_):
        pass


@contextmanager
def yerel(arm):
    with HTTPServer(('127.0.0.1', 0), Sunucu) as srv:
        srv.istek = []
        isci = Thread(target=srv.serve_forever, daemon=True)
        isci.start()
        try:
            yon = f'guestfwd=tcp:10.0.2.100:80-cmd:nc -N 127.0.0.1 {srv.server_port}'
            aygit = 'virtio-net-device' if arm else 'e1000'
            yield srv.istek, ('-netdev', 'user,id=n0,restrict=on,ipv6=off,'+yon,
                              '-device', aygit+',netdev=n0')
        finally:
            srv.shutdown()
            isci.join()


def arm_ornek(c, sim):
    c.hazir()
    surec, fd, soket = m.arm_kaynak(c)
    c.q.call('stop')
    try:
        r = tek_is(c.q, c.w, c.sim)
        dolu = kullanici_canli(c.q, c.w, r, sim)
        cekirdek = canli(c.q, c.w, c.sim)
        oku = kullanici_okuyucu(c.q, c.w, r)
        alan = bolge_kullanimi(oku, sim['kem_global_bolge'])
        sk = sayac(c.q, c.w, c.sim['sk_alan'])
        tablo = m.bellek(c.q, c.w, sk, 32*1024) if sk else bytes(32*1024)
        tcp = sum(bool(struct.unpack_from('<Q', tablo, i*1024)[0]) for i in range(32))
        bos = c.bos()
        # AEL, süreç sayfalarını ve dokuz tablo çerçevesini ayrı tutar.
        assert bos + sayac(c.q, c.w, r+136) + 9 == 3584, ('çerçeve', bos)
        return dolu, surec, fd, soket, alan, bos, cekirdek, tcp
    finally:
        c.q.call('cont')


def pc_derle(w):
    # Yalnız geçici ELF'te Dalga 105'in FD tablosunu bul. Her yuvanın
    # sabit adresini açılışta bir kez al, örnek sırasında kod çalıştırma.
    p = w/m.CEKIRDEK.name
    yer = 'değişken depo: tam64 = ksv_fd_deposu(fdt);'
    s = degis(oku(m.CEKIRDEK), yer, yer+' bm_yaz(kd_tamsayi("FD284",depo));')
    p.write_text(s, encoding='utf-8', newline='')
    m.cekirdek_derle(w, 'build/codegen', p)


def pc_ornek(c, sim):
    adresler = list(map(int, re.findall(rb'FD284 (\d+)\n', c.ser.read_bytes())))
    assert len(set(adresler)) == len(adresler) == 8, adresler

    def ek():
        tablo = c.mem(c.symbols['kdl_dilim_tablo'], 8*272)
        etkin = [i for i in range(8) if struct.unpack_from('<Q', tablo, i*272+160)[0] == 7]
        yuva, = etkin
        # KsvFd (Dalga 105), açık biti +8, KabukYol.indeks +16.
        fd = c.mem(adresler[yuva], 16*56)
        turler = [struct.unpack_from('<i', fd, i*56+16)[0] for i in range(3, 16) if fd[i*56+8]]
        sk = c.sayi('sk_alan')
        tcp = sum(bool(int.from_bytes(c.mem(sk+i*53248, 8), 'little')) for i in range(32)) if sk else 0
        return len(turler), turler.count(-5), tcp, kullanilabilir(c, 0)

    b = bekle('HLT ve olay bekleyen masaüstü',
              lambda: anlik_bellek(c, sim, bos_cekirdek=True, ek_ornek=ek),
              sure=15, surec=c.p)
    return b[3], 1, b[7], b[8], b[4], b[1]+b[10], b[6], b[9]


def islet(w, arm, seri, c, adet):
    sim = semboller(w/'masaustu.elf')
    satirlar = []
    bosluk = []

    def oku_seri():
        ham = seri.read_bytes().split(b'GIRIS yon\n' if arm else b'KABUK_HAZIR\n', 1)[-1]
        if b'PANIK' in ham or b'HATA284' in ham or b'cikis=' in ham.split(b'ORNEK284')[-1]:
            raise AssertionError(ham[-400:])
        return ham

    try:
        for i in range(adet+1):
            desen = rb'ORNEK284 %d (\d+) (\d+) (\d+)\n' % i
            ham = bekle(f'dilim {i}', oku_seri, lambda b: re.search(desen, b),
                        surec=c.p, sure=30, tavan=60)
            pencere, surec, komut = map(int, re.search(desen, ham).groups())
            deger = arm_ornek(c, sim) if arm else pc_ornek(c, sim)
            assert surec == deger[1] and komut == 10*i, (surec, komut, deger)
            satir = (i-2, *deger[:4], pencere, *deger[4:])
            print('GUN284', *satir, flush=True)
            satirlar.append(satir)
            if i in (2, adet):
                # İki uçta da TCP kapanışlarını bekle. Sürecin kendisi açık.
                son = deger
                if arm:
                    arm_soket_bos(c.q, c.w, c.sim, c.p)
                    son = arm_ornek(c, sim)
                    assert son[:6] == deger[:6], son
                print('DURGUN284', i-2, *son)
                # QMP çekirdeği bir ayırmanın ortasında durdurabilir. Kalıcı artış her örnekte görünür.
                en_az = son[-2]
                for _ in range(6):
                    sleep(.05)
                    yeni = (arm_ornek if arm else pc_ornek)(c, sim)[-2]
                    if yeni != en_az:
                        print('GECICI284', en_az, yeni, flush=True)
                    en_az = min(en_az, yeni)
                bosluk.append((en_az, son[-1]))
            c.vurus('ret' if i < adet else 'esc')
        ham = bekle('bitiş', seri.read_bytes, lambda b: b'BITTI284\n' in b, surec=c.p)
        assert ham.count(b'ORNEK284 ') == adet+1 and ham.count(b'BITTI284\n') == 1
        if arm:
            bekle('çerçevelerin iadesi', c.bos, lambda n: n == 3584, surec=c.p)
            arm_soket_bos(c.q, c.w, c.sim, c.p)
            print('ARM iade OK, 3584 çerçeve, 0 soket')
        else:
            bekle('PC çıkış', seri.read_bytes, lambda b: b'cikis=0]\nKABUK_HAZIR\n' in b, surec=c.p)
        durgun(*bosluk)
        return satirlar
    except Exception:
        print(seri.read_bytes()[-450:].decode('utf-8', errors='replace'))
        raise


def kos(w, arm, adet, yol):
    derle(w, arm, yol)
    veri = {'is': {f'n{i}.txt': b'not' for i in range(adet)},
            'bin': {'indir.elf': (w/'indir.elf').read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    veri.setdefault('bin' if arm else '', {})['masaustu.elf'] = (w/'masaustu.elf').read_bytes()
    ek = []
    if adet == 102:
        subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC',
                        D/'saat.c', '-o', w/'say.so'], check=True)
        ek = ['-plugin', f'{w}/say.so,an={w}/an']
    with yerel(arm) as (istek, ag):
        if arm:
            disk = m.disk_kur(w, veri, yonetici=True)
            vm = m.kabuk_ac(w/'q', IMG, True, disk=disk, ek=(*m.EK, '-no-reboot', *ek), ag=ag)
        else:
            pc_derle(w)
            hazirla = partial(surec_imaj.hazirla_uefi, guncel_indir=veri.pop('bin')['indir.elf'])
            with patch.object(surec_imaj, 'hazirla_uefi', hazirla):
                disk, bolum = m.kurulu_imaj(w)
            sata = m.imaj(w, 'sata.img', 32*2048)
            m.veri_yukle(w, bolum, veri)
            vm = m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ag},
                        smp=1, gop_coz=(1280, 800), qemu_ek=ek)
        with vm as oturum:
            if arm:
                kabuk, q, _ = oturum
                c = m.Tablet(w, kabuk, q, IMG)
                seri = kabuk.seri
                m.yonetici_giris(kabuk)
            else:
                q, proc, seri = oturum
                c = m.acilis_konsolu(w, q, proc, seri)
                c.input('baslat /ev/masaustu.elf oturum')
            assert len(q.call('query-cpus-fast')) == 1
            assert not q.call('query-kvm')['enabled']
            sat = islet(w, arm, seri, c, adet)
    if ek:
        from hiz import rapor
        rapor((w/'an').read_bytes())
    fat = m.veri_fat(disk) if arm else m.Fat(bolum.read())
    fat.verify_info()
    adlar = {a.lower(): a for a in fat.get('/IS')}
    beklenen = []
    for i in range(adet):
        beklenen.append(f'/{i}')
        assert fat.get('/IS/'+adlar[f'n{i}.txt']) == b'anot', i
        if i%2 == 0:
            beklenen.append(f'/{i}.bin')
            assert fat.get('/IS/'+adlar[f'i{i}.bin']) == govde(beklenen[-1]), i
    assert istek == beklenen, istek
    print('FAT ve HTTP OK', len(istek))
    denetle(sat, adet-2)
    boz(sat, adet-2)


def sure_doldu(*_):
    raise TimeoutError('İş günü yirmi dakikayı aştı')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    p = argparse.ArgumentParser()
    p.add_argument('--x86', action='store_true')
    p.add_argument('--tam', action='store_true')
    p.add_argument('--kaynak', type=Path, default=KAYNAK)
    a = p.parse_args()
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    signal(SIGALRM, sure_doldu)
    alarm(1200)
    with TemporaryDirectory(dir='build', prefix='g284-') as td:
        kos(Path(td).resolve(), not a.x86, 102 if a.tam else 6, a.kaynak)
