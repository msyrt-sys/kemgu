"""186'nın iki fiziksel okuma alt sınırını kapalı kipte koru."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import struct
import subprocess
import sys


def simge(imaj, ad):
    tablo = subprocess.check_output(['llvm-nm', imaj.with_suffix('.elf')], text=True)
    deger, = [int(s.split()[0], 16) for s in tablo.splitlines() if s.split()[-1:] == [ad]]
    return deger


def kapat(w, imaj):
    # ARM Image yükleme adresi linker/bare-metal-aarch64.ld ile aynı.
    ofset = simge(imaj, 'afd_onbellek_acik') - 0x40080000
    ham = bytearray(imaj.read_bytes())
    assert ofset >= 0 and struct.unpack_from('<Q', ham, ofset) == (1,)
    struct.pack_into('<Q', ham, ofset, 0)
    hedef = w/'kapali.img'
    hedef.write_bytes(ham)
    shutil.copyfile(imaj.with_suffix('.elf'), hedef.with_suffix('.elf'))
    return hedef


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='kapali193-') as td:
        p = kapat(Path(td), Path('build/kem_os.img'))
        print('186 fiziksel okuma deneyi, dosya önbelleği kapalı', flush=True)
        subprocess.run([sys.executable, '-Bu', '-X', 'utf8', *sys.argv[1:], '--imaj', p], check=True)
