"""Ek havuz. Yalnız geçici IR kopyalarında döngü ve kod yerleşimi deneyi."""
from pathlib import Path
import re
import sys
import tempfile

# İlk ve son tabloların en gerideki üçlülerinin birleşimi.
ISLER = ['seyrek', 'fft', 'sudoku', 'fark']


def ac(ir, adet):
    # Yalnız içteki geri kenar. İç ve dış döngülerin birlikte açılması
    # sayaçlı ARM64 kopyasında kısa dalların menzilini aşıyor.
    ek = []
    kod = []
    etiketler = {}
    son = -1
    for s in ir.splitlines():
        if s.startswith('define '):
            etiketler.clear()
        if s.endswith(':'):
            etiketler[s[:-1]] = len(kod)
        m = re.fullmatch(r'  br label %(bb\d+)', s)
        if m and m[1] in etiketler:
            ic = etiketler[m[1]] > son
            son = len(kod)
            if not ic:
                kod.append(s)
                continue
            no = 1000 + len(ek)
            s += f', !llvm.loop !{no}'
            ek.append(f'!{no} = distinct !{{!{no}, !999}}')
        kod.append(s)
    if not ek or '!999 =' in ir:
        raise ValueError('Geri kenar yok veya etiket çakıştı')
    ek.append(f'!999 = !{{!"llvm.loop.unroll.count", i32 {adet}}}')
    print('Geri kenar', len(ek)-1, file=sys.stderr)
    return '\n'.join(kod+ek)+'\n'


def yerlesim(ir, ek):
    # Kullanıcı işlevleri. İç yardımcıların dalları ve nitelikleri aynı.
    s, n = re.subn(r'^(define (?!internal )[^\n]*\)) \{$', r'\1 '+ek+' {', ir, flags=re.M)
    if not n:
        raise ValueError(ek)
    print(ek, n, file=sys.stderr)
    return s


def dene(ll, tur):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig217'))
    from lig import hazirla, oku, yaz
    from olc import tablo

    d = Path(tempfile.mkdtemp(dir='build', prefix='ek265-'))
    hazirla(d, isler=ISLER)
    ir = oku(ll)
    if tur == '2':
        deney = {'U2': ac(ir, 2), 'U4': ac(ir, 4)}
    elif tur == '3':
        deney = {'A': yerlesim(ir, 'align 64'), 'B': yerlesim(ir, 'optsize')}
    else:
        raise ValueError(tur)
    kollar = {'K': ll, 'C': None}
    for ad, s in deney.items():
        kollar[ad] = d / (ad + '.ll')
        yaz(kollar[ad], s)
    tablo(d, kollar, ISLER, tur=91)


if __name__ == '__main__':
    dene(Path(sys.argv[1]), sys.argv[2])
