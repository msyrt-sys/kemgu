"""H5. İmzalı PXE, seri kabuk ve QMP ile bağımsız sayaç ölçümü."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from dalga73_pxe import derle, pxe, qemu_pty, SeriKosucu, uret
from bekle import bekle
from surec_elf import derle as elf


class Bellek:
    def __init__(self, w, q):
        self.yol = w/'ornek.bin'
        self.q = q
        tablo = subprocess.check_output(['nm', '-n', w/'k.elf'], text=True)
        self.adres = {s[2]: int(s[0], 16) for s in map(str.split, tablo.splitlines()) if len(s) == 3}

    def oku(self, adres, boy):
        self.q.call('pmemsave', dict(val=adres, size=boy, filename=str(self.yol)))
        veri = self.yol.read_bytes()
        assert len(veri) == boy
        return veri

    def sayi(self, ad, boy=8):
        return int.from_bytes(self.oku(self.adres[ad], boy), 'little')

    def dogrula(self, ornek):
        # Kabuk boşta, liste ile üst sınırı aynı anda dondur.
        self.q.call('stop')
        try:
            alt = self.adres['__heap_start']
            ust = self.sayi('kem_bump')
            blok = self.sayi('kem_bos')
            kullanilan = ust-alt
            gorulen = set()
            while blok:
                assert alt <= blok <= ust-16 and blok not in gorulen
                gorulen.add(blok)
                boy, blok = struct.unpack('<QQ', self.oku(blok, 16))
                assert 0 < boy <= kullanilan
                kullanilan -= boy
            assert ornek[1] == kullanilan > 0, (ornek, kullanilan)
            # Sekiz süreç kaydı, durum +160 ve ELF girişi +256.
            tablo = self.oku(self.adres['kdl_dilim_tablo'], 8*272)
            girisler = [struct.unpack_from('<Q', tablo, i+256)[0] for i in range(0, len(tablo), 272)
                        if struct.unpack_from('<Q', tablo, i+160)[0] not in (0, 3, 4)]
            assert ornek[2:4] == (sum(978944 if g < 0x54200000 else 8 << 20 for g in girisler),
                                  len(girisler)), ornek
            assert ornek[4:6] == (self.sayi('ag_tcp_etkin', 4), self.sayi('ag_tcp_bitti'))
            assert ornek[6] == 0
        finally:
            self.q.call('cont')


def sayac(s, m):
    assert b'dayanim <sn>' in s.komut('yardim dayanim')
    for arg in ('', '0', '-1', '86401', '1x', '9223372036854775808'):
        assert b'HATA dayanim ' in s.komut('dayanim '+arg)
    assert b'dayanim saniye 1\n' in s.komut('dayanim 1')
    once = 0
    for _ in range(2):
        s.bekle(b'DAYANIM ', 10)
        satir = s.bekle(b'\n', 3)
        es = re.fullmatch(rb't=(\d+) cekirdek_heap=(\d+) kullanici_heap=(\d+) surec=(\d+) '
                          rb'tcp_acik=(\d+) tcp_biten=(\d+) hata=(\d+)\r?\n', satir)
        assert es, satir
        ornek = tuple(map(int, es.groups()))
        assert not once or 1000 <= ornek[0]-once <= 1200, (once, ornek)
        once = ornek[0]
        assert 0 <= m.sayi('kem_tik')*10-once < 500, ornek
        m.dogrula(ornek)
    assert b'dayanim durdu\n' in s.komut('dayanim dur')
    son = m.sayi('kem_tik') + 120
    bekle('durdurma sonrası bir dönem', lambda: m.sayi('kem_tik') >= son, aralik=.05)
    assert b'DAYANIM ' not in s.komut('echo durdu')
    print('Boşta sayaçlar, süre, dur ve QMP OK', ornek, flush=True)


def kos(w, c):
    derle(w, c)
    rd = w/'rd'
    rd.mkdir()
    elf('build/'+c, Path('test/kullanici/merhaba.kem'), rd/'is.elf')
    (w/'test.key').write_bytes(os.urandom(32))
    uret(w/'k.elf', w/'tftp', w/'test.key', 3, '10.0.2.2', c, ramdisk=rd)
    a = pxe(w, w/'tftp')+['-no-reboot']
    with qemu_pty(w, a) as (_, q, h), (w/'seri.jsonl').open('w') as log, SeriKosucu(h, log) as s:
        q.call('cont')
        acilis = s.bekle(sure=150)
        assert acilis.count(b'KEMGU EFI GIRIS') == 1
        assert b'RAMDISK bagli /mnt/agram yazilabilir' in acilis
        sayac(s, Bellek(w, q))
    print('H5', c, 'OK', flush=True)


if __name__ == '__main__':
    if not shutil.which('qemu-system-x86_64') or not Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists():
        print('ATLANDI (QEMU veya OVMF yok)')
    else:
        with TemporaryDirectory(dir='build', prefix='dayanim-') as tmp:
            with ThreadPoolExecutor(max_workers=2) as havuz:
                isler = [havuz.submit(kos, Path(tmp).resolve()/c, c) for c in ('kemgu', 'codegen')]
                for islem in isler:
                    islem.result()
