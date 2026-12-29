"""Dalga 100 olumsuz kontrolleri. İzlenen dosyaları değiştirme."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from kapi.ekran100 import KIPLER, denetle, ilk, model
from masa_ozet import ozetler


def ekran():
    for g, y in KIPLER:
        normal = model(g, y)

        def gunluk(v):
            return b'\n'.join([f'MASAUSTU HAZIR {g}x{y}'.encode(), *ozetler(v, g, y, ilk(g))])+b'\n'

        temiz = gunluk(normal)
        assert denetle(temiz) == (g, y)
        renk = bytearray(normal)
        renk[3*(ilk(g)[2]*g+ilk(g)[1])] ^= 1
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


def imlec(kok):
    # Derleyici modülleri çalışma dizininden okur. Yalnız testin gerektirdiği
    # kaynakları kopyala ve her denemede ayrı bir ikili bağla.
    vt = Path('drivers/ekran/vt.kem')
    for yol in [vt, Path('drivers/ekran/konsol.kem'), Path('drivers/ortak/utf8.kem'),
                Path('drivers/ortak/bayt.kem'), Path('tests/drivers/ekran/sarma100_test.kem')]:
        (kok/yol).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(yol, kok/yol)
    for ad, degisiklik, kod in [
            ('temiz', [], 0),
            ('devam', [('dizi_yaz(k.devam,k.y,1)', 'dizi_yaz(k.devam,k.y,0)')], 3),
            ('imleç', [('eğer dolu ve değil d.sar', 'eğer yanlış')], 6)]:
        degistir(vt, kok/vt, degisiklik)
        ir = kok/'sarma.ll'
        with ir.open('wb') as cikti:
            subprocess.run([Path('build/kemgu').resolve(), '--llvm', 'tests/drivers/ekran/sarma100_test.kem'],
                           cwd=kok, stdout=cikti, check=True)
        ikili = kok/ad
        subprocess.run(['clang', '-x', 'ir', ir, '-x', 'none', 'build/kdl_runtime.o',
                        'build/kdl_runtime_mmio.o', '-o', ikili], check=True)
        sonuc = subprocess.run([ikili], timeout=30)
        assert sonuc.returncode == kod, (ad, sonuc.returncode)
        print('KIRMIZI' if kod else 'OK', ad, kod)


def onarim(kok, derleyici, secim):
    import gop100
    import kabuk100
    import masa100
    from bekle import BeklemeAsimi

    if secim - {'kabuk'}:
        masa100.hazirla(kok, derleyici)

    # VT boyutlandırmasını kapatmak Ayarlar satırlarını da gizler.
    # Tek kaynak değişikliği, tek ELF ve tek konukla nedeni ayır.
    def derle(eski, yeni):
        kaynak = degistir(Path('test/kullanici/masaustu.kem'), kok/'masaustu.kem', [(eski, yeni)])
        masa100.derle(derleyici, kaynak, kok/'masaustu.elf')

    def kirmizi(ad, islem, hedef, eski, yeni):
        if ad not in secim:
            return
        derle(eski, yeni)
        try:
            masa100.kos(masa100.katman(kok, ad), islem, yalniz_resim=ad == 'zoom')
        except BeklemeAsimi as hata:
            # Derleme, açılış, beklenmeyen bir hücre ya da ölü VM başarı sayılmaz.
            if hedef not in hata.ad or hata.kod is not None:
                raise
            print('KIRMIZI', ad, hata.ad, flush=True)
        else:
            raise AssertionError(ad)

    # Boyut değişmeyince komut satırı sarılmaz ve çıktı bir satır yukarı kayar.
    kirmizi('sarma', 'terminal', "' (104, 160)",
            'eğer denetimler ve vt_boyutla(', 'eğer yanlış ve vt_boyutla(')
    kirmizi('klasor', 'dosya', 'İşlem tamamlandı',
            '(*p).sonuc=sis_olustur_dizin(hedef);', '(*p).sonuc= -22;')
    kirmizi('zoom', 'dosya', '2x resim',
            'değişken z: tam32=tr.galeri.yakin;', 'değişken z: tam32=1;')
    kirmizi('izleyici', 'izle', 'Süreç 1 ',
            'metin_birlestir("Süreç ",masa_izleme_sayi(n,is+928))',
            'metin_birlestir("Süreç ",masa_izleme_sayi(n+1,is+928))')
    kirmizi('ayar', 'ekran', "'Ayarlar' (120, 104)",
            'fd=sis_ac("/ayarlar/ekran",0);', 'fd= -1;')
    if 'gop' in secim:
        derle('eğer oturum ve ekran_gen>=640', 'eğer oturum ve kip>0 ve ekran_gen>=640')
        try:
            gop100.kos(masa100.katman(kok, 'gop'), (1366, 768))
        except ValueError as hata:
            if 'Bölge uyuşmadı' not in str(hata):
                raise
            print('KIRMIZI GOP 1366', hata)
        else:
            raise AssertionError('GOP 1366')

    kirmizi('kesme', 'terminal', "'^C'",
            't.kesildi=sis_sinyal_gonder(t.pid,15)==0;', 't.kesildi=yanlış;')
    kirmizi('cakisma', 'dosya', 'Hedef zaten var',
            'eğer sis_bilgi(hedef,(*p).is)==0', 'eğer yanlış')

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
    p.add_argument('--imlec', action='store_true')
    p.add_argument('--deney', nargs='+', choices=DENEYLER, default=DENEYLER)
    a = p.parse_args()
    if a.imlec:
        with TemporaryDirectory(dir='build', prefix='vt100-') as tmp:
            imlec(Path(tmp).resolve())
        sys.exit(0)
    paketler()
    ekran()
    if a.onarim:
        with TemporaryDirectory(dir='build', prefix='s100-') as tmp:
            onarim(Path(tmp).resolve(), a.onarim, set(a.deney))
