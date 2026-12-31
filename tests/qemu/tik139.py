"""Üretim ELF’sinde gerçek tablet basışını, bırakmayı ve kutu odağını sına."""
import gorunum139
from pathlib import Path
from tempfile import TemporaryDirectory

from dalga43_arm import git, sol
from ekran135 import KAYNAK, bellek_bekle, m

ARACLAR = {
    0: 'Kopyala Ctrl+C|Yapıştır Ctrl+V|Geçmiş PgUp',
    1: 'Yardım F1|Aç Enter|Kopyala Ctrl+C|Yapıştır Ctrl+V|Görünüm F2|Ara Ctrl+F|Dizin F4|Kopya F5|Taşı F6|Çöp F7',
    2: 'Kaydet Ctrl+S|Bul Ctrl+F|Geri al Ctrl+Z',
    3: 'Yaklaştır +|Sığdır 0|Önceki Sol|Sonraki Sağ',
    4: 'Ağ F1|Tema F3|Arayüz F10|Seç Enter',
    6: 'Süre F2|Çekirdek F3|Sonlandır Del',
}


def dene(c):
    def dugme(x, etiket, basili=False):
        m.hucre(c, x+8, 136+int(basili), etiket, on=0xffffff,
                arka=0x123862 if basili else 0x223042)

    def onay():
        m.hucre(c, *gorunum139.kutu(1280, 800), 'Kaydetmeden kapat? E/H', arka=0x101720, on=0xffffff)
        m.hucre(c, *gorunum139.kutu(1280, 800, aciklama=True), 'Değişiklikler silinecek.', arka=0x101720, on=0xffffff)

    m.odak(c, 1)
    for no, araclar in ARACLAR.items():
        m.menu(c, no, 0, True)
        m.hucre(c, *gorunum139.baslik(2), m.UYG[no], arka=m.ODAK)
        x = 120
        for arac in araclar.split('|'):
            ad = arac.rsplit(' ', 1)[0]
            dugme(x, ad)
            # Sağ alt iç piksel basılı rengi vermeli. Dışarıda bırakınca işlem yok.
            sag = x+16+8*len(ad if no == 1 else arac)
            git(c.q, sag-1, 155, 1280, 800)
            sol(c.q, True)
            git(c.q, 1180, 640, 1280, 800)
            dugme(x, ad, True)
            sol(c.q, False)
            dugme(x, ad)
            x = sag+6
        if no == 0:
            c.input('cd /ev/yok')
            m.hucre(c, *gorunum139.kutu(1280, 800), 'Dizin açılamadı.', arka=0x2b1a20, on=0xffe4e6)
            c.tikla(620, 410)
            dugme(120, 'Kopyala')
        if no == 1:
            c.tikla(130, 141)
            m.hucre(c, *gorunum139.durum(), 'Yardım', arka=m.ALT)
            dugme(120, 'Geri')
            c.tikla(130, 141)
            dugme(120, 'Yardım')
            c.tikla(207, 141)
            m.hucre(c, *gorunum139.kutu(1280, 800), 'Önce oklarla bir dosya seçin', arka=0x2b1a20, on=0xffe4e6)
            c.vurus('esc')
            dugme(120, 'Yardım')
        if no == 2:
            c.tikla(265, 145)
            m.hucre(c, *gorunum139.istem(), 'Bul:', arka=m.ALT)
            c.vurus('esc')
            c.vurus('a')
            c.vurus('f4', 'alt')
            onay()
            c.tikla(130, 141)
            onay()
            c.tikla(530, 410)
            dugme(120, 'Kaydet')
            c.vurus('f4', 'alt')
            onay()
            c.tikla(626, 410)
        if no == 4:
            c.tikla(130, 141)
            dugme(120, 'Geri')
            c.tikla(130, 141)
            dugme(120, 'Ağ')
        if no == 6:
            c.tikla(130, 141)
            m.hucre(c, *gorunum139.hucre(2, 49, 12), 'Bellek %  10 dk')
        if no != 2:
            c.vurus('f4', 'alt')
        m.odak(c, 1)
        print(m.UYG[no], 'basış ve bırakma OK', flush=True)


def main():
    bellek_bekle()
    with TemporaryDirectory(dir='build', prefix='tik139-') as td:
        w = Path(td).resolve()
        m.derle('build/codegen', KAYNAK, w/'masaustu.elf', arm=True)
        veri = {'bin': {'masaustu.elf': (w/'masaustu.elf').read_bytes()},
                'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
        disk = m.disk_kur(w, veri, yonetici=True)
        img = Path('build/kem_os.img').resolve()
        bellek_bekle()
        with m.kabuk_ac(w/'arm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
            c = m.Tablet(w, s, q, img)
            m.yonetici_giris(s)
            dene(c)
            c.vurus('esc')
            s.bekle(m.ISTEM)
            s.komut('sonuc', b'0\n')


if __name__ == '__main__':
    main()
