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
    ("senaryo", "c.bitir(), 143", "c.bitir(), 130", "AssertionError: ('indir', '^C"),
    ("senaryo", "== '130\\n'", "== '143\\n'", "AssertionError"),
    ("senaryo", "'up': False", "'up': True", "AssertionError: ('hat kapalı'"),
    ("senaryo", "s.sendall(yanit(ON))", "s.sendall(yanit(ON[::-1]))", "AssertionError: sonra"),
]


def boz(ad, eski, yeni, iz):
    with TemporaryDirectory(dir='build', prefix='boz271-') as td:
        kaynak = Path('test/kullanici')/(ad+'.kem')
        yollar = list(D.glob('*.py'))
        if kaynak.exists():
            yollar.append(kaynak)
        assert any(p.stem == ad for p in yollar)
        for p in yollar:
            s = p.read_text(encoding='utf-8')
            if p.name == 'kos.py' and kaynak.exists():
                yer = "Path('test/kullanici')/(ad+'.kem')"
                assert s.count(yer) == 1
                s = s.replace(yer, f"(Path('{td}/{ad}.kem') if ad=='{ad}' else {yer})")
            if p.stem == ad:
                assert s.count(eski) == 1, eski
                s = s.replace(eski, yeni)
            (Path(td)/p.name).write_text(s, encoding='utf-8', newline='')
        r = subprocess.run([sys.executable, '-B', str(Path(td)/'kos.py'), '--tek', 'arm64'],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        son = r.stdout.decode().splitlines()[-1]
        assert r.returncode == 1 and son.startswith(iz), (eski, r.returncode, son)
        print('RED', eski, son[:100], flush=True)


if __name__ == '__main__':
    import os
    os.environ['KEMGU_ELF_ONBELLEK'] = '1'
    for b in BOZMALAR:
        boz(*b)
