"""Dalga 100 olumsuz kontrolleri. İzlenen dosyaları değiştirme."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from kapi.ekran100 import KIPLER, denetle
from masa_piksel import ILK, model
from masa_ozet import ozetler


def ekran():
    for g, y in KIPLER:
        normal = model(g, y)

        def gunluk(v):
            return b'\n'.join([f'MASAUSTU HAZIR {g}x{y}'.encode(), *ozetler(v, g, y, ILK)])+b'\n'

        temiz = gunluk(normal)
        assert denetle(temiz) == (g, y)
        renk = bytearray(normal)
        renk[3*(64*g+64)] ^= 1
        # Bütün çizimi bir piksel sağa kaydır. Bölge adreslerini değiştirme.
        kayik = b''.join(normal[i:i+3]+normal[i:i+3*g-3] for i in range(0, len(normal), 3*g))
        for ad, bozuk in [('renk', gunluk(renk)), ('kayma', gunluk(kayik)),
                          ('çift', temiz*2), ('yarım', temiz[:-1])]:
            try:
                denetle(bozuk)
            except ValueError:
                print('KIRMIZI', g, ad)
            else:
                raise AssertionError((g, ad))


def paketler():
    for ad, paket in [('kabul87', 'paramiko'), ('kahin90', 'blake3')]:
        r = subprocess.run([sys.executable, '-B', '-S', 'tools/kapi/python_paketleri.py', ad],
                           capture_output=True, text=True)
        assert r.returncode == 2 and paket in r.stderr and 'Eksik' in r.stderr, r
        print('KIRMIZI paket', paket)


def degistir(kaynak, hedef, degisiklikler):
    metin = kaynak.read_text(encoding='utf-8')
    for eski, yeni in degisiklikler:
        assert metin.count(eski) == 1, eski
        metin = metin.replace(eski, yeni)
    hedef.write_text(metin, encoding='utf-8')
    return hedef


DENEYLER = ('sarma', 'klasor', 'zoom', 'izleyici', 'ayar', 'gop', 'kesme', 'cakisma', 'kabuk')


def onarim(kok, derleyici, secim):
    import gop100
    import kabuk100
    import masa100
    from bekle import BeklemeAsimi

    if secim - {'kabuk'}:
        masa100.hazirla(kok, derleyici)

    def derle(degisiklikler):
        kaynak = degistir(Path('test/kullanici/masaustu.kem'), kok/'masaustu.kem', degisiklikler)
        masa100.derle(derleyici, kaynak, kok/'masaustu.elf')

    def kirmizi(ad, islem, hedef):
        if ad not in secim:
            return
        try:
            masa100.kos(masa100.katman(kok, ad), islem, yalniz_resim=ad == 'zoom')
        except BeklemeAsimi as hata:
            # Derleme, açılış, beklenmeyen bir hücre ya da ölü VM başarı sayılmaz.
            if hedef not in hata.ad or hata.kod is not None:
                raise
            print('KIRMIZI', ad, hata.ad, flush=True)
        else:
            raise AssertionError(ad)

    # Her deney ayrı bir VM ve aynı ELF'in bağımsız bir davranışını kullanır.
    if secim.intersection(DENEYLER[:6]):
        derle([('eğer denetimler ve vt_boyutla(', 'eğer yanlış ve vt_boyutla('),
               ('(*p).sonuc=sis_olustur_dizin(hedef);', '(*p).sonuc= -22;'),
               ('değişken z: tam32=tr.galeri.yakin;', 'değişken z: tam32=1;'),
               ('masa_izleme_sayi(n,is+928)', 'masa_izleme_sayi(n+1,is+928)'),
               ('fd=sis_ac("/ayarlar/ekran",0);', 'fd= -1;'),
               ('eğer oturum ve ekran_gen>=640', 'eğer oturum ve kip>0 ve ekran_gen>=640')])
    kirmizi('sarma', 'terminal', "1234567890"+masa100.TR+"' (8, 44)")
    kirmizi('klasor', 'dosya', 'İşlem tamamlandı')
    kirmizi('zoom', 'dosya', '2x resim')
    kirmizi('izleyici', 'izle', 'Süreç 1 ')
    kirmizi('ayar', 'ekran', "'Ayarlar' (88, 76)")
    if 'gop' in secim:
        try:
            gop100.kos(masa100.katman(kok, 'gop'), (1366, 768))
        except ValueError as hata:
            if 'Bölge uyuşmadı' not in str(hata):
                raise
            print('KIRMIZI GOP 1366', hata)
        else:
            raise AssertionError('GOP 1366')

    if secim.intersection(('kesme', 'cakisma')):
        derle([('t.kesildi=sis_sinyal_gonder(t.pid,15)==0;', 't.kesildi=yanlış;'),
               ('eğer sis_bilgi(hedef,(*p).is)==0', 'eğer yanlış')])
    kirmizi('kesme', 'terminal', "'^C'")
    kirmizi('cakisma', 'dosya', 'Hedef zaten var')

    if 'kabuk' not in secim:
        return
    w = kok/'kabuk'
    w.mkdir()
    kaynak = degistir(kabuk100.CEKIRDEK, w/kabuk100.CEKIRDEK.name,
                      [('ekran_cift_yaz(kb_alinti_ac(arg));', 'ekran_cift_yaz(arg);')])
    try:
        kabuk100.kos(w, derleyici, kaynak)
    except AssertionError as hata:
        if hata.args != (('echo "a -> b"', b'\n"a -> b"\nKABUK_HAZIR\n'),):
            raise
        print('KIRMIZI tırnak', hata)
    else:
        raise AssertionError('tırnak')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--onarim', metavar='DERLEYICI')
    p.add_argument('--deney', nargs='+', choices=DENEYLER, default=DENEYLER)
    a = p.parse_args()
    paketler()
    ekran()
    if a.onarim:
        with TemporaryDirectory(dir='build', prefix='s100-') as tmp:
            onarim(Path(tmp).resolve(), a.onarim, set(a.deney))
