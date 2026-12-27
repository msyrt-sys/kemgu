"""Derlenebilen tekil bozmaları yalnız geçici imajlarda sınar."""
from pathlib import Path
from unittest.mock import patch
from dalga12_kahin import ovmf_yeniden_esle
from seri_akis import SeriAkis
from dalga101 import fp, yigin, omur, kanal


def yankilar():
    # Renk dizisini iki okumaya böl. Rakamlar tuş yankısı sayılmamalı.
    komut = b'map -r\rfs0:\\startup.nsh\r'
    for kes in (False, True):
        with patch('dalga12_kahin.socket.socket') as soket:
            uart = soket.return_value.__enter__.return_value
            gelen = []
            for c in komut[:-1]:
                gelen.extend((b'\x1b[0', b'm', b'Shell>' if c == 13 else bytes([c])))
            if kes:
                gelen = gelen[:2]+[b'']
            uart.recv.side_effect = gelen
            try:
                assert ovmf_yeniden_esle(Path('.'), b'Shell> ')
            except EOFError:
                assert kes
            else:
                assert not kes
            yollanan = b''.join(c.args[0] for c in uart.sendall.call_args_list)
            assert yollanan == (b'm' if kes else komut)
    from io import BytesIO
    akis = SeriAkis(None, BytesIO(b'x'*8191+b'ABCD'))
    assert akis.bekle(b'AB') == b'x'*8191+b'AB'
    assert akis.bekle(b'CD') == b'CD'
    print('UART bölünmüş yankı, eksik yankı ve kalan veri doğrulandı')


if __name__ == '__main__':
    yankilar()
    for ad in ('arm', 'x86'):
        fp(ad, True)
        yigin(ad, True)
        omur(ad, 100, True)
        kanal(ad, 2, 2, sabotaj='sira')
        kanal(ad, 2, 2, sabotaj=True)
        kanal(ad, 2, 2, maske_olc=True)
        kanal(ad, 2, 2, yerlesik=True, maske_olc=True)
        kanal(ad, 2, 2, sabotaj='maske')
        kanal(ad, 2, 2, yerlesik=True, sabotaj='maske')
