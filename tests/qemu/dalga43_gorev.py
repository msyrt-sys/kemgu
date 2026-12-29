"""Gerçek süreç ve grafik geçmişini QMP ile doğrular."""

import gorunum139
import argparse
from pathlib import Path
import struct

from bekle import bekle
from dalga12_kahin import boot, screendump
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import piksel_alani, tikla
from dalga43_surec import CEKIRDEK, cekirdek_derle
from psf_kahin import font_yukle, glif_ciz
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa, yuk = w / 'masaustu.elf', w / 'yuk.elf'
    derle(derleyici, kaynak, masa)
    derle(derleyici, 'test/kullanici/dalga43_gorev_yuku.kem', yuk)
    usb, nvme, sata = imajlar(w, {yuk.name: yuk.read_bytes()}, masaustu=masa.read_bytes())
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        uygulama_hucre(c, 72, 92, '> ')
        masa_pid = c.sayi('kxs_pid_son')
        baslangic = c.bos_cerceve()
        toplam, = struct.unpack('<I', c.mem(c.sayi('uefi_surec_ayirici') + 24, 4))
        tus_vur(c, 'f1', 'alt')
        for _ in range(6):
            tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, 88, 276, 'Süreç seçin, Delete ile sonlandırın')
        uygulama_hucre(c, 88, 292, 'CPU %  60 sn')
        uygulama_hucre(c, 360, 292, 'Bellek %  60 sn')
        tus_vur(c, 'f2')
        uygulama_hucre(c, 360, 292, 'Bellek %  10 dk')
        tus_vur(c, 'f2')
        uygulama_hucre(c, 360, 292, 'Bellek %  60 sn')
        uygulama_hucre(c, 464, 132, 'Blok')
        uygulama_hucre(c, 536, 132, 'CPU %')
        uygulama_hucre(c, 248, 116, 'Cekirdek blok')
        uygulama_hucre(c, 464, 116, 'Masaustu')

        def grafik(gen, x, yuzde, sinama):
            boy = 112

            def renk(_x, y):
                alt = boy-y-1
                if alt < yuzde * boy // 100:
                    return bytes.fromhex('79db99')
                return bytes.fromhex('31475c' if alt in (0, boy // 2) else '101d2d')

            return piksel_alani(c, x, 308, gen, boy, renk, sinama)

        def gecmis(yuzde, *, sonlandirildi=False):
            yol = w / 'gecmis.ppm'
            oran = yuzde * 112 // 100
            # Her sütunun beklenen paleti ve yeri ölçüm verisinden bağımsız hesaplanır.
            # Konuk planlamasında kaçırılan saniye iki grafikte de boş kalır.
            renkler = (bytes.fromhex('62d3f2'), bytes.fromhex('79db99'))
            arka, cizgi = bytes.fromhex('101d2d'), bytes.fromhex('31475c')
            bos = tuple(cizgi if y in (55, 111) else arka for y in range(112))
            dolu_cpu = (renkler[0],) * 112
            dolu_bellek = bos[:112-oran] + (renkler[1],) * oran

            def oku():
                gen, yuk, b = screendump(q.f, yol, q.response)
                assert (gen, yuk) == (1280, 800)
                aralik = range(50) if sonlandirildi else range(60)
                dolu = 0
                for i in aralik:
                    sol = (i*268+59)//60
                    sag = ((i+1)*268+59)//60
                    for j in range(sol, sag):
                        def sutun(x):
                            return tuple(b[(y*gen+x)*3:(y*gen+x)*3+3] for y in range(308, 420))
                        cpu, bellek = sutun(88+j), sutun(364+j)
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
        grafik(1, 631, (toplam-baslangic)*100//toplam, 'Başlangıç bellek örneği')
        tus_vur(c, 'tab', 'alt')
        c.input('calistir /diskler/usb0p2/bin/yuk.elf')
        uygulama_hucre(c, 72, 108, 'Gorev yuku hazir', satirlar=5)
        tus_vur(c, 'tab', 'alt')
        bekle('Yeni PID', lambda: c.sayi('kxs_pid_son'),
              lambda pid: pid == masa_pid+1, surec=p)
        pid = masa_pid+1
        uygulama_hucre(c, 240, 164, 'yuk.elf')
        dolu = c.bos_cerceve()
        assert dolu < baslangic, (dolu, baslangic)
        uygulama_hucre(c, 464, 164, str(baslangic - dolu))
        font = font_yukle()
        cpu_beklenen = set()
        for pay in range(1, 101):
            pikseller = [gorunum139.IC] * (24 * 16)
            for i, harf in enumerate(str(pay)):
                glif_ciz(pikseller, 24, 16, font, i * 8, 0, ord(harf), gorunum139.ON, gorunum139.IC)
            cpu_beklenen.add(b''.join(p.to_bytes(3, 'big') for p in pikseller))

        def cpu_satiri():
            gen, _, veri = screendump(q.f, w / 'gorev-cpu.ppm', q.response)
            return b''.join(veri[3 * (y * gen + 536):3 * (y * gen + 560)] for y in range(164, 180))

        bekle('Yük sürecinde CPU payı', cpu_satiri, lambda b: b in cpu_beklenen, surec=p)
        yuzde = (toplam-dolu)*100//toplam
        grafik(1, 631, yuzde, 'Yük sonrası bellek örneği')
        piksel_alani(c, 355, 352, 1, 1, lambda x, y: bytes.fromhex('62d3f2'),
                     'Yük altında CPU grafiği')
        bas = c.tik()
        bekle('Altmış gerçek konuk saniyesi', c.tik, lambda tik: tik >= bas + 6100,
              sure=90, aralik=.4, surec=p)
        gecmis(yuzde)

        tikla(c, 120, 154)
        tus_vur(c, 'delete')
        uygulama_hucre(c, 88, 276, 'Masaüstü bu listeden sonlandırılamaz')
        tus_vur(c, 'down')
        uygulama_hucre(c, 128, 164, '>')
        tus_vur(c, 'delete')
        uygulama_hucre(c, 88, 276, f'PID {pid} sonlandırılsın mı? Enter/Esc')
        tus_vur(c, 'esc')
        uygulama_hucre(c, 88, 276, 'Sonlandırma iptal edildi')
        assert c.bos_cerceve() == dolu
        tus_vur(c, 'delete')
        uygulama_hucre(c, 88, 276, f'PID {pid} sonlandırılsın mı? Enter/Esc')
        tus_vur(c, 'ret')
        uygulama_hucre(c, 88, 276, 'Sonlandırma istendi')
        uygulama_hucre(c, 240, 164, '       ')
        iade = bekle('Süreç belleği döndü', c.bos_cerceve, lambda n: n >= baslangic, surec=p)
        grafik(1, 631, (toplam-iade)*100//toplam, 'Sonlandırma sonrası bellek örneği')
        gecmis(yuzde, sonlandirildi=True)
        tus_vur(c, 'f2')
        uygulama_hucre(c, 360, 292, 'Bellek %  10 dk')
        screendump(q.f, ornek, q.response)
        c.vurus('esc')
        bekle('Masaüstü kapandı', c.output, lambda s: b'cikis=0]\n' in s, surec=p)
        c.expected = c.output()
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
