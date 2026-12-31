"""Aynı FAT ve masaüstü sürecinde dört yolun konuk TSC dağılımı."""
import gorunum139
from math import ceil
from pathlib import Path
from statistics import median
import os
from tempfile import TemporaryDirectory
import sys

from dalga12_kahin import boot
from gorunum139 import ODAK, ALT, DIZIN, baslik
from dalga33_pencere_kahin import git, fare_olayi
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import dugme_bekle, uygulama_hucre
from dalga43_masaustu import ACILIS, baslat, kapat
from dalga43_profil import kare_profili, olcum_kaynagi
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga48_duzenle import kare_oku, profil_kaynagi, satir, satira_git
from duzenle_kahin import yaz
from surec_elf import derle
from surec_imaj import kurulu_imaj


def kos(w, n):
    elf = w/'masaustu.elf'
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    belge = b''.join(satir(i) for i in range(1, 65537))
    assert len(belge) == 4*1024*1024
    dosyalar = {'buyuk.txt': belge, **{f'f{i:03}.txt': b'x' for i in range(1, 400)}}
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'dosyalar\nterminal\nkapat\n'},
                         '': {'masaustu.elf': elf.read_bytes()}, 'metin': dosyalar})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        saat = c.sayi('kap_tsc_ms')
        assert saat > 0

        def rapor(ad, v):
            print('H6 TSC', ad, saat, v, flush=True)
            print('H6 ms', ad, len(v), *(round(x/saat, 4) for x in (
                median(v), sorted(v)[ceil(.95*len(v))-1], max(v))), flush=True)

        profil = kare_profili(elf, True)
        git(c, 128, 74)
        dugme_bekle(c, True)
        # Hareketsiz basış hasar yaratmaz. Sayacını ilk sürüklemeden ayır.
        profil(c, 0, basma=True)
        sure = []
        for i in range(n):
            fark = 12 if i % 2 == 0 else -12
            fare_olayi(c, 'rel', axis='x', value=fark)
            uygulama_hucre(c, 104+max(0, fark), 128, '> ')
            sure.append(sum(profil(c, i+1)))
        dugme_bekle(c, False)
        git(c, 1180, 640)
        rapor('sürükle', sure)
        asamalar = []
        tus = kare_oku(c, elf, sure=60, asamalar=asamalar)
        c.vurus('f1', 'alt')
        c.vurus('ret')
        uygulama_hucre(c, *baslik(2), 'Dosyalar', arka=ODAK)

        def sec(ad, dizin=False):
            renk = {'on': DIZIN} if dizin else {}
            y, _ = uygulama_hucre(c, *gorunum139.dosya(), ad, satirlar=7, **renk)
            git(c, 296, y+6)
            dugme_bekle(c, True)
            dugme_bekle(c, False)
            git(c, 1180, 640)

        sure = []
        for i in range(n):
            sec('METIN/', True)
            sure.append(tus('ret'))
            uygulama_hucre(c, *gorunum139.dosya(), 'buyuk.txt', satirlar=7)
            if i+1 < n:
                tus('backspace')
        rapor('klasör', sure)
        sure = []
        for i in range(n):
            if not i:
                sec('buyuk.txt')
            sure.append(tus('ret'))
            print('Açılış', i, sure[-1], flush=True)
            # İlk sunumun boş çerçeve veya daha önceki belge olmadığını kanıtla.
            if i == 0:
                uygulama_hucre(c, *gorunum139.durum(3), 'Yükleniyor...', arka=ALT)
            uygulama_hucre(c, *gorunum139.belge(3, 1), 'atir 00001', satirlar=28)
            if i+1 < n:
                c.vurus('f4', 'alt')
                uygulama_hucre(c, *baslik(2), 'Dosyalar', arka=ODAK)
        rapor('belge', sure)
        acilis = sorted(sure)[ceil(.95*n)-1]/saat
        sure = []
        for i in range(n):
            sure.append(tus('pgdn' if i % 2 == 0 else 'pgup'))
            uygulama_hucre(c, *gorunum139.belge(3, 1), 'atir 00030' if i % 2 == 0 else 'atir 00001', satirlar=28)
        rapor('kaydır', sure)
        cizim, sunum = zip(*asamalar[-n:])
        rapor('kaydır-çizim', cizim)
        rapor('kaydır-sunum', sunum)
        rapor('kaydır-diğer', [a-b-d for a, b, d in zip(sure, cizim, sunum, strict=True)])
        c.vurus('f', 'ctrl')
        yaz(c, '65536')
        c.vurus('ret')
        uygulama_hucre(c, *gorunum139.belge(3, 6), '65536', satirlar=28, arka=ODAK, sure=60)
        uygulama_hucre(c, *gorunum139.durum(3), 'Bulundu', arka=ALT)
        satira_git(c, 1)
        uygulama_hucre(c, *gorunum139.belge(3, 1), 'atir 00001', satirlar=28)
        satira_git(c, 65536)
        uygulama_hucre(c, *gorunum139.belge(3, 1), 'atir 65536', satirlar=28)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
        if n >= 20:
            assert acilis < 200, f'İlk ekran p95 {acilis:.3f} ms'


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='ak89-') as tmp:
        w = Path(tmp).resolve()
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        kaynak = olcum_kaynagi(Path('test/kullanici/masaustu.kem'), w)
        derle(sys.argv[1], profil_kaynagi(kaynak, w, tum_tuslar=True), w/'masaustu.elf')
        n = int(sys.argv[2])
        assert n >= 2 and n % 2 == 0
        from acilis_suresi import olcum_yerlesimi
        with olcum_yerlesimi():
            kos(w, n)
        if os.name == 'posix' and Path('/proc/self/stat').exists():
            from dalga51_bos import dene
            # Kesme dökümünü (`log int`) yalnız TCG yazar; KVM'de sayım boş kalır.
            os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
            dene(w/'bos', w, w/'masaustu.elf', 60, 'ps2', 1, None, kesme=True)
        else:
            print('ATLANDI vCPU ölçümü için Linux /proc gerekli')
