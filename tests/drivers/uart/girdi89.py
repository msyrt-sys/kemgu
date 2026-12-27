"""ARM virtio halkalarında QMP ile gönderilen girişleri bağımsız say."""
from os import cpu_count, getloadavg
from pathlib import Path
import ramfb_eski
from tempfile import TemporaryDirectory
import struct
import subprocess
from time import monotonic, sleep

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, bellek, olay
from masa_ozet import arm_hazir
from bekle import bekle


def halka(w, q, semboller, ad):
    # avt_kuyruk, sahipten itibaren ilk hizalı 4 KiB sayfayı kullanır.
    adres, = struct.unpack('<Q', bellek(w, q, semboller[ad], 8))
    assert adres
    dma = (adres+4095) & -4096

    def oku():
        veri = bellek(w, q, dma+1024, 260)
        hazir, = struct.unpack_from('<H', veri, 2)
        gelen, = struct.unpack_from('<H', veri, 258)
        return (hazir-64) % 65536, gelen
    return oku


def karisik(q, i):
    olay(q, 'key', {'down': i % 2 == 0, 'key': {'type': 'qcode', 'data': 'shift'}})
    olay(q, 'abs', {'axis': 'x', 'value': 24000+100*(i % 2)})


def yuk(w, c, q, saniye):
    nm = subprocess.check_output(['llvm-nm', ramfb_eski.imaj().with_suffix('.elf')], text=True)
    simge = {s.split()[-1]: int(s.split()[0], 16) for s in nm.splitlines() if len(s.split()) == 3}
    oku = [halka(w, q, simge, isim) for isim in ('avk_sahip', 'avt_sahip')]
    def say():
        return [f() for f in oku]

    assert say() == [(0, 0), (0, 0)]
    # Konak zaman dilimini kaçırdığında birikmiş işi tek anda yığma.
    # Çiftler en az 3 ms aralıklı, ortalama 4 ms. Süreyi de ayrıca sına.
    bas = monotonic()
    once = bas-.004
    bekleyen = 0
    for i in range(250*saniye):
        # QEMU vCPU'yu uzun süre zamanlamasa da bir sonraki 16 çift için
        # yer ayır. Düşeni yeniden yollama. Bekleme toplam süreye dahildir.
        if i and i % 16 == 0:
            durum = say()
            bekleyen = max(bekleyen, *(i-a//2 for a, _ in durum))
            if any(a < 2*i-32 for a, _ in durum):
                bekle('16 rapora yer', say, lambda v: all(a >= 2*i-32 for a, _ in v),
                      aralik=.001, surec=c.surec)
        kalan = max(bas+i/250, once+.003)-monotonic()
        if kalan > 0:
            sleep(kalan)
        once = monotonic()
        karisik(q, i)
    son = bekle('İki kuyruk boş', say, lambda v: all(a == b for a, b in v), surec=c.surec)
    sure = monotonic()-bas
    # Her veri olayı ardından EV_SYN. Kullanılan ve tekrar sunulan iki
    # tanıtıcının da sayılması, yalnız üreticinin ilerlemesini başarı saymaz.
    n = 250*saniye
    kayip = [n-b//2 for _, b in son]
    print('GİRDİ saniye', round(sure, 3), 'beklenen', 2*n, 'halkalar', son,
          'bekleyen tepe', bekleyen, 'kayıp klavye/tablet', *kayip, flush=True)
    # Kayıp her koşulda sıfır olmalı. Üretici konuğu beklediği için süre konağın yüküyle uzar: hız sınırı ancak
    # işlemci sayısından az iş varken anlamlıdır.
    assert son == [(2*n, 2*n)]*2 and saniye-.5 < sure
    if sure >= saniye*1.1:
        is_sayisi, cpu = getloadavg()[0], cpu_count()
        assert is_sayisi > cpu, f'Hız düştü: {sure:.1f} sn, yük {is_sayisi:.0f}/{cpu}'
        print(f'GİRDİ HIZ ÖLÇÜLEMEDİ: {sure:.1f} sn, konak yükü {is_sayisi:.0f}/{cpu}', flush=True)
    # Tek QMP paketiyle 64 tanıtıcıya sığmayan bir rapor.
    adet = 64
    q.call('input-send-event', {'events': [
        {'type': 'key', 'data': {'down': i % 2 == 0, 'key': {'type': 'qcode', 'data': 'shift'}}}
        for i in range(adet)]})
    karisik(q, 0)
    karisik(q, 1)
    bitis = bekle('Taşma sonrası iki işaret', say,
                  lambda v: v[1] == (2*n+4, 2*n+4) and v[0][0] == v[0][1], surec=c.surec)
    # QEMU sığmayan raporu bütün olarak atar. İki son işaret hâlâ
    # iletilmeli. Dolu VM'nin reddini sessiz başarı olarak sayma.
    tasma = adet - (bitis[0][1]-2*n-4)
    print('GİRDİ TAŞMA rapor 1, reddedilen olay', tasma, 'son', bitis, flush=True)
    assert tasma == adet


def kos(saniye):
    with TemporaryDirectory(dir='build', prefix='g89-') as tmp:
        w = Path(tmp).resolve()
        with kabuk_ac(w/'vm', ramfb_eski.imaj().resolve(), True,
                      dosyalar={'ayarlar': {'sistem.cfg': b'ekran=1024x768\n'}}, ek=EK) as (c, q, _):
            c.yaz(b'baslat masaustu oturum\n')
            hazir = arm_hazir(c)[0]
            assert hazir == b'MASAUSTU HAZIR 1024x768', hazir
            yuk(w, c, q, saniye)
            c.yaz(b'q')
            c.bekle(ISTEM)


if __name__ == '__main__':
    kos(60)
