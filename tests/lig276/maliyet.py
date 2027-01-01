"""Aynı kaynak üstünde üretim ve bağlama süresi. Tek çekirdekte, sinirli.sh ile."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lig217'))
from lig import BAYRAK, CPU, hazirla, kaynak, yaz


def olc(d, ikililer):
    hazirla(d, isler=[])
    lig = d/'lig.kem'
    yaz(lig, kaynak())
    kod = d/'lig.ll'
    exe = d/'lig'
    print('aşama', 'kol', 'en_az_ns', 'bayt', 'metin_bayt', sep='\t')
    for asama, hedef, kaynaklar in [
        ('lig_llvm', kod, [lig]),
        ('lig_ikili', exe, []),
        ('derleyici_llvm', d/'der.ll', ['--tahliye', 'selfhost/codegen.kem']),
    ]:
        sure = {k: [] for k in ikililer}
        boy = {}
        for i in range(8):
            for k in (reversed(ikililer) if i%2 else ikililer):
                komut = [ikililer[k], '--llvm', *kaynaklar]
                if hedef == exe:
                    kod.write_bytes((d/(k+'.ll')).read_bytes())
                    komut = ['clang', *BAYRAK, kod, d/'kos.o', 'build/kdl_runtime.o', '-lm', '-o', exe]
                hedef.unlink(missing_ok=True)
                bas = perf_counter_ns()
                p = sp.run(['taskset', '-c', str(CPU), *komut], check=True, stdout=sp.PIPE, timeout=60)
                zaman = perf_counter_ns()-bas
                if hedef != exe:
                    hedef.write_bytes(p.stdout)
                if hedef == kod:
                    (d/(k+'.ll')).write_bytes(p.stdout)
                metin = 0
                if hedef == exe:
                    metin = int(sp.check_output(['size', hedef]).splitlines()[1].split()[0])
                veri = (hedef.stat().st_size, metin)
                if not veri[0] or boy.setdefault(k, veri) != veri:
                    raise ValueError((asama, k, veri))
                if i:
                    sure[k].append(zaman)
        for k in ikililer:
            print(asama, k, min(sure[k]), *boy[k], sep='\t', flush=True)
    for k, f in ikililer.items():
        print('derleyici_ikili', k, '-', f.stat().st_size,
              int(sp.check_output(['size', f]).splitlines()[1].split()[0]), sep='\t')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='maliyet276-') as td:
        olc(Path(td), {'T': Path(sys.argv[1]), 'K': Path(sys.argv[2])})
