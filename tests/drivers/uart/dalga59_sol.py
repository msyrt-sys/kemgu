"""127.0.0.1 üzerinde AMT 14 karşı ucu. İstemcinin kodlayıcısını kullanmaz."""
from contextlib import contextmanager
from hashlib import md5
import socket
from threading import Thread
import unittest
import sys
import os

sys.path.insert(0, 'tools/g6')
import sol
import yonlendirme
from dalga58_g6 import Yerel


def sun(s, olay):
    s.settimeout(4)
    with s.makefile('rb') as f:
        def al(n):
            b = f.read(n)
            assert len(b) == n
            return b

        def istek():
            b = al(9)
            assert b[:4] == bytes([19, 0, 0, 0])
            n = int.from_bytes(b[5:], 'little')
            assert n < 512
            veri = al(n)
            assert b'ornek-satir' not in veri
            return b[4], veri

        def yanit(tur, durum, veri):
            s.sendall(bytes([20, durum, 0, 0, tur]) + len(veri).to_bytes(4, 'little') + veri)

        assert al(8) == bytes([16, 0, 0, 0]) + b'SOL '
        s.sendall(bytes([17]) + bytes(11) + b'\x02HP')
        assert istek() == (0, b'')
        yanit(0, 0, bytes([4]))
        tur, ilk = istek()
        if tur != 4:
            yanit(tur, 1, b'')
            olay.append('ret')
            return
        assert ilk == b'\x05admin\0\0\x13/RedirectionService\0\0\0\0'
        yanit(4, 1, b'\x03lab\x04test\x04auth')
        tur, veri = istek()
        assert tur == 4
        a = []
        while veri:
            assert len(veri) > veri[0]
            a.append(veri[1:1+veri[0]])
            veri = veri[veri[0]+1:]
        assert a[:4] == [b'admin', b'lab', b'test', b'/RedirectionService']
        assert a[5] == b'00000001' and a[7] == b'auth'
        h1 = md5(b'admin:lab:ornek-satir').hexdigest()
        h2 = md5(b'POST:/RedirectionService').hexdigest()
        bekle = md5(f'{h1}:test:00000001:{a[4].decode()}:auth:{h2}'.encode()).hexdigest()
        if a[6].decode() != bekle:
            yanit(4, 1, b'')
            olay.append('özet reddedildi')
            return
        yanit(4, 0, b'')
        assert al(21)[0] == 32
        s.sendall(bytes([33]) + bytes(22))
        assert al(9)[0] == 39
        s.settimeout(3.4)
        try:
            assert al(8)[0] == 43
        except TimeoutError:
            olay.append('zaman')
            return
        for kod, boy in [(41, 10), (33, 23), (36, 8)]:
            s.sendall(bytes([kod]) + bytes(boy-1))
        s.sendall(bytes([42]) + bytes(7) + b'\x05\0ke')
        s.sendall(b'mgu')
        olay.append('veri')


@contextmanager
def yerel():
    olay = []
    with socket.socket() as dinle:
        dinle.settimeout(6)
        dinle.bind(('127.0.0.1', 0))
        dinle.listen()
        def calistir():
            try:
                with dinle.accept()[0] as bag:
                    sun(bag, olay)
            except Exception as e:
                olay.append(e)
        t = Thread(target=calistir)
        t.start()
        try:
            yield dinle.getsockname(), olay
        finally:
            t.join()
            if olay and isinstance(olay[-1], Exception):
                raise olay[-1]


class Deneme(Yerel):
    def test_veri(self):
        with yerel() as (adres, olay):
            with sol.oturum("ornek-satir", *adres) as fd:
                self.assertEqual(os.read(fd, 5), b'kemgu')
        self.assertEqual(olay, ['veri'])

    def test_yanlis_parola(self):
        with yerel() as (adres, olay):
            with self.assertRaises(ValueError):
                with sol.oturum('yanlis', *adres):
                    self.fail('SOL açılmamalı')
        self.assertEqual(olay, ['özet reddedildi'])

    def test_ret(self):
        with yerel() as (adres, olay):
            with socket.create_connection(adres, timeout=5) as s:
                s.sendall(bytes([16, 0, 0, 0])+b'SOL ')
                yonlendirme.oku(s, 15)
                yonlendirme.sor(s, 0, b'', 0)
                with self.assertRaises(ValueError):
                    yonlendirme.sor(s, 1, b'', 0)
        self.assertEqual(olay, ['ret'])

    def test_nabizsiz(self):
        with yerel() as (adres, olay):
            with socket.create_connection(adres, timeout=5) as s:
                yonlendirme.baslat(s, 'ornek-satir')
                self.assertEqual(s.recv(1), b'')
        self.assertEqual(olay, ['zaman'])


if __name__ == '__main__':
    unittest.main()
