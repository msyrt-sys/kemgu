"""Tek vCPU'da gerçek PS/2, boru, TCG komutları ve tüm GOP pikselleri."""
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from dalga12_kahin import boot
from dalga33_pencere_kahin import git
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
from dalga42_saglam_kahin import semboller
from dalga43_surec import ANA, CEKIRDEK, bos_masa_bellek, cekirdek_derle
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import kullanici_bellek
from yas115 import Sayac


def kaynak(s):
    def degis(a, b):
        nonlocal s
        assert s.count(a) == 1, a
        s = s.replace(a, b)

    def say(ad, yer):
        nonlocal s
        s = 'küresel değişken '+ad+': tam64=0;\n'+s
        degis(yer, 'güvensiz { '+ad+'='+ad+'+1; }\n    '+yer)

    # Saat ve yük değişirken eşit görüntü beklenemez. Dalga 135 ile aynı sabitler.
    degis('değişken saat: tam64=masa_saat(is,erisim.saat_farki,olcum.saat_dakika);',
          'değişken saat: tam64=123456; olcum.cpu_grafik=0; olcum.bellek=42; olcum.disk=7;')
    degis('eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    say('h176oku', 'değişken n: tam64=sis_oku(t.cikti,is+24,')
    say('h176govde', 'değişken ust: tam32=masa_ic_ust(p,')
    say('h176piksel', 'yuzey_yaz(yuzey_satir_ac(taban),x,0,renk);')
    say('h176glif', 'eşleş glif_indeksi(f,kod) {')
    say('h176kopya', '(*ptr).gorunen=dizi_al(' if '(*ptr).gorunen=' in s else
        'değişken tr: MasaTerminal=dizi_al(ic.oturumlar,p.kimlik-1);')
    say('h176satir', 'eğer masa_oran==100 { ver sis_piksel_satiri')
    say('h176alan', 'eğer masa_oran==100 { ver sis_piksel_dikdortgeni')
    say('h176hucre', 'eğer masa_oran==100 veya masa_font_baglam==0')
    yer = 'işlev term_fare_pencere('
    i = s.index('{', s.index(yer))+1
    s = 'küresel değişken h176fare: tam64=0;\n'+s[:i]+' güvensiz { h176fare=h176fare+1; }'+s[i:]
    return s


def olc(w, yol):
    cekirdek_derle(w, 'build/codegen', CEKIRDEK)
    m = w/'masaustu.kem'
    m.write_text(kaynak(yol.read_text(encoding='utf-8')), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    derle('build/codegen', m, elf)
    sim = semboller(elf)
    adlar = {a[2]: int(a[0], 16) for l in subprocess.check_output(['nm', elf], text=True).splitlines()
             if len(a := l.split()) == 3 and a[2].startswith('h176')}
    assert len(adlar) == 9
    h = w/'h.kem'
    h.write_bytes(Path(__file__).with_name('yanki.kem.in').read_bytes())
    derle('build/codegen', h, w/'h.elf')
    sayac = Sayac(w, w/'k.elf', elf)
    usb, nvme, sata = imajlar(w, {'h.elf': (w/'h.elf').read_bytes()}, masaustu=elf.read_bytes())
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800), smp=1,
              qemu_ek=sayac.ek, ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        assert len(q.call('query-cpus-fast')) == 1
        c = acilis_konsolu(w, q, p, ser)
        x, y = ANA

        # Taban be86745f8. Sabit ilk kare, 'a', EOF ve fare. Python sha256(veri).
        beklenen = iter(['a68e1a5627006515d8944e3556c9902683f9234a34e846aad2dc466e63e7c17b',
                         '3fd14ac0b939105ffe9b3428a8a6b32ed3a45947a6ea58e825cf5c614e556579',
                         '3710988b98a5e9d6a6ea3f5fe3281be965c53f62a26d48c24ed05dbc5ece8934',
                         '4ec0137ef74060dcac48c11c18ee3d9d4299deb23802b89be3b7506270933a2e'])

        def kare():
            bos_masa_bellek(c, sim)
            q.call('stop', {})
            try:
                veri = screendump(q.f, w/'kare.ppm', q.response)[2]
                tablo = c.mem(c.symbols['kdl_dilim_tablo'], 272*8)
                cr3, = [struct.unpack_from('<Q', tablo, i+192)[0] for i in range(0, len(tablo), 272)
                        if struct.unpack_from('<Q', tablo, i+160)[0] in (1, 2, 5, 7, 8)]
                sonuc = {k: struct.unpack('<Q', kullanici_bellek(c, cr3, v, 8))[0] for k, v in adlar.items()}
                print('kare', sha256(veri).hexdigest(), sonuc, flush=True)
                assert next(beklenen) == sha256(veri).hexdigest()
                return sonuc
            finally:
                q.call('cont', {})

        uygulama_hucre(c, x, y, '> ')
        ilk = kare()
        assert ilk['h176govde'] == 104 and ilk['h176kopya'] == 1
        # Glif tablosu artık açılışta değil, ilk çizimde dolar (dalga 248).
        assert 0 < ilk['h176glif'] <= 128 and ilk['h176piksel'] < 2000
        # Paket 120'de dikdörtgen çağrısı 14'ten 26'ya çıktı. Kare özeti ve piksel sayısı değişmedi, ek çağrıların yeri C263-002'de açık.
        assert (ilk['h176satir'], ilk['h176hucre'], ilk['h176alan']) == (0, 0, 26)
        once = sayac.oku()
        tus_vur(c, 'a')
        uygulama_hucre(c, x, y, '> a', istem=True)
        bos_masa_bellek(c, sim)
        fark = sayac.fark(once)
        print('tuş', sum(fark.values()), sum(v for k, v in fark.items() if k.startswith('masaustu/')))
        kare()
        tus_vur(c, 'backspace')
        bos_masa_bellek(c, sim)
        c.input('calistir /diskler/usb0p2/bin/h.elf')
        yy, _ = uygulama_hucre(c, x, y+16, 'Hazır', satirlar=4)
        for tus, metin in [('a', 'Hazıra'), ('b', 'Bitti')]:
            bas = monotonic()
            tus_vur(c, tus)
            uygulama_hucre(c, x, yy, metin, sure=90)
            print(metin, monotonic()-bas, flush=True)
        # Son yazı ile EOF ayrı turlara düşebilir. İstemi de görmeden ölçme.
        uygulama_hucre(c, x, yy+16, '> ', istem=True)
        n = kare()['h176oku']
        assert 260 <= n <= 261 and b'PANIK' not in c.output()
        git(c, x+40, y+48)
        git(c, x+41, y+48)
        assert kare()['h176fare'] == 0

        # İmleç ikinci çocuğun 'Hazır' satırının kenarını örtmesin.
        git(c, x+400, y+240)
        bos_masa_bellek(c, sim)
        # Girdiyi bekleyen ikinci çocuk. Kesme satırı istemden önce görünmeli.
        c.input('calistir /diskler/usb0p2/bin/h.elf')
        y2, _ = uygulama_hucre(c, x, yy+32, 'Hazır', satirlar=3)
        tus_vur(c, 'c', 'ctrl')
        uygulama_hucre(c, x, y2+16, '^C')
        uygulama_hucre(c, x, y2+32, '> ', istem=True)
        print('Ctrl+C ve yeniden istem OK')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='h176-') as d:
        olc(Path(d).resolve(), Path(sys.argv[1]))
