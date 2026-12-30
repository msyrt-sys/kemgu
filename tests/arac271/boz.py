"""İzlenen dosyalara yazmadan her bozmayı taze konuk ve imajda dene."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).parent
BOZMALAR = [
    ('senaryo', 'yanit(TAM), son=TAM)', 'yanit(TAM[::-1]), son=TAM)', 'AssertionError: duz.txt'),
    ('senaryo', "f'identity\\r\\nRange: bytes={ofset}-'", "f'identity\\r\\nRange: bytes={ofset+1}-'", 'AssertionError: (\'/kalan\''),
    ('cozumle', 'Ad çözülemedi.', 'DNS.', "AssertionError: ('dns'"),
    ('sunucu', 'Geçersiz port.', 'Port.', "AssertionError: ('port'"),
    ('sunucu', 'Geçersiz CGI seçeneği.', 'CGI.', "AssertionError: ('secenek'"),
    ('indir', 'tam adres yazın.");\n                ver 2;', 'tam adres yazın."); ver 1;', "AssertionError: ('indir'"),
    ('indir', 'Bağlantı kurulamadı.', 'Bağlantı.', "AssertionError: ('kapali'"),
    ('indir', 'Kaynağa erişilemedi.', 'Kaynak.', "AssertionError: ('yok'"),
    ('indir', 'Boyut sınırı aşıldı.', 'Boyut.', "AssertionError: ('sinir'"),
    ('indir', 'Yanıt doğrulanamadı.', 'Yanıt.', "AssertionError: ('yanlis'"),
    ('indir', 'Çok fazla yönlendirme var.', 'Döngü.', "AssertionError: ('dongu'"),
    ("indir", "indir başlıyor ", "indir bekliyor ", "AssertionError: b'indir bekliyor"),
    ("senaryo", "indir bayt {len(veri)}", "indir bayt {len(veri)+1}", "AssertionError: ('ilerleme'"),
    ("senaryo", "'indir', c.bitir(), 143", "'indir', c.bitir(), 130", "AssertionError: ('indir', '^C"),
    ("senaryo", "== '130\\n'", "== '143\\n'", "AssertionError: ('satır iptali',"),
    ("senaryo", "'up': False", "'up': True", "AssertionError: ('hat kapalı'"),
    ("senaryo", "s.sendall(yanit(ON))", "s.sendall(yanit(ON[::-1]))", "AssertionError: sonra"),
    # Önce ilk soket çağrısını geçici ENOBUFS yap. Aynı akış yeniden
    # deneme kapalıyken aşağıdaki dinleme tanısıyla durmalı.
    ("sunucu", "değişken fd: tam64=kag_dinle(port,1,8);", "değişken fd: tam64= -105;", "ARAC271 OK"),
    ("sunucu", "deneme<20", "deneme<0", "AssertionError: b'Port dinlenemedi."),
    ("kos", "arm, pc = sonuclar", "sonuclar['x86_64']['dns'] = ('', 0)\n        arm, pc = sonuclar", "AssertionError: ('mimari farkı', ['dns'])"),
    ("senaryo", "('iki.txt', 200, ON)", "('iki.txt', 200, ON[::-1])", "AssertionError: iki.txt"),
    ("senaryo", "URL+'/sayfa\\n'+TAM.decode()", "URL+'/yanlis\\n'+TAM.decode()", "AssertionError: ('sayfa'"),
    ("indir", "değişken n: tam64=kh_indir_kip(&değişken o,url,dosya,azami,devam);", "değişken n: tam64= -105;", "ARAC271 OK"),
    ("indir", "n== -105 ve o.ag<0", "n== -104 ve o.ag<0", "AssertionError: ('indir', 'indir hata -105"),
    ("senaryo", "adet = c.say()-once\n        b = sonuc", "adet = 0\n        b = sonuc", "AssertionError: ('adres', 0)"),
    ("ek", "tik >= 950", "tik >= 2000", "AssertionError: ('/baslik'"),
]


def kaynak_yolu(ad):
    kem = Path('test/kullanici')/(ad+'.kem')
    return kem if kem.is_file() else D/(ad+'.py')


def boz(ad, eski, yeni, iz):
    with TemporaryDirectory(dir='build', prefix='boz271-') as td:
        kaynak = kaynak_yolu(ad)
        yollar = list(D.glob('*.py'))
        if kaynak.suffix == '.kem':
            yollar.append(kaynak)
        for p in yollar:
            s = p.read_text(encoding='utf-8')
            if p.name == 'kos.py' and kaynak.suffix == '.kem':
                yer = "Path('test/kullanici')/(ad+'.kem')"
                assert s.count(yer) == 1
                s = s.replace(yer, f"(Path('{td}/{ad}.kem') if ad=='{ad}' else {yer})")
            if p.stem == ad:
                assert s.count(eski) == 1, eski
                if eski == 'n== -105 ve o.ag<0':
                    yer = 'değişken n: tam64=kh_indir_kip(&değişken o,url,dosya,azami,devam);'
                    assert s.count(yer) == 1
                    s = s.replace(yer, 'değişken n: tam64= -105;')
                if eski == 'deneme<20':
                    yer = 'değişken fd: tam64=kag_dinle(port,1,8);'
                    assert s.count(yer) == 1
                    s = s.replace(yer, 'değişken fd: tam64= -105;')
                s = s.replace(eski, yeni)
            (Path(td)/p.name).write_text(s, encoding='utf-8', newline='')
        kip = sys.argv[1:] if ad == 'kos' else ['--tek', 'arm64']
        if ad == 'ek':
            kip.append('--uzun')
        if eski.startswith('adet ='):
            kip.append('--olc')
        r = subprocess.run([sys.executable, '-B', str(Path(td)/'kos.py'), *kip],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=150)
        son = r.stdout.decode().splitlines()[-1]
        rc = 0 if iz == 'ARAC271 OK' else 1
        assert r.returncode == rc and son.startswith(iz), (eski, r.returncode, son)
        print('RED' if rc else 'KABUL', eski, son[:100], flush=True)


if __name__ == '__main__':
    import os
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ELF_ONBELLEK'] = '1'
    # Konuk açmadan önce bütün değiştirme noktalarının tekilliğini denetle.
    for ad, eski, yeni, iz in BOZMALAR:
        assert eski != yeni and kaynak_yolu(ad).read_text(encoding='utf-8').count(eski) == 1, (ad, eski)
    for b in BOZMALAR:
        boz(*b)
