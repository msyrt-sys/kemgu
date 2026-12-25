"""Soğuk açılışta konak saatinde seri dönüm noktaları ve konuk TSC farkları."""
from pathlib import Path
import re
from time import monotonic_ns

from bekle import bekle, seri_oku
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar


def soguk(w):
    elf = w/'masaustu.elf'
    derle('build/codegen', Path('test/kullanici/masaustu.kem'), elf)
    usb, nvme, sata = imajlar(w, {}, masaustu=elf.read_bytes())
    iz = {}
    adlar = (b'KEMGU EFI GIRIS', b'KEMGU EFI DEVIR', b'KABUK_HAZIR\n', b'MASAUSTU HAZIR ')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none'), ram='512M',
              gop_coz=(1024, 768), baslatma=lambda: iz.update(bas=monotonic_ns())) as (_, p, seri):
        def oku():
            ham = seri_oku(seri)
            simdi = monotonic_ns()
            for ad in adlar:
                if ad in ham:
                    iz.setdefault(ad, simdi)
            return ham

        ham = bekle('ilk masaüstü', oku, lambda v: b'MASAUSTU HAZIR 1024x768\n' in v,
                    sure=90, aralik=.002, surec=p)
        # EFI'nin ekran ve seri çıkışları DEVIR satırını iki kez iletebilir.
        assert ham.count(adlar[1]) in (1, 2)
        assert all(ham.count(ad) == 1 for ad in (adlar[0], *adlar[2:])), ham[-512:]
        assert list(iz) == ['bas', *adlar]
        carpan = int(re.search(rb'^ACILIS_CEVRIM_MS (\d+)$', ham, re.M)[1])
        once = iz['bas']
        for ad in adlar:
            print('D93 KONAK', ad.decode().strip(), (iz[ad]-once)/1e6, (iz[ad]-iz['bas'])/1e6)
            once = iz[ad]
        t = 0
        for ad, n in re.findall(rb'^ACILIS_TSC (\w+) (\d+)$', ham, re.M):
            assert int(n) >= t
            print('D93 TSC', ad.decode(), (int(n)-t)/carpan, int(n)/carpan, flush=True)
            t = int(n)
