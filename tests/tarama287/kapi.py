"""Çıktı eşliği, yerinde denetim ve iki hedefte yük başına komut tavanı."""
from pathlib import Path
import re
import sys
import tempfile
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dokum import govde, tur, yukler
from olc import ISLER, KOK, RT, derle, kos, oku, uret, yaz

# Clang 18.1.3 -O2. python3 -B tests/tarama287/kapi.py build/kemgu
# En çok yük içeren tam turdaki (yük, komut) çiftleri. Sıra ISLER ve tarama.
TAVAN = {
    'aarch64': [(1, 12), (1, 14), (1, 12), (1, 13), (1, 13), (1, 11)],
    'x86_64': [(2, 30), (1, 16), (1, 18), (1, 16), (2, 27), (1, 13)],
}
DAL = 'br i1 %k, label %oku, label %yavas'
IPUCU = ', !prof !905'


def asim(irler):
    hatalar = []
    for hedef, sinirlar in TAVAN.items():
        a, b = (derle(hedef, ir) for ir in irler)
        olcu = []
        for ad, (y, n) in zip(ISLER+['tarama'], sinirlar, strict=True):
            g = govde(b, 'main') if ad == 'tarama' else govde(a, ad+'287')
            iz = tur(g, hedef == 'x86_64')
            yuk = yukler(iz, hedef == 'x86_64')
            olcu.append((yuk, len(iz)))
            if yuk != y or len(iz) > n:
                hatalar.append((hedef, ad, yuk, len(iz)))
        print(hedef, olcu, flush=True)
    return hatalar


def islev(ir, ad):
    return ir.split('@'+ad+'(', 1)[1].split('\n}', 1)[0]


def yapi(ir):
    if re.search(r'\b(nsw|nuw)\b', ir):
        raise ValueError('Taşma varsayımı')
    a = ir.split('define internal i8 @kdl.bayt_g(', 1)[1].split('\n}', 1)[0]
    b = ir.split('define internal i8 @kdl.bayt_tara(', 1)[1].split('\n}', 1)[0]
    if (b.count(DAL+IPUCU) != 1 or b.replace(DAL+IPUCU, DAL) != a
            or '!"branch_weights", i32 2000, i32 1' not in ir):
        raise ValueError('Yardımcıların tek farkı dal ağırlığı olmalı')
    for iz in ('icmp ult i32 %i, %v', DAL, 'load i8, ptr %a', 'icmp sge i32 %u, 0',
               'br i1 %uk, label %sifir, label %ara', 'ret i8 0', '@kdl.bayt_ilerle('):
        if a.count(iz) != 1:
            raise ValueError(iz)
    if 'br i1 %e, label %dur, label %yaz\ndur:\n  call void @llvm.trap()' not in ir:
        raise ValueError('Boy denetimi')


def kapi(d, arac):
    irler = uret(d, arac)
    for ir in irler:
        yapi(ir)
    ikiz = kos(arac, '--llvm', KOK/'ikiz.kem.in')
    yapi(ikiz)
    for ad in ISLER:
        if islev(irler[0], ad+'287').count('call i8 @kdl.bayt_tara(') != 1:
            raise ValueError(ad)
    for ad, yol in [('tek', 'g'), ('duz', 'g'), ('gec', 'tara')]:
        if '@kdl.bayt_'+yol+'(' not in islev(ikiz, ad+'287'):
            raise ValueError(ad)
    for hedef in ('arm64', 'x86_64-none'):
        if 'kdl.bayt_tara' in kos(arac, '--llvm', '--mimari', hedef, KOK/'ornek.kem.in'):
            raise ValueError(hedef)
    for ek in ('gerçekzamanlı işlev rt287() -> tam32 { ver 0; }',
               'işlev giz287(x: sabitsüre<tam32>) -> sabitsüre<tam32> { ver x; }'):
        f = yaz(d/'kapali.kem', oku(KOK/'ornek.kem.in')+ek+'\n')
        if 'kdl.bayt_tara' in kos(arac, '--llvm', f):
            raise ValueError(ek)
    for kip in ('-O0', '-O2', '-O3'):
        for i, (ir, c) in enumerate([(irler[0], ['karsilik.c', 'kahin.c']), (ikiz, ['ikiz.c']),
                                      (irler[1], [])]):
            exe = d/f'kos{i}'
            exe.unlink(missing_ok=True)
            kos('clang', kip, yaz(d/'is.ll', ir), *(KOK/f for f in c), RT, '-lm', '-o', exe)
            cevap = kos(exe, *(['3500', '24'] if i == 2 else []))
            if (i == 0 and len(cevap.splitlines()) != 5) or (i == 2 and cevap != '12751000\n'):
                raise ValueError((i, kip, cevap))
    fazla = asim(irler)
    if fazla:
        raise ValueError(('Komut tavanı', fazla))
    # Bozma geçerli LLVM üretmeli. Yalnız yerleşim farkını ölç.
    boz = [ir.replace(DAL+IPUCU, DAL) for ir in irler]
    kirmizi = asim(boz)
    if not all(any(r[:2] == (h, 'tarama') for r in kirmizi) for h in TAVAN):
        raise ValueError(('Bozma kaçtı', kirmizi))
    print('KIRMIZI', kirmizi)


if __name__ == '__main__':
    bas = monotonic()
    with tempfile.TemporaryDirectory(dir='build', prefix='tarama287-') as td:
        kapi(Path(td), sys.argv[1])
    print(f'TARAMA287 OK 12 tavan, 3 × 61445 eşlik, 3 ikiz, 4 kapalı kip, {monotonic()-bas:.2f} sn')
