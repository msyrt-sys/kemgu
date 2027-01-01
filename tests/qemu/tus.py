"""QMP tuşlarını konuk tükettikçe yolla. Hatada ekrandaki komutu ve tuş zamanlarını ver.

QEMU'nun USB klavye kuyruğu 16 olay tutar, doluyken gelen olayı sessizce atar.
Zamanlayıcının ilerlemesi raporun tüketildiğini göstermez: tik kesmede sayılır,
rapor kabuk döngüsünde okunur. Yavaş vCPU'da kuyruk bu yüzden taşıyordu.
Basma ve bırakma tek çağrıda kuyruğa girer. `send-key` bırakmayı QEMU ana döngüsündeki
zamanlayıcıya bırakır. Yüklü konakta bu bir saniye gecikti, konuk basılı kalan harfi
yineledi (`baslllllat`).
"""
from collections import deque
import struct
import time

from bekle import bekle
from psf_kahin import ekran_metni, screendump


class Vurucu:
    """`say`, konuğun tükettiği basma ve bırakma sayısını veren birikimli sayaçtır."""
    def __init__(self, komut, say, surec=None, *, sure=8):
        self.komut, self.say, self.surec = komut, say, surec
        self.sure = sure
        self.iz = deque(maxlen=64)
        self.bas = time.monotonic()
        # Geç tüketilen bir Enter bırakması sonraki tuşların hedefini kaydırmaz.
        self.hedef = say()

    def an(self):
        return round((time.monotonic()-self.bas)*1000)

    def yolla(self, ad, gonder, olay, *, eksik=0):
        """`olay` kadar girdiyi yolla ve sonuncu `eksik` dışında tüketilmesini bekle."""
        self.hedef += olay
        gerek = self.hedef-eksik
        kayit = dict(ad=ad, bas=self.an(), son=None, sayac=None, hedef=self.hedef)
        self.iz.append(kayit)
        gonder()

        def oku():
            kayit['sayac'] = self.say()
            return kayit['sayac']
        bekle(f'{ad!r} girdisinin tüketilmesi', oku, lambda n: n >= gerek,
              sure=self.sure, aralik=.002, surec=self.surec)
        kayit['son'] = self.an()

    def vur(self, ad, *degistiriciler):
        tuslar = [*degistiriciler, ad]
        # Enter komut başlatır. Bırakması komut bitince tüketilebilir.
        self.yolla('+'.join(tuslar), lambda: vur_birak(self.komut, tuslar),
                   2*len(tuslar), eksik=int(ad == 'ret'))

    def ozet(self):
        return ' '.join(f"{k['ad']}@{k['bas']}→{'?' if k['son'] is None else k['son']}"
                        f"({k['sayac']}/{k['hedef']})" for k in self.iz)


def tani(hata, f, yol, yanit, vurucu):
    """Asıl hataya ekrandaki komut yankısını ve tuş izini ekle."""
    gen, yuk, px = screendump(f, yol, yanit)
    satirlar = [s for s in ekran_metni(px, gen, yuk) if s]
    return AssertionError(f'{hata}\nekranın son satırları: {satirlar[-6:]!r}\n'
                          f'tuş izi, ms (tüketilen/yollanan): {vurucu.ozet()}')


def gonder(komut, tuslar, tutma_ms=None):
    """Menü ve tekil tuş: bırakmayı QEMU'nun sanal saati verir. Yüklü konakta gecikebilir."""
    veri = {'keys': [{'type': 'qcode', 'data': t} for t in tuslar]}
    if tutma_ms is not None:
        veri['hold-time'] = tutma_ms
    return komut('send-key', veri)


def vur_birak(komut, tuslar):
    """Basmaları ve ters sırada bırakmaları aynı anda kuyruğa koy."""
    return komut('input-send-event', {'events': [
        {'type': 'key', 'data': {'down': bas, 'key': {'type': 'qcode', 'data': t}}}
        for bas, sira in ((True, tuslar), (False, tuslar[::-1])) for t in sira]})


def ps2_bayt(ad):
    # Set 1 genişletilmiş tuşta hem basış hem bırakma E0 ile başlar.
    return 2 if ad in ('up', 'down', 'left', 'right', 'delete', 'insert', 'home', 'end',
                       'pgup', 'pgdn', 'alt_r', 'ctrl_r', 'meta_l', 'meta_r') else 1


def kabuk_vur(konsol, ad, *degistiriciler):
    """Klavye değişebildiği için her vuruşta etkin aygıtı ve sayacını yeniden oku."""
    tuslar = [t for t in degistiriciler if t] + [ad]
    assert all(t in konsol.qcodes for t in tuslar)

    def say(ad, n=8):
        return int.from_bytes(konsol.mem(konsol.symbols[ad], n), 'little')

    usb = say('kl_hid_indeksi', 4) < 0x80000000
    if usb:
        kayit = say('bh_kayitlar')

        def rapor():
            return konsol.mem(kayit+56, 8)

        # Önceki tuş bırakılmadan taban alınırsa geç bırakma yeni vuruşun
        # raporu sayılır ve basılı harfli taban bir daha hiç görülmez (KVM).
        # Basılı AltGr vb. ilk bayttadır, korunur.
        once = bekle('Önceki tuş bırakıldı', rapor, lambda r: not any(r[2:]),
                     sure=8, surec=konsol.p, aralik=.002)
        sayac = say('kl_rapor_sayisi')

        def oku():
            artis = say('kl_rapor_sayisi') - sayac
            return artis, rapor() if ad != 'ret' and artis >= 2 else None

        def alindi(durum):
            artis, son = durum
            return artis >= 1 if ad == 'ret' else artis >= 2 and son == once
    else:
        halka = say('ps2_irq_klavye')

        def konum():
            return struct.unpack('<QQ', konsol.mem(halka, 16))

        ilk = konum()[1]
        beklenen = 2 * sum(map(ps2_bayt, tuslar))

        def oku():
            r, w = konum()
            return r, w, (w-ilk) % 1024

        def alindi(durum):
            r, w, artis = durum
            # Enter uzun bir komut başlatabilir. Bırakma yayımlanmalı.
            return (ad == 'ret' or r == w) and artis >= beklenen

    vur_birak(konsol.q.call, tuslar)
    bekle('Tüketilen tuş '+ad, oku, alindi, sure=8, surec=konsol.p,
          aralik=.002, saat=konsol.acilis_saati)
