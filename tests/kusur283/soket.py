"""Tek kullanımlık dosyayla ilk bağlantıda -105 üret. Yalnız yerel HTTP eşi."""
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, 'tests/arac271')
from kos import konuk
from senaryo import TAM, URL, VERI, istek, sonuc, yanit


def dene(pc, arm, boz):
    oku = Path.read_bytes

    def girdi(p):
        b = oku(p)
        if p.name == 'kem_http.kem':
            yer = 'işlev kh_bagla(u: HttpUrl) -> tam64 {'.encode()
            assert b.count(yer) == 1
            b = b.replace(yer, yer+b'\n    '+ 'eğer sis_sil("/ev/veri/bir.txt")==0 { ver -105; }'.encode())
            if boz:
                assert b.count(b'fd== -105 ve i<butce') == 1
                b = b.replace(b'fd== -105 ve i<butce', b'fd== -104 ve i<butce')
        return b

    with TemporaryDirectory(dir='build', prefix='ag283-') as td, socket.socket() as es:
        es.bind(('127.0.0.1', 0))
        es.listen()
        es.settimeout(10)
        with patch.object(Path, 'read_bytes', girdi), konuk(
                Path(td).resolve(), arm, pc, es.getsockname()[1], False) as c:
            c.dosya = VERI.copy()
            del c.dosya['bir.txt']
            assert c.komut('cd /ev') == ''
            assert c.komut('ag ayarla 10.0.2.15/24 10.0.2.2') == 'AG AYAR OK\n'
            c.basla(f'baslat indir --sayfa {URL}/sayfa')
            if boz:
                assert sonuc(c, 'indir', c.bitir(), 1) == ''
            else:
                with istek(es, '/sayfa') as s:
                    s.sendall(yanit(TAM, ek='Content-Type: text/html; charset=utf-8\r\n'))
                    assert sonuc(c, 'indir', c.bitir(), 0) == URL+'/sayfa\n'+TAM.decode()
            assert c.komut('sync') == ''
            print(c.ad, 'RED çıkış 1' if boz else 'OK çıkış 0')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    for arm in (True, False):
        dene(Path(sys.argv[1]), arm, '--boz' in sys.argv)
