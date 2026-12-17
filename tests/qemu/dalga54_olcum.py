"""Eşlenmiş TCG açılışları. İki görüntüde de SMBIOS ve ESP tanısı açık."""
import os
from pathlib import Path
from statistics import median
import subprocess
import sys

from acilis_kaydi import icerik
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_kahin import Console, boot
from dalga54_model import G6, tani_disk
from smp_kahin import sayac

KABUK = Path('test/ornekler/kem_os_x86_kabuk.kem')


def hazirla(w, derleyici, acik):
    w.mkdir()
    kaynak = KABUK.read_text(encoding='utf-8')
    for satir in ('bulunan=bulunan|pci_bulunan(kim,sinif);', 'pci_beklenen(uretici,model,bulunan,satirlar);'):
        assert kaynak.count(satir) == 1
        if not acik:
            kaynak = kaynak.replace(satir, '')
    # Yalnız ölçüm imajında, aynı açılışın TSC paydasına göre hesapla.
    if acik:
        bas = 'küresel değişken ks_acilis_ms: tam64 = 0;'
        kaynak = kaynak.replace(bas, bas + ' küresel değişken ks_model_tsc: tam64=0;')
        for ilk, son in [('bulunan=bulunan|pci_bulunan(kim,sinif);', ''),
                         ('değişken uretici: metin=kd_firmware_dizgi(a+336);',
                          'pci_beklenen(uretici,model,bulunan,satirlar);')]:
            assert kaynak.count(ilk) == 1
            i = kaynak.index(ilk)
            j = kaynak.index(son or ilk, i) + len(son or ilk)
            kaynak = (kaynak[:i] + 'değişken olc_bas: tam64=bm_tsc_oku();' +
                      kaynak[i:j] + 'güvensiz { ks_model_tsc=ks_model_tsc+(bm_tsc_oku()-olc_bas); }' + kaynak[j:])
    yol = w / KABUK.name
    yol.write_text(kaynak, encoding='utf-8')
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': str(yol),
        'UEFI_CALISMA_DIZINI': str(w), 'UEFI_DERLEYICI': derleyici})


def olc(w, acik):
    usb, nvme, sata = tani_disk(w)
    ek = ('-nic', 'none', '-smbios', f'type=1,manufacturer=HP,product={G6} PC',
          '-icount', 'shift=3,align=off,sleep=off')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        ms = sayac(q, w, c.symbols['ks_acilis_ms'])
        assert ms > 0
        pay = 0
        if acik:
            model = sayac(q, w, c.symbols['ks_model_tsc'])
            hiz = sayac(q, w, c.symbols['kap_tsc_ms'])
            pay = 100 * model / (ms * hiz)
        c.shutdown()
    rapor = icerik(Fat(usb[0].read()), 'efi/kemgu/donanim.txt')
    assert b'SMBIOS model HP EliteDesk' in rapor
    assert (b'MAKINE HP' in rapor) == acik and (b'EKSIK I219-LM' in rapor) == acik
    return ms, pay


def denetle(paylar):
    assert len(paylar) == 5 and min(paylar) > 0 and max(paylar) <= 1, paylar


def kos(w, derleyici):
    yer = [w / 'eski', w / 'yeni']
    for i in (0, 1):
        hazirla(yer[i], derleyici, i)
    farklar, paylar = [], []
    for tur in range(5):
        t = [0, 0]
        for i in (tur % 2, 1 - tur % 2):
            t[i], pay = olc(yer[i], i)
            if i:
                paylar.append(pay)
        farklar.append(100 * (t[1] - t[0]) / t[0])
        print('D54 AÇILIŞ', derleyici, tur, *t, farklar[-1], paylar[-1], flush=True)
    denetle(paylar)
    print('D54 MEDYAN', derleyici, median(farklar), median(paylar), max(paylar), flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='o54-') as tmp:
        kos(Path(tmp), sys.argv[1])
