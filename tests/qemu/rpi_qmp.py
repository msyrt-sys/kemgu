"""Pi kapısının fiziksel bellek ve QMP erişimleri, PC imajı bağımlılığı olmadan."""
import json
import subprocess


class Qmp:
    def __init__(self, dosya):
        self.dosya = dosya
        assert 'QMP' in json.loads(dosya.readline())
        self.call('qmp_capabilities')

    def call(self, ad, arg=None):
        istek = {'execute': ad, 'arguments': arg or {}}
        self.dosya.write(json.dumps(istek).encode()+b'\n')
        while True:
            yanit = json.loads(self.dosya.readline())
            if 'event' not in yanit:
                assert 'return' in yanit, yanit
                return yanit['return']


def bellek(q, w, a, n):
    yol = w/'bellek.bin'
    yol.unlink(missing_ok=True)
    q.call('pmemsave', {'val': a, 'size': n, 'filename': str(yol)})
    b = yol.read_bytes()
    assert len(b) == n
    return b


def sayac(q, w, a):
    return int.from_bytes(bellek(q, w, a, 8), 'little')


def semboller(elf):
    nm = subprocess.check_output(['llvm-nm', '--defined-only', elf], text=True)
    return {ad: int(a, 16) for a, _, ad in (s.split() for s in nm.splitlines())}
