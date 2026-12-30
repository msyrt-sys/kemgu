"""Gerçek masaüstünde QMP → aygıt → olay çağrısı → satır düzenleyicisi."""
import argparse
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from bekle import BeklemeAsimi, bekle
from ekran135 import KAYNAK, bellek_bekle, m
from smp_kahin import sayac, semboller


def kaynak():
    s = KAYNAK.read_text(encoding='utf-8')

    def ekle(yer, ek):
        nonlocal s
        assert s.count(yer) == 1, yer
        s = s.replace(yer, ek+yer)

    ekle('    değişken guc_menu: MasaMenu=menu;', '''
    değişken bas141: tam32=0;
    değişken birak141: tam32=0;
    değişken yaz141: tam32=0;
    değişken hata141: tam32=0;
    değişken son141: tam32= -1;
''')
    ekle('        eğer tur==1 veya tur==2 { son_girdi=sis_tik(); }', '''
        eğer tur==1 ve sis_alan(olay,1)==66 ve sis_alan(olay,3)==0 {
            bas141=0; birak141=0; yaz141=0; hata141=0; son141=0;
            kag_satir("YUK141");
            değişken i141: tam32=0;
            iken i141<3 {
                masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
                eğer değil masa_arka_ciz(&değişken h,&m,baglam) { ver 33; }
                i141=i141+1;
            }
        }
        eğer tur==1 ve (sis_alan(olay,1)==30 veya sis_alan(olay,1)==14) {
            değişken kod141: tam64=30;
            eğer ((bas141+birak141)/2)%2==1 { kod141=14; }
            eğer sis_alan(olay,1)!=kod141 veya sis_alan(olay,3)!=((1+bas141+birak141)%2) olarak tam64 {
                hata141=hata141+1;
            }
            eğer sis_alan(olay,3)==1 { bas141=bas141+1; } değilse { birak141=birak141+1; }
        }
        eğer tur==0 ve bas141+birak141!=son141 {
            son141=bas141+birak141;
            sis_metin("SAY141");
            için v: [bas141,birak141,yaz141,hata141] { sis_metin(" "); sis_metin(tam_metin(v olarak tam64)); }
            kag_satir(" son");
        }
''')
    ekle('                eğer değil tam_kare ve h.taban!=0 ve t.iskelet {', '''
                eğer kod==30 veya kod==14 {
                    yaz141=yaz141+1;
                    eğer t.duzen.imlec!=yaz141%2 { hata141=hata141+1; }
                }
''')
    ekle('        eğer tur==1 veya tur==2 { son_girdi=sis_tik(); }',
         Path(__file__).with_name('ekran141.kem.in').read_text(encoding='utf-8'))
    return s


def olaylar(n):
    return [dict(type='key', data=dict(down=b, key=dict(type='qcode', data=k)))
            for k in ['a', 'backspace']*(n//2) for b in (True, False)]


def dene(w, q, p, ser, aygit, ham):
    arm = aygit == 'arm'
    sim = semboller(Path('build/kem_os.elf') if arm else w/'k.elf')

    def oku(ad, boy=8):
        return sayac(q, w, sim[ad] if isinstance(ad, str) else ad, boy)

    def say():
        if arm:
            b = (oku('avk_sahip')+4095) & -4096
            return (oku(b+1282, 2), oku(b+1026, 2)-64,
                    *(oku(b+i) for i in (3072, 3080, 3088, 3096)))
        if aygit == 'usb':
            return (oku('kl_rapor_sayisi'),)
        b = oku('ps2_irq_klavye')
        return (oku(b+8), oku(b), oku(b+16), oku(b+1056), oku(b+1048),
                oku('ps2_irq1_sayi'))

    def yolla(xs):
        q.call('input-send-event', {'events': xs})

    for n in (20, 200, 2000):
        konum = ser.stat().st_size
        for b in (True, False):
            yolla([dict(type='key', data=dict(down=b, key=dict(type='qcode', data='f8')))])
        bekle('Çizim yükü', lambda: b'YUK141' in ser.read_bytes()[konum:], surec=p)
        once = say()
        xs = olaylar(n)
        # Tek iş dizisi, yeniden gönderim yok. Aygıt yer açtıkça üret.
        if ham:
            for x in xs:
                yolla([x])
        elif arm:
            # Her QMP çağrısında bir SYN. 16 geçiş ve SYN için yer ayır.
            b = (oku('avk_sahip')+4095) & -4096
            for i in range(0, len(xs), 16):
                bekle('Virtio boş tanıtıcı', lambda: (oku(b+1026, 2)-oku(b+1282, 2)) & 65535,
                      lambda n: 17 <= n <= 64, aralik=.001, surec=p)
                yolla(xs[i:i+16])
        else:
            # PS/2 ve USB HID ana bilgisayarın da sonlu bir kuyruğu var.
            # PS/2'de IRQ üreticisini, USB'de denetleyici raporlarını izle.
            # PS/2 tüketicisinin boşaltmasını bekleme, çizim sırasında halka dolabilsin.
            for i in range(0, len(xs), 8):
                yolla(xs[i:i+8])
                def tuketildi():
                    if aygit == 'usb':
                        return oku('kl_rapor_sayisi')-once[0] == i+8
                    return oku('ps2_irq1_sayi')-once[5] >= i+8
                bekle('Aygıt tüketimi', tuketildi, aralik=.001, surec=p)
        def sonuc():
            for r in re.finditer(rb'SAY141 (\d+) (\d+) (\d+) (\d+) son', ser.read_bytes()[konum:]):
                if ham or int(r[1])+int(r[2]) >= n*2:
                    return r
        try:
            sayilar = tuple(map(int, bekle('Tuşlar', sonuc, surec=p, sure=6 if ham else 50).groups()))
        except BeklemeAsimi:
            print(aygit, n, 'boşalmadı', once, say(), flush=True)
            if not ham:
                raise
            continue
        sonra = say()
        print(aygit, n, 'aygıt', once, sonra, 'bas bırak yaz hata', sayilar, flush=True)
        if not ham:
            assert sayilar == (n, n, n, 0), sayilar
            if arm:
                assert sonra[0] == sonra[1] == once[0]+2*n+(2*n+15)//16
                assert sonra[2] == sonra[3] == once[2]+2*n and sonra[4] == 0
                # En yüksek kuyruk derinliği. Gönderim 16 geçişlik kümelerle yapılır;
                # çizim sürerken bütün küme çekirdek kuyruğunda bekleyebilmiş olmalı.
                # Çizim hızlandığından iki kümenin üst üste binmesi artık beklenmez.
                assert sonra[5] >= 16, sonra
            elif aygit == 'usb':
                assert sonra[0]-once[0] == 2*n
            else:
                assert sonra[0] == sonra[1] and sonra[3] == sonra[4]
                assert sonra[2] == 0 and sonra[5]-once[5] == 2*n
                ek = (sonra[3]-once[3]) % 4096
                assert ek <= 2*n and (once[0]+2*n-ek) % 1024 == sonra[0]


def kos(w, aygit, ham):
    arm = aygit == 'arm'
    bellek_bekle()
    k = w/'masaustu.kem'
    k.write_text(kaynak(), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', k, elf, arm=arm)
    veri = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'bin' if arm else '': {elf.name: elf.read_bytes()}}
    if arm:
        with m.kabuk_ac(w/'vm', Path('build/kem_os.img').resolve(), True, dosyalar=veri,
                        ek=(*m.EK, '-no-reboot')) as (s, q, _):
            s.yaz(b'baslat masaustu oturum\n')
            c = m.Tablet(w, s, q, Path('build/kem_os.img'))
            m.odak(c, 1)
            c.hazir()
            dene(w, q, c.p, s.seri, aygit, ham)
        return
    bellek_bekle()
    m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
    disk, bolum = m.kurulu_imaj(w)
    sata = m.imaj(w, 'sata.img', 32*2048)
    m.veri_yukle(w, bolum, veri)
    ek = ('-device', 'virtio-keyboard-pci,id=tus141') if aygit == 'pci' else ()
    usb = m.imaj(w, 'usb.img', 32*2048) if aygit == 'usb' else disk
    with m.boot(w, disk, usb, sata, qemu_ek=ek, acilis='nvme', xhci=aygit=='usb', klavye=aygit,
                ag_aygitlari=('-nic', 'none'), gop_coz=(1280, 800)) as (q, p, ser):
        c = m.acilis_konsolu(w, q, p, ser)
        m.baslat(c)
        if aygit == 'pci':
            # PCI aygıtının takılı olması, tarama kodlarının buradan geldiğini kanıtlamaz.
            yol, = [a['path'] for a in q.call('x-query-virtio') if '/tus141/' in a['path']]
            durum = q.call('x-query-virtio-status', {'path': yol})
            assert durum['device-id'] == 18
            print(yol, durum['status'], flush=True)
            if not durum['started']:
                raise RuntimeError('x86_64 VirtIO klavye başlatılmadı, PS/2 eşdeğer sayılamaz')
            raise RuntimeError('PCI giriş sayacı gerekli')
        dene(w, q, p, ser, aygit, ham)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--ham', action='store_true')
    a.add_argument('aygit', nargs='+', choices=['arm', 'ps2', 'usb', 'pci'])
    args = a.parse_args()
    for ad in args.aygit:
        with TemporaryDirectory(dir='build', prefix='t141-') as td:
            kos(Path(td).resolve(), ad, args.ham)
