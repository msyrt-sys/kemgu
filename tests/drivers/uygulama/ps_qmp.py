"""Kabuktaki ps ve top satırlarını QMP süreç kaydı ve ayırıcıyla karşılaştırır."""

from pathlib import Path
import re
import struct
import sys

from bekle import bekle
from dalga12_kahin import boot
from surec_imaj import imajlar
from yuk170 import uyuyan
from surec_kahin import ADRES, YIGIN, SurecConsole


def yigin_sayfalari(c, tablo, pid):
    # Sürecin CR3'ünden gerçek PML4 → PDPT → PD → PT zincirini izle.
    kayitlar = struct.iter_unpack('<34Q', c.mem(tablo, 8*272))
    cr3, = [r[24] for r in kayitlar if r[21] == pid]
    pt = cr3 & ADRES
    assert pt
    for kayma in (39, 30, 21):
        girdi, = struct.unpack('<Q', c.mem(pt + ((YIGIN >> kayma) & 511)*8, 8))
        assert girdi & 0x87 == 7, (kayma, girdi)
        pt = girdi & ADRES
    koruma, ilk = struct.unpack('<QQ', c.mem(pt + (((YIGIN >> 12) & 511)-1)*8, 16))
    assert koruma == 0 and ilk & 7 == 7, ('yığın PTE', koruma, ilk)
    return cr3, ilk & ADRES


def kos(w):
    usb, nvme, sata = imajlar(w, {'hesap.elf': (w/'hesap.elf').read_bytes(), 'surecden.elf': uyuyan(w)})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        tablo = c.symbols['kdl_dilim_tablo']

        def kayit(aranan=1):
            # KXS_KAYIT_BOYU, KXS_DURUM_OFS ve ardışık PID/çıkış/dilim alanları.
            ham = c.mem(tablo, 8*272)
            return next((r for i in range(8)
                         if (r := struct.unpack_from('<4Q', ham, 272*i+160))[1] == aranan), (0, 0, 0, 0))

        def cevrimler():
            ham = c.mem(tablo, 8*272)
            return {pid: cpu for i in range(8)
                    if (pid := struct.unpack_from('<Q', ham, i*272+168)[0])
                    for cpu in [struct.unpack_from('<Q', ham, i*272+264)[0]]}

        def top_satirlari(s):
            pencere, baslik, *satirlar = s.decode().splitlines()
            assert baslik == 'PID CPU% BELLEK CEVRIM DURUM AD', baslik
            es = re.fullmatch(r'TOP PENCERE ([1-9]\d*)', pencere)
            assert es, pencere
            return int(es[1]), {int(pid): (int(yuzde), int(bellek), int(cpu), durum, ad)
                                for pid, yuzde, bellek, cpu, durum, ad in (r.split(maxsplit=5) for r in satirlar)}

        c.run('top x', b'HATA top arguman almaz\n')
        def bos_top(s):
            assert top_satirlari(s)[1] == {}, s

        c.run('top', bos_top)
        bos = c.bos_cerceve()
        c.run('baslat hesap uzun surekli &', b'pid=1\n')
        hesap_bos = c.bos_cerceve()
        c.run('baslat surecden uzun-uyku &', b'pid=2\n')
        uyuyan_bos = c.bos_cerceve()
        bekle('uyuyan süreç', lambda: kayit(2), lambda r: r[0] == 5, sure=10, surec=p)
        ilk = cevrimler()

        def top_sonuc(s):
            pencere, satirlar = top_satirlari(s)
            assert satirlar.keys() == {1, 2}, satirlar
            son = cevrimler()
            bellek = {1: (bos-hesap_bos)*4096, 2: (hesap_bos-uyuyan_bos)*4096}
            for pid, (pay, bayt, calisma, durum, ad) in satirlar.items():
                assert bayt == bellek[pid] > 0 and 0 <= calisma <= son[pid]-ilk[pid], satirlar
                assert pay == min(100, calisma*100//pencere), (pid, pay, calisma, pencere)
                assert ad.endswith(('hesap.elf', 'surecden.elf')[pid-1]), ad
                if pid == 1:
                    assert calisma > 0 and pay > 0 and durum in {'hazir','kosuyor'}, satirlar
                else:
                    assert calisma == pay == 0 and durum == 'uyuyor' and son[pid] == ilk[pid], satirlar
            print(f'TOP/QMP pencere={pencere} hesap={satirlar[1]} uyuyan={satirlar[2]}')

        c.run('top', top_sonuc)
        uyuyan_yigin = yigin_sayfalari(c, tablo, 2)
        # Ön planda: arka plan bitiş bildirimi 'bekle'den önce gelebilir (zamanlamaya bağlı).
        c.run('baslat surecden yigin-sinir', b'[surecden.elf pid=3 cikis=0]\n')
        c.run('baslat surecden yigin-asim',
              f'[surecden.elf pid=4 SONLANDIRILDI: #PF adr={YIGIN-8:#x} (kullanici)]\n'.encode())
        c.run('echo yigin sonrasi', b'yigin sonrasi\n')
        assert kayit(2)[0] == 5 and yigin_sayfalari(c, tablo, 2) == uyuyan_yigin
        assert c.bos_cerceve() == uyuyan_bos
        print(f'YIGIN PTE=0 ilk=U/W/P #PF={YIGIN-8:#x} PID 2 uyuyor')
        c.run('sonlandir 2')
        assert c.bos_cerceve() == hesap_bos
        c.run('bekle 2', b'[surecden.elf pid=2 SONLANDIRILDI: sonlandir (kullanici)]\n')
        bekle('ilk süreç dilimi', kayit, lambda r: r[3] > 0, sure=10, surec=p)
        c.run('sonlandir 1')
        durum, pid, _, dilim = kayit()
        assert durum == 4 and dilim > 0, kayit()

        def sonuc(s):
            m = re.fullmatch(rb'1 sonlandi (?:.*/)?hesap\.elf (\d+)\n', s)
            assert m and int(m[1]) == dilim, (s, pid, durum, dilim)

        c.run('ps', sonuc)
        c.run('bekle 1', b'[hesap.elf pid=1 SONLANDIRILDI: sonlandir (kullanici)]\n')
        assert kayit() == (0, 0, 0, 0), kayit()
        c.run('ps')
        c.run('top', bos_top)
        assert c.bos_cerceve() == bos
        c.shutdown()
    print(f'PS/QMP PID={pid} durum={durum} dilim={dilim}, bekle sonrasında kayıt boş')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
