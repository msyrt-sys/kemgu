"""Gerçek süreç ve grafik geçmişini QMP ile doğrular."""

import gorunum139
import argparse
from pathlib import Path
import struct
from time import monotonic

from bekle import bekle, tik_bekle
from dalga12_kahin import boot, screendump
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import piksel_alani, tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from psf_kahin import font_yukle, glif_ciz
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def yuk_sec(c):
    # PS/2 halkasının boşalması, hata kutusunun kapandığını göstermez.
    # Eski mesajın yerindeki boş satır ve seçili masaüstü birlikte gerekli.
    tus_vur(c, 'esc')
    uygulama_hucre(c, *gorunum139.kutu(1280, 800), ' ' * 16)
    uygulama_hucre(c, *gorunum139.hucre(2, 5, 3), '>')
    tus_vur(c, 'down')
    uygulama_hucre(c, *gorunum139.hucre(2, 5, 4), '>')
    uygulama_hucre(c, *gorunum139.hucre(2, 5, 3), ' ')


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa, yuk = w / 'masaustu.elf', w / 'yuk.elf'
    derle(derleyici, kaynak, masa)
    derle(derleyici, 'tests/qemu/uygulama/masa170.kem', yuk)
    usb, nvme, sata = imajlar(w, {yuk.name: yuk.read_bytes()}, masaustu=masa.read_bytes())
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        uygulama_hucre(c, *gorunum139.hucre(), '> ')
        masa_pid = c.sayi('kxs_pid_son')
        baslangic = c.bos_cerceve()
        toplam, = struct.unpack('<I', c.mem(c.sayi('uefi_surec_ayirici') + 24, 4))
        tus_vur(c, 'f1', 'alt')
        for _ in range(6):
            tus_vur(c, 'down')
        tus_vur(c, 'ret')
        x0, y0, en, yuk = gorunum139.tuval(1280, 800, 2)
        grafik_en, boy = (en-8)//2, yuk-13*16
        grafik_y = y0+13*16
        bellek_x = x0+grafik_en+8
        son = bellek_x+grafik_en-1
        uygulama_hucre(c, *gorunum139.durum(), 'Süreçler', arka=gorunum139.ALT)
        uygulama_hucre(c, *gorunum139.hucre(2, 0, 12), 'CPU %  60 sn')
        uygulama_hucre(c, *gorunum139.hucre(2, en//16, 12), 'Bellek %  60 sn')
        tus_vur(c, 'f2')
        uygulama_hucre(c, *gorunum139.hucre(2, en//16, 12), 'Bellek %  10 dk')
        tus_vur(c, 'f2')
        uygulama_hucre(c, *gorunum139.hucre(2, en//16, 12), 'Bellek %  60 sn')
        uygulama_hucre(c, *gorunum139.hucre(2, 47, 2), 'Blok', alt_cizgi=True)
        uygulama_hucre(c, *gorunum139.hucre(2, 56, 2), 'CPU %', alt_cizgi=True)
        uygulama_hucre(c, *gorunum139.hucre(2, 20, 1), 'Cekirdek blok')
        uygulama_hucre(c, *gorunum139.hucre(2, 47, 1), 'Masaustu')

        def grafik(gen, x, yuzde, sinama):

            def renk(_x, y):
                alt = boy-y-1
                if alt < yuzde * boy // 100:
                    return bytes.fromhex('79db99')
                return bytes.fromhex('31475c' if alt in (0, boy // 2) else '101d2d')

            return piksel_alani(c, x, grafik_y, gen, boy, renk, sinama)

        def gecmis(yuzde, *, sonlandirildi=False):
            yol = w / 'gecmis.ppm'
            oran = yuzde * boy // 100
            # Her sütunun beklenen paleti ve yeri ölçüm verisinden bağımsız hesaplanır.
            # Konuk planlamasında kaçırılan saniye iki grafikte de boş kalır.
            renkler = (bytes.fromhex('62d3f2'), bytes.fromhex('79db99'))
            arka, cizgi = bytes.fromhex('101d2d'), bytes.fromhex('31475c')
            bos = tuple(cizgi if y in (boy-1-boy//2, boy-1) else arka for y in range(boy))
            dolu_cpu = (renkler[0],) * boy
            dolu_bellek = bos[:boy-oran] + (renkler[1],) * oran

            def oku():
                gen, yuk, b = screendump(q.f, yol, q.response)
                assert (gen, yuk) == (1280, 800)
                aralik = range(50) if sonlandirildi else range(60)
                dolu = 0
                for i in aralik:
                    sol = (i*grafik_en+59)//60
                    sag = ((i+1)*grafik_en+59)//60
                    for j in range(sol, sag):
                        def sutun(x):
                            return tuple(b[(y*gen+x)*3:(y*gen+x)*3+3] for y in range(grafik_y, grafik_y+boy))
                        cpu, bellek = sutun(x0+j), sutun(bellek_x+j)
                        if j == sol:
                            ornek = (cpu, bellek)
                        if (cpu, bellek) != ornek:
                            return i, 'örnek sütunları farklı'
                    if ornek == (dolu_cpu, dolu_bellek):
                        dolu += 1
                    elif ornek != (bos, bos):
                        return i, 'örnek rengi veya yüksekliği'
                return dolu

            bekle('Son 60 saniyenin örnekleri', oku,
                  lambda n: isinstance(n, int) and n >= (35 if sonlandirildi else 45),
                  surec=p, aralik=.1)
            return yol

        # En sağ sütun yeni örnektir. Bellek yüzdesini çekirdeğin fiziksel ayırıcısı verir.
        grafik(1, son, (toplam-baslangic)*100//toplam, 'Başlangıç bellek örneği')
        tus_vur(c, 'tab', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=gorunum139.ODAK)
        c.input('calistir /diskler/usb0p2/bin/yuk.elf')
        uygulama_hucre(c, *gorunum139.hucre(satir=1), 'Gorev yuku hazir', satirlar=5)
        tus_vur(c, 'tab', 'alt')
        bekle('Yeni PID', lambda: c.sayi('kxs_pid_son'),
              lambda pid: pid == masa_pid+1, surec=p)
        pid = masa_pid+1
        uygulama_hucre(c, *gorunum139.hucre(2, 19, 4), 'yuk.elf')
        dolu = c.bos_cerceve()
        assert dolu < baslangic, (dolu, baslangic)
        blok = str(baslangic - dolu)
        uygulama_hucre(c, *gorunum139.hucre(2, 54-len(blok), 4), blok)
        font = font_yukle()
        cpu_beklenen = set()
        for pay in range(1, 101):
            pikseller = [gorunum139.IC] * (24 * 16)
            for i, harf in enumerate(f"{pay:3}"):
                glif_ciz(pikseller, 24, 16, font, i * 8, 0, ord(harf), gorunum139.ON, gorunum139.IC)
            cpu_beklenen.add(b''.join(p.to_bytes(3, 'big') for p in pikseller))

        def cpu_satiri():
            gen, _, veri = screendump(q.f, w / 'gorev-cpu.ppm', q.response)
            x, ilk = gorunum139.hucre(2, 58, 4)
            return b''.join(veri[3*(y*gen+x):3*(y*gen+x+24)] for y in range(ilk, ilk+16))

        bekle('Yük sürecinde CPU payı', cpu_satiri, lambda b: b in cpu_beklenen, surec=p)
        yuzde = (toplam-dolu)*100//toplam
        grafik(1, son, yuzde, 'Yük sonrası bellek örneği')
        piksel_alani(c, x0+grafik_en-1, grafik_y+boy//3, 1, 1, lambda x, y: bytes.fromhex('62d3f2'),
                     'Yük altında CPU grafiği')
        bas, duvar = c.tik(), monotonic()
        # TCG'de 61 konuk saniyesi 90 konak saniyesini aşabilir. Yalnız
        # artan konuk tiki ilerlemedir. Durma bütçesi 90 sn, tavan 360 sn.
        tik = tik_bekle(c.tik, 6100, ilk=bas, ad='Altmış gerçek konuk saniyesi',
                        sure=90, aralik=.4, surec=p)
        print(f'Görev geçmişi {tik-bas} tik, konak {monotonic()-duvar:.2f} sn', flush=True)
        gecmis(yuzde)

        tikla(c, x0+32, y0+3*16+6)
        tus_vur(c, 'delete')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Masaüstü bu listeden sonlandırılamaz',
                       on=gorunum139.HATA_ON, arka=gorunum139.HATA)
        yuk_sec(c)
        tus_vur(c, 'delete')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), f'PID {pid} sonlandırılsın mı?',
                       on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
        tus_vur(c, 'esc')
        uygulama_hucre(c, *gorunum139.durum(), 'Sonlandırma iptal edildi', arka=gorunum139.ALT)
        assert c.bos_cerceve() == dolu
        tus_vur(c, 'delete')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), f'PID {pid} sonlandırılsın mı?',
                       on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.durum(), 'Sonlandırma istendi', arka=gorunum139.ALT)
        uygulama_hucre(c, *gorunum139.hucre(2, 19, 4), '       ')
        iade = bekle('Süreç belleği döndü', c.bos_cerceve, lambda n: n >= baslangic, surec=p)
        grafik(1, son, (toplam-iade)*100//toplam, 'Sonlandırma sonrası bellek örneği')
        gecmis(yuzde, sonlandirildi=True)
        tus_vur(c, 'f2')
        uygulama_hucre(c, *gorunum139.hucre(2, en//16, 12), 'Bellek %  10 dk')
        screendump(q.f, ornek, q.response)
        c.vurus('esc')
        # Çıkış bildirimi ile yeni kabuk istemi ayrı seri okumalara düşebilir.
        son = f'[MASAUSTU.ELF pid={masa_pid} cikis=0]\nKABUK_HAZIR\n'.encode()
        c.expected = bekle('Masaüstü kapandı ve kabuk hazır', c.output,
                           lambda s: s.endswith(son), surec=p)
        c.shutdown()
    print(f'DALGA43 GÖREV OK süreç CPU payı, bloklar, CPU ve bellek geçmişi, onay, iptal ve çerçeveler {baslangic} → {dolu} → {iade}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    a = p.parse_args()
    kos(a.calisma.resolve(), a.derleyici, a.kaynak, a.ornek)
