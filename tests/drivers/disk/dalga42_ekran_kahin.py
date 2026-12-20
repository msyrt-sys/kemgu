"""PrintScreen çıktısını bağımsız FAT, PSF ve pencere modelleriyle denetle."""

import argparse
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path
import struct

from PIL import Image

from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga33_pencere_kahin import kare, uygulamayi_kapat
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import bildirim_goster, cubuk_goruntu, ekran, tus_vur, uygulama_hucre
from program15_kahin import rtc_yolu
from surec_elf import derle
from surec_imaj import usb_hazirla

GEN, YUK = 1280, 776
KORUNAN = 'Daha önce kaydedilmiş dosya\n'.encode()


def saat(c, yol):
    d = c.q.call('qom-get', {'path': yol, 'property': 'date'})
    return datetime(2000, 1, 1, d['tm_hour'], d['tm_min'], d['tm_sec'])


def doluluk(veri):
    fat = Fat(veri.read())
    fat.verify_info()
    bos, = struct.unpack_from('<I', fat.data, fat.info * 512 + 488)
    return 100 * (fat.count - bos) // fat.count


def sinama(w, elf, ornek=None):
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, 'hedef.img', HEDEF_SEKTOR)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    ag = ('-nic', 'none')
    with boot(w, usb, nvme, sata, klavye='ps2', ag_aygitlari=ag) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'KUR TAMAM\n' in komut(c, 'kur nvme0 --evet')
    veri = bolumler(nvme.disk)[-1]
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b''},
                         '': {'masaustu.elf': elf.read_bytes()},
                         'Resimler': {'ekran_001.png': KORUNAN}})
    beklenen = []
    with boot(w, nvme, nvme, sata, acilis='nvme', xhci=False, klavye='ps2', gop_coz=(1280, 800),
              ag_aygitlari=ag) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        bas = len(c.output())
        rtc = rtc_yolu(c.q)
        komut_satiri = 'baslat /ev/masaustu.elf oturum'
        c.input(komut_satiri)
        pencereler = ((1, 64, 64),)
        for indis, satirlar in enumerate((['> '], ['> echo ekran', 'ekran', '> '])):
            if indis == 1:
                c.input('echo ekran')
            ekran(c, pencereler, 1, (0, 0), {1: satirlar}, 'bağımsız kaynak görüntü',
                  gen=GEN, yuk=YUK, duvar=True)
            uygulama_hucre(c, 1224, 784, ':', arka=0x223249)
            disk = doluluk(veri)
            toplam, = struct.unpack('<I', c.mem(c.sayi('uefi_surec_ayirici') + 24, 4))
            bellek = 100 * (toplam - c.bos_cerceve()) // toplam
            govde = kare(pencereler, 1, (0, 0), {1: satirlar}, gen=GEN, yuk=YUK,
                         denetimler=True, duvar=True)
            once = saat(c, rtc)
            tus_vur(c, 'print')
            sonra = saat(c, rtc)
            sure = (sonra - once).seconds
            assert sure <= 5, (once, sonra)
            # Görev çubuğu QMP RTC'den önceki saniyeyi göstermeye devam edebilir.
            cubuklar = [cubuk_goruntu(GEN, 1, 1, (), bellek, False,
                                     (once + timedelta(seconds=s)).strftime('%H:%M:%S'),
                                     duvar=True, disk=disk)
                        for s in range(-1, sure + 2)]
            beklenen.append((govde, cubuklar))
            bildirim_goster(c, 'Ekran görüntüsü kaydedildi', ornek if indis == 1 else None)
            if indis == 0:
                ekran(c, pencereler, 1, (0, 0), {1: satirlar}, 'bildirim kapandı',
                      gen=GEN, yuk=YUK, duvar=True)
        uygulamayi_kapat(c, bas, komut_satiri)
        c.shutdown()
    fat = Fat(veri.read())
    resimler = next(x for x in fat.directory(fat.root) if x.casefold() == 'resimler')
    kok = f'/{resimler}/'
    dosyalar = {x.casefold(): x for x in fat.get(kok.rstrip('/'))}
    assert fat.get(kok + dosyalar['ekran_001.png']) == KORUNAN
    assert 'ekran_004.png' not in dosyalar
    for i, (govde, cubuklar) in enumerate(beklenen, 2):
        with Image.open(BytesIO(fat.get(kok + dosyalar[f'ekran_{i:03}.png']))) as png:
            assert png.format == 'PNG' and png.mode == 'RGB' and png.size == (GEN, YUK + 24)
            pikseller = png.tobytes()
            assert pikseller[:len(govde)] == govde, (i, 'pencere ve duvar pikselleri')
            assert pikseller[len(govde):] in cubuklar, (i, 'görev çubuğu pikselleri')
    print('DALGA42 PNG OK iki bağımsız PSF karşılaştırması ve önceki dosya korunuyor')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, default=Path('test/kullanici/masaustu.kem'))
    p.add_argument('--ornek', type=Path)
    a = p.parse_args()
    calisma = a.calisma.resolve()
    elf = calisma / 'masaustu.elf'
    derle(a.derleyici, a.kaynak, elf)
    sinama(calisma, elf, a.ornek)
