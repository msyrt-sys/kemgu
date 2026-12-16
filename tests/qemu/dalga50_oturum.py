"""QMP ile ayrı masaüstleri, aynı PID'ye dönüş ve bekleyen işin UID'si."""
import argparse
from hashlib import sha256
from pathlib import Path

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import derle
from surec_imaj import imajlar


def hesap(ad, kimlik, parola):
    tuz = sha256(ad.encode()).hexdigest()[:32]
    ozet = sha256((tuz + parola).encode()).hexdigest()
    return f'{ad}:{kimlik}:100:/ev/{ad}:{tuz}:{ozet}\n'.encode()


def kos(w, derleyici, kaynak, ornek):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    masa, tanik = w / 'masaustu.elf', w / 'tanik.elf'
    derle(derleyici, kaynak, masa)
    derle(derleyici, 'test/kullanici/dalga50_oturum_tanik.kem', tanik)
    veri = hesap('ada', 1000, 'ada50giris') + hesap('bora', 1001, 'bora50giris')
    usb, nvme, sata = imajlar(w, {tanik.name: tanik.read_bytes()}, masaustu=masa.read_bytes(),
                              ek_dizinler={'sistem': {'kullanicilar': veri}, 'ada': {}, 'bora': {}})
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
              ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)

        def gir(ad, parola, dogru=True):
            uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=0xffffff, arka=0x326fb2)
            bas = len(c.output())
            c.input(ad)
            uygulama_hucre(c, 64, 68, 'Parola (gizli)', on=0xffffff, arka=0x17283b)
            c.input(parola)
            hedef = f'GIRIS {ad}\n'.encode() if dogru else b'giris basarisiz'
            bekle('Yerel giriş sonucu', c.output, lambda s: hedef in s[bas:], surec=p)

        def degistir():
            tus_vur(c, 'l', 'meta_l')
            uygulama_hucre(c, 32, 32, 'Masaüstü kilitli', arka=0x384c65)
            _, ekran = uygulama_hucre(c, 32, 96, 'F2 Kullanıcı değiştir', arka=0x384c65)
            ornek.write_bytes(ekran.read_bytes())
            tus_vur(c, 'f2')
            uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=0xffffff, arka=0x326fb2)
            assert c.sayi('ks_masa_pid') == 0

        gir('ada', 'ada50giris')
        uygulama_hucre(c, 72, 92, '> ')
        ada_pid = c.sayi('ks_masa_pid')
        c.input('calistir /ev/bin/tanik.elf')
        uygulama_hucre(c, 72, 92, 'Başladı UID=1000', satirlar=8)
        degistir()
        gir('bora', 'ada50giris', False)
        gir('bora', 'bora50giris')
        uygulama_hucre(c, 72, 92, '> ')
        assert c.sayi('ks_masa_pid') > ada_pid > 0
        c.input('pwd')
        uygulama_hucre(c, 72, 92, '/ev/bora', satirlar=8)
        c.input('calistir /ev/bin/tanik.elf isaret')
        uygulama_hucre(c, 72, 92, 'İşaret kaydedildi', satirlar=8)
        degistir()
        gir('ada', 'ada50giris')
        uygulama_hucre(c, 72, 92, 'Sürdü UID=1000', satirlar=8)
        assert c.sayi('ks_masa_pid') == ada_pid
        assert b'ada50giris' not in c.output() and b'bora50giris' not in c.output()
        q.call('quit')
        assert p.wait(timeout=5) == 0
    print('Kullanıcı değişimi, iki masaüstü, parola reddi ve bekleyen sürecin UID’si doğrulandı')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    a = p.parse_args()
    kos(a.calisma.resolve(), a.derleyici, a.kaynak, a.ornek)
