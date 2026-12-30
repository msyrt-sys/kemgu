"""Dizin ve küçük dosya kapısı: eşlik, bozmalar, sonra iki mimaride komut ve G/Ç tavanı."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = ['tests/dizin212', 'tests/yazma209']
import model
import olc212
import olcum
from imaj197 import bagla

D = Path(__file__).parent
YOKLAMA = {'vblk_flush', 'vblk_zincir'}
ISLER = dict(ekle=16, rastgele=32, tasi=1, dizin=16, kucuk=100, sil=100, liste=1000, ac=1, yok=1)
# Milyon komut. ARM'da aygıtı bekleyen iki döngü sayılmaz, süreleri konağa bağlı.
# Tavan, dalga 220 ölçümünün yaklaşık bir çeyrek üstü.
# Yazma ve FLUSH sayısı tavan değil: bir eksik de bir fazla da hatadır.
TAVAN = {
    'arm': dict(ekle=(8.7, 246, 96), rastgele=(26, 624, 192), tasi=(1.5, 27, 11), dizin=(2.9, 160, 96),
                kucuk=(32, 1528, 912), sil=(12.5, 900, 500), liste=(5.2, 0, 0), ac=(2.3, 0, 0), yok=(2.3, 0, 0)),
    'pc': dict(ekle=(21, 379, 114), rastgele=(58, 1046, 228), tasi=(8, 47, 17), dizin=(11.5, 214, 116),
               kucuk=(90, 2142, 1212), sil=(44, 1206, 604), liste=(10, 0, 0), ac=(5.6, 0, 0), yok=(5.8, 0, 0)),
}


def esle(w):
    """ara.kem ve bayt.kem: sağlam gövde, sonra her bozma beklenen kodla düşer."""
    for ad in ('fs', 'ortak'):
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    for ad in ('ara', 'bayt'):
        shutil.copy(D/(ad+'.kem.in'), w/(ad+'.kem'))
    ara = model.derle(w, 'ara.kem', 'ara')
    with ThreadPoolExecutor(4) as h:
        def dilim(i):
            return subprocess.run([ara, str(i)], timeout=50).returncode
        assert list(h.map(dilim, range(10))) == [0]*10
    print('DIZIN212 ham arama eşliği 100000 dizin, 400000 ad')
    bayt = model.derle(w, 'bayt.kem', 'bayt')
    assert subprocess.run([bayt], timeout=10).returncode == 0
    for uc in '123':
        r = subprocess.run([bayt, uc], timeout=10, capture_output=True)
        assert r.returncode not in (0, 7), (uc, r)
    for prog, dosya, eski, yeni, kod in (
        ('ara', 'fs/fat32_ara', 'eğer r==2 { ver tamam(y); }', 'eğer r!=0 { ver tamam(y); }', {5}),
        ('ara', 'fs/fat32_ara', 'ver s==d.saglama;', 'ver doğru;', {4, 5}),
        ('ara', 'fs/fat32_ara', 'eğer oku_u8(b,a+j)==0 { ver 3; }', '', {4, 5}),
        ('ara', 'fs/fat32_ara', 'değilse { g.tutulu=doğru; }', 'değilse { }', {9}),
        ('ara', 'fs/fat32_ara', 'eğer değil ara_temiz8(w) veya değil ara_temiz8(u) { ver yanlış; }', '', {4, 5}),
        ('ara', 'fs/fat32_ara', 'eğer (e&0x08000000)!=0 { ver yanlış; }', '', {4, 5}),
        ('ara', 'fs/fat32_ara', 'eğer a!=0 ve d.bas==i ve ara_atla', 'eğer a!=0 ve ara_atla', {4, 5}),
        ('ara', 'fs/fat32_ara', 'ver ara_buyuk8(w)!=s.govde', 'ver w!=s.govde', {4, 5}),
        ('ara', 'fs/fat32_ara', 'yanlış; d.bas=i+1; }\n          değilse {', 'yanlış; }\n          değilse {', {3}),
        ('bayt', 'ortak/bayt', '            bayt_boyut_koy(hedef,n);\n', '', {1}),
        ('bayt', 'ortak/bayt', '+(yer olarak tam64);\n            eğer ((src|dst)', ';\n            eğer ((src|dst)', {4}),
    ):
        p = w/'drivers'/(dosya+'.kem')
        s = p.read_text(encoding='utf-8')
        assert s.count(eski) == 1, eski
        p.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')
        r = subprocess.run([model.derle(w, prog+'.kem', 'boz'), *(['0'] if prog == 'ara' else [])],
                           timeout=50, capture_output=True)
        assert r.returncode in kod, (eski, r)
        print('DIZIN212 RED', prog, r.returncode, eski.strip()[:40])
        p.write_text(s, encoding='utf-8', newline='')


class Sayac(olc212.DizinSayac):
    satir = {}

    def bildir(self, ad, n, komut, io, ilk):
        k = sum(v for s, v in komut.items() if s.split('/')[-1] not in YOKLAMA)
        self.satir[ad] = (k/1e6, io['yazma'], io['bosalt'])


def olc(tur, imaj):
    olc212.DizinSayac = Sayac
    Sayac.satir = {}
    with TemporaryDirectory(dir='build', prefix='o212-') as td:
        v = getattr(olcum, tur)(Path(td).resolve(), imaj, ISLER)
        olcum.denetle(v, dict(akis=0, **ISLER))
    kotu = []
    for ad, (tavan, yazma, bosalt) in TAVAN[tur].items():
        k, y, f = Sayac.satir[ad]
        print(f'DIZIN212 {tur} {ad} {k:.2f} M (tavan {tavan}) yazma {y} FLUSH {f}')
        if k > tavan or (y, f) != (yazma, bosalt):
            kotu.append((ad, k, tavan, y, yazma, f, bosalt))
    assert not kotu, kotu


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    if len(sys.argv) == 3:
        olc(sys.argv[1], Path(sys.argv[2]))
        raise SystemExit
    with TemporaryDirectory(dir='build', prefix='k212-') as td:
        w = Path(td).resolve()
        # Ölçümler TCG komutu sayar, bu yüzden adımlar yan yana koşabilir.
        bagla(w/'pc')
        def kendim(tur, imaj):
            subprocess.run([sys.executable, '-B', __file__, tur, imaj], check=True, timeout=120)
        adimlar = [lambda: kendim('arm', 'build/kem_os.img'), lambda: kendim('pc', w/'pc')]
        for i, is_ in enumerate((esle, model.kos, model.etiket)):
            (w/str(i)).mkdir()
            adimlar.append(lambda i=i, is_=is_: is_(w/str(i)))
        with ThreadPoolExecutor(3) as h:
            for r in [h.submit(a) for a in adimlar]:
                r.result()
    print('DIZIN212 OK')
