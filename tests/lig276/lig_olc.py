"""Lig265'in üç kolunu yedi kez dönüşümlü ölç. Saat dışında ARM64 sayacı."""
import csv
import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lig217'))
from lig import ISLER, calistir, hazirla, kaynak, kos, yaz
from olc import oran, tablo


def olc(d, kollar, isler):
    # İlk seri aynı zamanda diğer seriler için çıktı ve komut sayısı verir.
    buf = io.StringIO()
    with redirect_stdout(buf):
        tablo(d, kollar, isler, tur=81)
    satirlar = list(csv.DictReader(io.StringIO(buf.getvalue()), delimiter='\t'))
    cikti = csv.DictWriter(sys.stdout, list(satirlar[0]), delimiter='\t', lineterminator='\n')
    cikti.writeheader()
    for i, r in enumerate(satirlar):
        for t in range(1, 7):
            sira = list(kollar)
            if t%2:
                sira.reverse()
            j = (i+t//2)%len(sira)
            for k in sira[j:]+sira[:j]:
                n, h, ns, kb, _ = calistir(d/k, r['iş'], int(r['boy']), 81)
                if (str(n), h) != (r['n'], r['karma']):
                    raise ValueError((k, r))
                if ns < int(r[k+'_ns']):
                    r[k+'_ns'], r[k+'_KiB'] = ns, kb
        for k in list(kollar)[1:]:
            for a in ('ns', 'KiB'):
                r['K/'+k+'_'+a] = oran(int(r['K_'+a]), int(r[k+'_'+a]))
        cikti.writerow(r)
        sys.stdout.flush()


def lig(taban, yeni):
    d = Path(tempfile.mkdtemp(dir='build', prefix='lig276-'))
    hazirla(d)
    f = d/'lig.kem'
    yaz(f, kaynak())
    kollar = {}
    for k, arac in [('K', yeni), ('T', taban)]:
        kos(arac, '--check', f)
        kollar[k] = d/(k+'.ll')
        yaz(kollar[k], kos(arac, '--llvm', f))
    kollar['C'] = None
    olc(d, kollar, ISLER)


if __name__ == '__main__':
    lig(*sys.argv[1:])
