"""Derleyicinin yazdığı `declare`ler ile C çalışma zamanının imzaları aynı mı?

LLVM uyuşmayan imzayı sessizce kabul eder (D-295): `yetki_olustur` yapıyı değerle döndüren C işlevine sonuç işaretçisi
geçiriyordu, program çalışıyor ama yetki yuvası boş kalıyordu. İki taraf da konak hedefinin IR'ından okunur.
Tek izin: C `int` (i32) dönen 0/1 sorgusu IR'da i1 olarak okunur."""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

KAYNAK = ('runtime/kdl_runtime.c', 'runtime/kdl_runtime_mmio.c', 'runtime/kdl_yetki_bare.c')
NITELIK = re.compile(r'\b(?:align \d+|(?:byval|sret|dereferenceable|captures|range|memory)\([^()]*(?:\([^()]*\))?[^()]*\)'
                     r'|dso_local|hidden|internal|weak|noundef|zeroext|signext|noalias|nonnull|nocapture|readonly|writeonly)')


def tip(s):
    s = re.sub(r'%[\w.]+\s*$', '', NITELIK.sub('', s).strip())
    return ' '.join(s.split())


def bol(s):
    """Virgülden ayır; `{ i64, i64 }` ve `[2 x i64]` bölünmez."""
    oge, derin, sonuc = '', 0, []
    for c in s:
        derin += (c in '([{<')-(c in ')]}>')
        if c == ',' and not derin:
            sonuc.append(oge)
            oge = ''
        else:
            oge += c
    return [tip(x) for x in [*sonuc, oge] if x.strip()]


def imzalar(ir, sozcuk):
    sonuc = {}
    for s in re.findall(rf'^{sozcuk} (.*)$', ir, re.M):
        m = re.match(r'(.*?)@([\w.]+)\((.*)$', s)
        derin, son = 1, 0
        for son, c in enumerate(m[3]):
            derin += (c == '(')-(c == ')')
            if not derin:
                break
        sonuc[m[2]] = (tip(m[1]), bol(m[3][:son]))
    return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', required=True)
    p.add_argument('--cc', default='clang')
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir='build', prefix='abi-') as w:
        k = Path(w)/'bos.kem'
        k.write_text('işlev main() -> tam32 { ver 0; }\n', encoding='utf-8')
        kem = imzalar(subprocess.run([str(Path(a.derleyici).resolve()), '--llvm', str(k)], check=True,
                                     capture_output=True).stdout.decode('utf-8'), 'declare')
        ortak = kirmizi = 0
        for kaynak in KAYNAK:
            ll = Path(w)/'c.ll'
            subprocess.run([a.cc, '-std=c11', '-w', '-O0', '-S', '-emit-llvm', kaynak, '-o', str(ll)], check=True)
            c = imzalar(ll.read_text(encoding='utf-8', errors='replace'), 'define')
            for ad in sorted(set(kem) & set(c)):
                ortak += 1
                if kem[ad] != c[ad] and not (kem[ad][0] == 'i1' and c[ad][0] == 'i32' and kem[ad][1] == c[ad][1]):
                    kirmizi += 1
                    print(f'✗ {ad}: derleyici {kem[ad]}, {kaynak} {c[ad]}')
    print(f'=== abi: {ortak-kirmizi}/{ortak} imza aynı ({len(kem)} bildirim) ===')
    return 1 if kirmizi or ortak < 100 else 0


if __name__ == '__main__':
    sys.exit(main())
