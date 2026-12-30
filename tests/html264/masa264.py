"""Kurulu masaüstünde yerel HTML dosyasını olay döngüsünden aç."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from duzen import Duzen, EL, KITAP
sys.path.insert(0, 'tests/masa261')
from masa import KAYNAK, HOME, END, ENTER, ESC, bekle, ctrl, degis, kaynak, m, oku

GERI, ILERI = (331, 4), (333, 4)
DIZIN = '/ev/is/'


def senaryolar():
    s = Duzen(EL['belge'])
    metin = ''.join(x[0] for x in s.harf)
    yol = DIZIN+'belge.html'
    yield 'ac', [f'yol135="{yol}"; ac135=masa_belge_tur(yol135);'], (
        f't.tur==MENU_TARAYICI ve t.pid==0 ve dizi_boyut(t.web.belge.harfler)=={len(metin)}')
    yield 'asagi', [336], 't.web.kaydir==1'
    yield 'yukari', [328], 't.web.kaydir==0'
    yield 'sayfa', [337], 't.web.kaydir==t.konsol.satirlar-3 ve t.web.kaydir>1'
    yield 'onceki', [329], 't.web.kaydir==0'
    yield 'son', [END], 't.web.kaydir==web_son_satir(&t) ve t.web.kaydir>0'
    yield 'bas', [HOME], 't.web.kaydir==0'
    yield 'bul', [ctrl('f'), 'bölüm', ENTER], f't.web.eslesme_bas=={metin.index("bölüm")}'
    yield 'yine', [61], f't.web.eslesme_bas=={metin.index("bölüm",metin.index("bölüm")+1)}'
    yield 'yok', [ctrl('f'), 'zz', ENTER], 't.web.eslesme_bas<0 ve kag_esit(t.web.ileti,"Eşleşme bulunamadı")'
    yield 'iptal', [ctrl('f'), 'a', ESC], 't.web.girdi==0'
    yield 'ters', [(15, 1)], 't.web.bag_odak==1 ve t.web.kaydir>0'
    yield 'tab', [15], 't.web.bag_odak==0 ve t.web.kaydir==2'
    yield 'capa', [ENTER], f'kag_esit(web_adres(&t.web),"{yol}#son") ve t.web.kaydir==web_son_satir(&t) ve t.web.kaydir>2'
    yield 'geri', [GERI], 't.web.konum==0 ve t.web.kaydir==2'
    yield 'ileri', [ILERI], 't.web.konum==1 ve t.web.kaydir==web_son_satir(&t) ve t.web.kaydir>2'
    yield 'kitap', [(15, 1), ENTER], ('kag_esit(t.web.belge.baslik,"stdlib::fft · KEMGU") ve '
                                      't.web.kaydir>0 ve t.web.hedef>0 ve t.pid==0')
    yield 'sinir', [ILERI], 't.web.konum==2'
    yield 'dal', [GERI, ctrl('l'), DIZIN+'index.html', ENTER, ILERI], (
        f't.web.adet==3 ve t.web.konum==2 ve t.pid==0 ve dizi_boyut(t.web.belge.baglar)=={len(kitap("index").bag)}')
    yield 'son_bag', [(15, 1)], f't.web.bag_odak=={len(kitap("index").bag)-1} ve t.web.kaydir>0'
    yield 'dis', [ENTER], 'kag_esit(t.web.ileti,"Bağlantı adresi geçersiz") ve t.pid==0 ve t.web.konum==2'
    yield 'eski_sinir', [ctrl('l'), DIZIN+'eski.html', ENTER], 't.web.bolge!=0 ve dizi_boyut(t.web.kaynak)==65537'
    yield 'buyuk', [ctrl('l'), DIZIN+'buyuk.html', ENTER], 't.web.bolge==0 ve kag_esit(t.web.ileti,"Sayfa 1 MiB sınırını aşıyor")'
    yield 'don', [GERI, GERI], 't.web.kaydir>0 ve kag_esit(t.web.belge.baslik,"Kitaplık başvurusu · KEMGU")'
    yield 'sozluk', [ctrl('l'), DIZIN+'sozluk.html', ENTER, (15, 1)], 't.web.bag_odak==1'
    yield 'eksik', [ENTER], 't.web.hedef<0 ve kag_esit(t.web.ileti,"Hedef yok. Adresi denetleyin.")'
    yield 'yeniden', [GERI, HOME, 15, ENTER], 't.web.hedef>0 ve t.pid==0'


def kitap(ad):
    return Duzen((KITAP/(ad+'.html')).read_text(encoding='utf-8'))


def kos(w, kod, kare=True):
    dizi = list(senaryolar())
    adlar = [a for a, _, _ in dizi]
    assert len(set(adlar)) == len(adlar) == 27
    s = kaynak(kod, dizi, False)
    if kare:
        for ad in ('ac', 'eksik'):
            isaret = f'kag_satir("OK261 {ad}");'
            s = degis(s, isaret, isaret+' bekle261(olay);')
    p = w/'masaustu.kem'
    p.write_text(s, encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    isler = {p.name: p.read_bytes() for p in KITAP.glob('*.html')}
    isler['sozluk.html'] = EL['sozluk'].encode()
    isler.update({'belge.html': EL['belge'].encode(), 'eski.html': b'a'*(2**16+1),
                  'buyuk.html': b'a'*(2**20+1)})
    veri = {'is': isler, 'bin': {elf.name: elf.read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\nsaat_dilimi=+03:00\n'}}
    disk = m.disk_kur(w, veri, yonetici=True)
    imaj = Path('build/kem_os.img').resolve()
    with m.kabuk_ac(w/'ac', imaj, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (k, q, _):
        m.yonetici_giris(k)
        try:
            if kare:
                bekle('ilk', k.seri.read_bytes, lambda b: b'OK261 ac\n' in b, sure=8, surec=k.surec)
                t = m.Tablet(w, k, q, imaj)
                m.hucre(t, *m.gorunum139.yalin(2, satir=3), 'Giriş', on=0x9dd9ff, sure=3)
                print('HTML264 PSF Giriş')
                t.vurus('ret')
                bekle('çapa', k.seri.read_bytes, lambda b: b'OK261 eksik\n' in b, sure=10, surec=k.surec)
                m.hucre(t, *m.gorunum139.yalin(2, satir=2), 'Hedef yok.', sure=3)
                print('HTML264 PSF eksik çapa')
                t.vurus('ret')
            b = bekle('son', k.seri.read_bytes, lambda b: b'BITTI261\n' in b, sure=20, surec=k.surec)
        finally:
            print(k.seri.read_bytes()[-900:].decode('utf-8', errors='replace'))
    assert b.count(b'GIRIS HAZIR') == b.count(b'BITTI261\n') == 1
    durum = re.findall(r'(OK|RET)261 (\w+)\n', b.decode('utf-8', errors='replace'))
    assert [a for _, a in durum] == adlar
    hata = [a for sonuc, a in durum if sonuc != 'OK']
    print('HTML264 ARM64', len(dizi)-len(hata), '/', len(dizi), hata)
    return hata


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='m264-') as td:
        assert not kos(Path(td).resolve(), oku(KAYNAK))
