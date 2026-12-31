"""Başlarken sayfasını küçük USB imajında gerçek tuşlarla ve ekranla doğrula."""
import gorunum139
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import monotonic

from baglam import baglam
from gorunum139 import ODAK, ALT, BEYAZ, SECIM, DIZIN, ON, IPUCU, PASIF, baslik
from bekle import bekle
from boru_kahin import BoruConsole
from calisma_dizini import kusur_kaydet
from dalga12_kahin import boot
from dalga42_masaustu_kahin import uygulama_hucre
from dalga58_pxe import derle
from kisa_yardim import kisa_yardim
from surec_elf import derle as elf
from surec_imaj import usb_hazirla


def adimlar(metin):
    ilk = metin.split('## Başlarken\n', 1)[1].split('\n<div', 1)[0]
    satirlar = re.findall(r'^(\d+)\. (.+)$', ilk, re.M)
    if [n for n, _ in satirlar] != list('1234567') or 'okuna iki kez' not in satirlar[1][1]:
        raise ValueError('Başlarken adım sırası veya ok sayısı')
    adim = [[a or b or c for a, b, c in re.findall(
        r'\*\*([^*]+)\*\*|`([^`]+)`|“([^”]+)”', s)] for _, s in satirlar]
    if (list(map(len, adim)) != [1, 4, 2, 5, 2, 2, 2]
            or adim[1][:2] != ['Alt+F1', 'Aşağı'] or adim[3][0] != 'Ctrl+S'
            or adim[4][0] != 'Alt+F4' or adim[5][0] != 'Esc'
            or adim[6] != ['kapat', 'Enter']
            or any(adim[i][j] != 'Enter' for i, j in [(1, 3), (2, 1), (3, 3)])
            or not re.fullmatch(r'/ram/[a-z]+\.txt', adim[3][2])
            or not re.fullmatch('[a-z]+', adim[2][0])):
        raise ValueError('Başlarken tuş, metin veya hedef')
    return adim


def ilk_gun(w, metin):
    ac, menu, yaz, kayit, kapat, cik, _ = adimlar(metin)
    masa = (w / 'masaustu.elf').read_bytes()
    # kurulum77.x86 ile aynı deneme belleği. İkinci disk ve ağ kartı yok.
    esp, _ = usb_hazirla(w, {'masaustu.elf': masa}, masaustu=masa,
                         dosyalar={'yardim.txt': kisa_yardim()})
    with boot(w, esp, esp, esp, klavye='ps2', gop_coz=(1280, 800), ram='512M', sata_takili=False,
              nvme_takili=False, ag_aygitlari=('-nic', 'none')) as (q, p, s):
        c = BoruConsole(w, q, p, s)
        # PSF glifleri ve pencere renkleri, doğrudan ekran görüntüsündeki baytlarla.
        uygulama_hucre(c, *baslik(), ac[0], arka=ODAK)
        c.vurus('f1', 'alt')
        for _ in range(2):
            c.vurus('down')
        uygulama_hucre(c, 20, 611, menu[2], on=BEYAZ, arka=SECIM)
        c.vurus('ret')
        uygulama_hucre(c, *baslik(2), menu[2], arka=ODAK)
        c.input(yaz[0])
        uygulama_hucre(c, *gorunum139.belge(2), yaz[0])
        c.vurus('s', 'ctrl')
        uygulama_hucre(c, *gorunum139.istem(), kayit[1], arka=ALT)
        c.input(kayit[2])
        uygulama_hucre(c, *gorunum139.durum(), kayit[4], arka=ALT)
        c.vurus('f4', 'alt')
        uygulama_hucre(c, *baslik(), kapat[1], arka=ODAK)
        c.vurus('esc')
        c.expected = bekle('Masaüstü çıkışı', c.output, lambda b: re.search(
            rb'\[MASAUSTU\.ELF pid=\d+ cikis=0\]\nKABUK_HAZIR\n\Z', b), surec=p, sure=20)
        uygulama_hucre(c, 8, 8, cik[1], on=BEYAZ, arka=0x102040, satirlar=40)
        if c.expected.count(b'MASAUSTU HAZIR ') != 1 or s.read_bytes().count(b'KEMGU EFI GIRIS') != 1:
            raise ValueError('Tek USB açılışı bekleniyordu')
        # Kayıt iletisine ek olarak disk içeriğini bağımsız oku. shutdown kapat ve Enter gönderir.
        c.run('cat ' + kayit[2], (yaz[0] + '\n').encode())
        c.shutdown()
    print('Başlarken 7/7 · menü, başlıklar, not, kayıt, kabuk, içerik ve kapanış OK', flush=True)


def kos():
    bas = monotonic()
    metin = Path('belgeler/kullanici/ilk_gun.md').read_text(encoding='utf-8')
    with TemporaryDirectory(dir='build', prefix='k137-') as td:
        w = Path(td).resolve()
        with ThreadPoolExecutor(2) as havuz:
            cekirdek = havuz.submit(derle, w, 'kemgu')
            for ad in ('masaustu', 'dosyalar'):
                elf('build/kemgu', Path('test/kullanici', ad + '.kem'), w / (ad + '.elf'))
            cekirdek.result()
        try:
            ilk_gun(w, metin)
            baglam(w)
        except Exception:
            kare = w / 'uygulama-hucre.ppm'
            if kare.exists():
                kusur_kaydet('kusur137', lambda f: f.write(kare.read_bytes()))
            raise
    sure = monotonic() - bas
    print(f'Kılavuz 137 · {sure:.1f} sn')
    if sure >= 300:
        raise SystemExit('Kılavuz kapısı beş dakikayı aştı')


if __name__ == '__main__':
    kos()
