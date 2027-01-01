"""Soğuk açılış ve dört gerçek PS/2 karesi. Süre yalnız QMP gözlemidir."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from time import monotonic_ns

from dalga12_kahin import boot
from dalga33_pencere_kahin import git
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import dugme_bekle, tus_bekle, tus_vur, uygulama_hucre
from dalga42_saglam_kahin import semboller
from dalga43_surec import bos_masa_bellek
from gorunum139 import baslik, hucre
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar

from hazirla import DERLEYICI
from iz import Iz


def acilis(c, say, kaydet):
    veri = c.ser.read_bytes()
    assert veri.count(b'MASAUSTU HAZIR 1280x800') == 1
    assert b'KEMGU EFI DEVIR' in veri and b'ACILIS_TSC diskler' in veri
    iz = say.olay()
    # HLT'de okunan son örnek QMP'deki doğru istemden sonradır.
    adet = say.oku()
    toplam = sum(adet)
    sinir = [0]+[next(n for k, n in iz if k == ad)
                 for ad in ('giris', 'ps2_kesme_kur', 'kabuk')]+[toplam]
    fark = dict(zip(say.ad, adet, strict=True))
    for i, ad in enumerate(('ovmf_efi', 'cekirdek', 'tarama', 'masaustu')):
        komut = sinir[i+1]-sinir[i]
        kaydet(ad, komut, pay=round(komut/toplam, 5))
    kaydet('acilis', toplam, sabit_us=c.sayi('hiz173_sabit_us'), olay_tavani_us=c.sayi('hiz173_olay_us'),
           bekleme=fark['k/bm_gc_olay_bekle'], fat=fark['k/drivers.fs.fat32_sektor.fat_sektor_al'],
           zincir=sum(fark.get('k/drivers.fs.fat32_sektor.'+ad, 0)
                      for ad in ('fat_sektor_al', 'sonraki', 'zincir_degeri')),
           sicak=Counter(fark).most_common(12))


def kos(w, kaydet):
    elf = w/'masaustu.elf'
    derle(DERLEYICI, Path('test/kullanici/masaustu.kem'), elf)
    # Dalga 108'deki son program önbelleği yalnız PT_LOAD dosya baytlarını tutar.
    veri = elf.read_bytes()
    ph, = unpack_from('<Q', veri, 32)
    boy, adet = unpack_from('<HH', veri, 54)
    yuk = sum(n for i in range(adet)
              for tip, n in [unpack_from('<I28xQ', veri, ph+i*boy)] if tip == 1)
    print('Masaüstü ELF yükü', yuk)
    assert 0 < yuk <= 1_572_864, yuk
    sim = semboller(elf)
    say = Iz(w, elf)
    usb, nvme, sata = imajlar(w, {}, masaustu=elf.read_bytes())
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800), smp=1,
              qemu_ek=say.ek, ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        assert len(q.call('query-cpus-fast')) == 1
        c = acilis_konsolu(w, q, p, ser)
        x, y = hucre()
        uygulama_hucre(c, x, y, '> ')
        bos_masa_bellek(c, sim)
        acilis(c, say, kaydet)

        def goruntu():
            gen, yuk, veri = screendump(q.f, w/'kare.ppm', q.response)
            assert (gen, yuk) == (1280, 800)
            return veri

        def kare(ad, olay):
            bos_masa_bellek(c, sim)
            ilk = goruntu()
            cubuk = c.sayi('hiz173_cubuk')
            piksel = c.sayi('ksv_sunulan_piksel')
            bas = say.yol_iz.stat().st_size
            once = say.oku()
            t = monotonic_ns()
            olay()
            ms = (monotonic_ns()-t)/1e6
            bos_masa_bellek(c, sim)
            fark = say.fark(once)
            iz = say.olay(bas)
            alan = c.sayi('ksv_sunulan_piksel')-piksel
            # Görüntü farkı gibi pay da ilk 776 satırdan gelir. Bağımsız
            # saat güncellemelerini ayrıca raporla, bütçeden gizleme.
            saat = c.sayi('hiz173_cubuk')-cubuk
            alan -= saat
            ek = dict(cubuk=saat)
            if ad == 'tus':
                irq = next(n for k, n in iz if k == 'kdl_ps2_irq')
                gop = next(n for k, n in iz if k == 'ksv_gop_dikdortgen' and n > irq)
                ek.update(irq_sunum=gop-irq, qmp_ms=round(ms, 3))
            # Görev çubuğunun saati değişen piksel sayısına girmez.
            son = goruntu()
            n = 1280*(800-24)*3
            degisen = sum(ilk[i:i+3] != son[i:i+3] for i in range(0, n, 3))
            assert 0 < degisen <= alan, (ad, degisen, alan)
            kaydet(ad, sum(fark.values()), piksel=alan, bayt=4*alan, degisen=degisen,
                   rgb=sha256(son[:n]).hexdigest(),
                   # `term_govde` tek çağıranına gömülebilir (iç simge, D-1641): iki simge birlikte ölçülür.
                   govde=sum(fark.get('masaustu/'+k, 0) for k in ('term_govde', 'term_gorunum')),
                   glif=fark.get('masaustu/term_glif_ciz', 0), sicak=Counter(fark).most_common(6), **ek)

        bx, by = baslik()
        git(c, bx+12, by+3)
        kare('fare', lambda: git(c, bx+24, by+3))
        dugme_bekle(c, True)
        kare('surukle', lambda: (git(c, bx+36, by+3), uygulama_hucre(c, x+12, y, '> ')))
        dugme_bekle(c, False)
        x += 12
        kare('tus', lambda: (tus_bekle(c, 'a', True), uygulama_hucre(c, x, y, '> a', istem=True)))
        tus_bekle(c, 'a', False)
        # Geçmişe en az bir ayırt edilebilir satır gönder. Boş geçmişte
        # PgUp da tam kare üretir, fakat kaydırma gerçekleşmez.
        for _ in range(32):
            tus_vur(c, 'ret')
            bos_masa_bellek(c, sim)
        # Sürüklemenin böldüğü kareler ilk tam çizimde bir kez yeniden gönderilir.
        # Enter artık tüm pencereyi çizmediği için bu işi ölçümden önce bitir.
        for ad in ('pgup', 'pgdn'):
            tus_vur(c, ad)
            bos_masa_bellek(c, sim)
        kare('kaydir', lambda: tus_vur(c, 'pgup'))
        assert b'PANIK' not in c.output()
