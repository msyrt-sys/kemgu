"""ARM64 kodunu ve çıktı eşliğini denetle. Adres etkisini ayrı ölç."""
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lig217'))
from lig import ISLER, bagla, calistir, kos, oku, yaz


def govdeler(asm):
    # İşlev sırası değişince LLVM yerel etiketlerdeki işlev numarasını da değiştirir.
    veri = {}
    for ad, govde in re.findall(r'^([\w.$]+):[ \t]+// @.*?\n(.*?)^\s*\.size\s', asm, re.M | re.S):
        kod = ' '.join(re.sub(r'//.*', '', govde).split())
        veri[ad] = re.sub(r'\.L(BB|JTI|func_end)\d+', r'.L\1', kod)
    if not set(ISLER).issubset(veri):
        raise ValueError('Eksik işlev')
    return veri


def dene(d, td):
    veri, exe = {}, {}
    (td/'kos.o').write_bytes((d/'kos.o').read_bytes())
    for k in 'TK':
        asm = oku(d/(k+'.s'))
        veri[k] = govdeler(asm)
        # İki kolda da her yordam aynı sayfa ofsetinden başlasın. Bu
        # yerleşim yalnız kontrol deneyine ait, asıl ligde kullanılmaz.
        s = td/(k+'.s')
        yaz(s, re.sub(r'^(\s*\.type\s+[\w.$]+,@function)$', r'\1\n\t.p2align 12', asm, flags=re.M))
        exe[k] = bagla(td, k, s)
        adres = {x.split()[-1]: int(x.split()[0], 16)
                 for x in kos('nm', '-n', exe[k]).splitlines() if len(x.split()) == 3}
        if any(adres[ad] % 4096 for ad in ISLER):
            raise ValueError('Hizalama uygulanmadı')
    t, y = veri.values()
    fark = {ad for ad in t.keys() | y.keys() if t.get(ad) != y.get(ad)}
    print('Farklı gövdeler', sorted(fark), file=sys.stderr)
    print('iş', 'boy', 'T_ns', 'K_ns', 'K/T', sep='\t')
    for ad in ISLER:
        for b in range(3):
            sure = {'T': [], 'K': []}
            cikti = set()
            for i in range(8):
                for k in ('TK' if i%2 else 'KT'):
                    n, karma, ns, _, _ = calistir(exe[k], ad, b, 81, d/f'{ad}{b}.bin')
                    sure[k].append(ns)
                    cikti.add((n, karma))
            if len(cikti) != 1:
                raise ValueError(ad)
            t, y = map(min, sure.values())
            print(ad, b, t, y, f'{y/t:.4f}', sep='\t', flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='konum276-') as td:
        dene(Path(sys.argv[1]), Path(td))
