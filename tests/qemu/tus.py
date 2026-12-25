"""QMP tuşlarını konuk tükettikçe yolla. Hatada ekrandaki komutu ve tuş zamanlarını ver.

QEMU'nun USB klavye kuyruğu 16 olay tutar, doluyken gelen olayı sessizce atar.
Zamanlayıcının ilerlemesi raporun tüketildiğini göstermez: tik kesmede sayılır,
rapor kabuk döngüsünde okunur. Yavaş vCPU'da kuyruk bu yüzden taşıyordu.
Bırakmayı QEMU sanal saatiyle yollar. Konakta iki QMP çağrısının arası açılınca
basılı kalan tuş yarım saniye sonra yineleniyordu.
"""
from collections import deque
import time

from bekle import bekle
from psf_kahin import ekran_metni, screendump


class Vurucu:
    """`say`, konuğun tükettiği basma ve bırakma sayısını veren birikimli sayaçtır."""
    def __init__(self, komut, say, surec=None, *, sure=8, tutma_ms=2):
        self.komut, self.say, self.surec = komut, say, surec
        self.sure, self.tutma_ms = sure, tutma_ms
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
        self.yolla('+'.join(tuslar), lambda: self.komut('send-key', {
            'keys': [{'type': 'qcode', 'data': t} for t in tuslar],
            'hold-time': self.tutma_ms}), 2*len(tuslar), eksik=int(ad == 'ret'))

    def ozet(self):
        return ' '.join(f"{k['ad']}@{k['bas']}→{'?' if k['son'] is None else k['son']}"
                        f"({k['sayac']}/{k['hedef']})" for k in self.iz)


def tani(hata, f, yol, yanit, vurucu):
    """Asıl hataya ekrandaki komut yankısını ve tuş izini ekle."""
    gen, yuk, px = screendump(f, yol, yanit)
    satirlar = [s for s in ekran_metni(px, gen, yuk) if s]
    return AssertionError(f'{hata}\nekranın son satırları: {satirlar[-6:]!r}\n'
                          f'tuş izi, ms (tüketilen/yollanan): {vurucu.ozet()}')
