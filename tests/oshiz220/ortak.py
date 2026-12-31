"""Konakta derlenen fikstür: build/kemgu ve build/codegen, sağlam gövde ve bozmalar."""
from pathlib import Path
import shutil
import subprocess

D = Path(__file__).parent
KOK = Path.cwd()


def derle(w, kaynak, ad, derleyici='kemgu'):
    ir = w/(ad+'.ll')
    with ir.open('wb') as f:
        subprocess.run([KOK/'build'/derleyici, '--llvm', *(['--tahliye'] if derleyici == 'kemgu' else []), kaynak],
                       cwd=w, stdout=f, check=True, timeout=300)
    p = w/ad
    subprocess.run(['clang', '-O2', '-Wno-override-module', '-x', 'ir', ir, '-x', 'none',
                    KOK/'build/kdl_runtime.o', '-lm', '-o', p], check=True)
    return p


def kos(p, *arg, sure=120):
    return subprocess.run([p, *arg], timeout=sure, capture_output=True).returncode


def kes(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def fikstur(w, ad, bozmalar, kaynak=None, uclar=()):
    """bozmalar: (sürücü dosyası ya da None, eski, yeni, beklenen kodlar). None: `kaynak`ın içi.

    kaynak: fikstürün önüne konan gerçek çekirdek metni. uclar: panik beklenen argümanlar."""
    w.mkdir(exist_ok=True)
    shutil.copytree('drivers', w/'drivers')
    ek = (D/(ad+'.kem.in')).read_text(encoding='utf-8')
    hedef = w/(ad+'.kem')
    hedef.write_text((kaynak or '')+ek, encoding='utf-8', newline='')
    for d in ('kemgu', 'codegen'):
        p = derle(w, hedef.name, ad+'-'+d, d)
        assert kos(p) == 0, (ad, d, kos(p))
        for u in uclar:
            r = kos(p, u)
            assert r not in (0, 12), (ad, d, u, r)
    print('OSHIZ220', ad, 'iki derleyicide yeşil', flush=True)
    for dosya, eski, yeni, kod in bozmalar:
        p = w/'drivers'/dosya if dosya else hedef
        s = p.read_text(encoding='utf-8')
        assert (s if dosya else kaynak).count(eski) == 1, (dosya, eski, s.count(eski))
        p.write_text(s.replace(eski, yeni, 1), encoding='utf-8', newline='')
        r = kos(derle(w, hedef.name, 'boz'))
        assert r in kod, (eski, r)
        print('OSHIZ220 RED', ad, r, eski.strip().split('\n')[0][:60], flush=True)
        p.write_text(s, encoding='utf-8', newline='')
