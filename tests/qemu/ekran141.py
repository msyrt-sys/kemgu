"""Dört GOP kipinde gerçek tuşlar, düğmeler, ileti kutuları ve PSF denetimi."""
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from bekle import BeklemeAsimi, bekle
from calisma_dizini import kusur_kaydet
from dalga33_pencere_kahin import git
from dalga42_masaustu_kahin import dugme_bekle, tus_vur
from ekran135 import KIPLER, bellek_bekle, derle, kos, m
from tus141 import kaynak
from kosucu.masa120 import ciz

from gorunum139 import BEYAZ, ON, SECIM, ARAC as DUGME, ODAK, IC


def bul(veri, gen, sablon, sat=None):
    """Glifin iç satırını tara, ardından tüm fiziksel pikselleri doğrula."""
    w, h = sablon.size
    ham = sablon.tobytes()
    satir = max(range(h), key=lambda i: len(set(ham[i*w*3:(i+1)*w*3])))
    iz = ham[satir*w*3:(satir+1)*w*3]
    i = veri.find(iz)
    while i >= 0:
        y, x = divmod(i//3, gen)
        y -= satir
        if i % 3 == 0 and (sat is None or y == sat) and y >= 0 and x+w <= gen and all(
                veri[3*(j*gen+x):3*(j*gen+x+w)] == ham[3*k*w:3*(k+1)*w]
                for k, j in enumerate(range(y, y+h))):
            return x, y
        i = veri.find(iz, i+1)


def dene(c, kare, boy, oran):
    bozulan = set()
    arac_y = None

    def beklenen(ad, arka=DUGME, on=BEYAZ):
        im = Image.frombytes('RGB', (len(ad)*8, 16), ciz(ad, arka, on))
        im = im.resize((im.width*oran, im.height*oran), Image.Resampling.NEAREST)

        def oku():
            ekran, _ = kare()
            gen, yuk = ekran.size
            assert (gen, yuk) == boy
            veri = ekran.tobytes()
            # Terminalin araç çubuğunda da Kopyala ve Yapıştır var.
            # Yalnız odaklı pencerenin başlığının hemen altını kabul et.
            sat = None
            if arka in (DUGME, 0x123862):
                sat = arac_y+oran*int(arka == 0x123862)
            yer = bul(veri, gen, im, sat)
            # Görev çubuğu yeni başlıktan önce çizilebilir.
            if yer and arka == ODAK and yer[1] >= yuk-32*oran:
                return None
            if yer and ad not in bozulan:
                # Sağ alt fiziksel pikseli değiştir. Aynı yer eşleşmemeli.
                x, y = yer
                b = bytearray(veri)
                b[3*((y+im.height-1)*gen+x+im.width-1)] ^= 1
                assert bul(b, gen, im, sat) != yer, ad
                bozulan.add(ad)
            return yer
        try:
            return bekle(f'{boy} ×{oran} {ad}', oku, surec=c.p, sure=12)
        except BeklemeAsimi:
            kusur_kaydet('kusur141', lambda f: kare()[0].save(f, format='PPM'))
            raise

    def tus(ad, *ek):
        tus_vur(c, ad, *ek)

    def tikla(ad, arka=DUGME):
        x, y = beklenen(ad, arka)
        # İmleci yazının solundaki iç boşlukta tut. IRQ tüketimi tek başına
        # uygulamanın basışı çizdiğini göstermez.
        git(c, x-6*oran, y+7*oran)
        dugme_bekle(c, True)
        if arka == DUGME:
            assert beklenen(ad, 0x123862) == (x, y+oran)
        dugme_bekle(c, False)

    def menu(ad, n):
        nonlocal arac_y
        tus('f1', 'alt')
        beklenen('Masaüstünden çık', 0x101720, 0xf98d8d)
        for _ in range(n):
            tus('down')
        beklenen(ad, SECIM)
        tus('ret')
        _, y = beklenen(ad, ODAK, ON)
        arac_y = y+32*oran

    beklenen('Terminal 1', ODAK, ON)
    tus('f9')
    beklenen('yanıt vermiyor', ODAK, ON)
    tus('ret')
    beklenen('TR-Q  Büyük harf kapalı', 0x384c65, ON)
    beklenen('Parolanı unuttuysan yöneticine başvur', 0x384c65, ON)
    tus('ret')
    beklenen('Terminal 1', ODAK, ON)
    menu('Dosyalar', 1)
    beklenen('Yapıştır')
    tikla('Kopyala')
    beklenen('Önce bir dosya seçin', 0x2b1a20, 0xffe4e6)
    tus('esc')
    tus('f4', 'alt')
    menu('Düzenle', 1)
    tus('a')
    tikla('Kaydet')
    tikla('Klasör')
    beklenen('Seç')
    tikla('Vazgeç')
    beklenen('Klasör')
    tus('esc')
    tus('f1', 'alt', 'shift')
    tikla('Bilgisayarı kapat', 0x101720)
    beklenen('Kayıtsız belgeler silinecek.', 0x101720)
    tus('h')
    tus('f4', 'alt')
    beklenen('Kaydetmeden kapat? E/H', 0x101720)
    tus('e')
    menu('Ayarlar', 2)
    tikla('Ağ')
    beklenen('Kablolu; Wi-Fi yok', ODAK, ON)
    tus('f1')
    tus('up')
    tus('down')
    tikla('Tarih ve saat', SECIM)
    # %200'de seçimin altına gelen istemin ilk harfi imleçle örtüşebilir.
    # Tüm glifleri karşılaştırmadan önce imleci üst kenara taşı.
    git(c, 8, 8)
    beklenen('YılAyGünSaatDakika', IC, ON)
    tus('esc')
    assert len(bozulan) >= 12
    print(boy, oran, 'ölçek, klavye ve fare OK, piksel sabotajı', len(bozulan), flush=True)


def main():
    with TemporaryDirectory(dir='build', prefix='ekran141-') as td:
        w = Path(td).resolve()
        derle(w, kaynak())
        bellek_bekle()
        m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
        for oran in (1, 2):
            for boy in KIPLER:
                kos(w, boy, lambda c, kare: dene(c, kare, boy, oran), oran)


if __name__ == '__main__':
    main()
