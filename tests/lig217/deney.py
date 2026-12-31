"""Yalnız doğrulanmış lig girdilerinde varsayım deneyi. Ürün IR'ı değişmez."""
from pathlib import Path
import argparse
import re
import tempfile
from lig import ISLER, hazirla, kem, oku, yaz
from olc import tablo


def ayrik(ir, sabit=False):
    # Başlıktan doğrudan elde edilen adreslere, kök dizi başına bir kapsam.
    # Önkoşul: beş argümanın veri aralıkları ayrık, hiçbiri büyümüyor.
    def islev(m):
        if m[1] not in ISLER:
            return m[0]
        kok = {}
        def etiket(s):
            if v := re.search(r'store ptr %a([0-4]), ptr (%\d+)$', s):
                kok[v[2]] = int(v[1])
            if v := re.search(r'(%\d+) = (?:load ptr, ptr |call ptr @kdl.veri\(ptr |getelementptr \w+, ptr )(%\d+)', s):
                if v[2] in kok:
                    kok[v[1]] = kok[v[2]]
            if v := re.search(r', ptr (%\d+), !tbaa !904$', s):
                if v[1] in kok:
                    k = kok[v[1]]
                    if sabit:
                        if k in (0, 1) and ' = load ' in s:
                            return s+', !invariant.load !914'
                        return s
                    return s+f', !alias.scope !{922+k}, !noalias !{927+k}'
            return s
        return '\n'.join(etiket(s) for s in m[0].splitlines())
    ir = re.sub(r'^define i32 @(\w+)\([^\n]*\{\n.*?^}', islev, ir, flags=re.S | re.M)
    if sabit:
        if '!invariant.load !914' not in ir:
            raise ValueError('Sabit girdi izi')
        return ir+'\n!914 = !{}\n'
    if '!alias.scope !' not in ir or '!916 =' in ir:
        raise ValueError('Ayrıklık izi')
    ir += '\n!916 = distinct !{!916}\n'
    for k in range(5):
        diger = ', '.join('!'+str(j+917) for j in range(5) if j != k)
        ir += f'!{917+k} = distinct !{{!{917+k}, !916}}\n'
        ir += f'!{922+k} = !{{!{917+k}}}\n!{927+k} = !{{{diger}}}\n'
    return ir


def kirp(ir):
    # Art arda gelen sabit üst ve alt kırpmayı min(max(x, alt), üst) yap.
    desen = (r'  store i32 (%\d+), ptr (%\d+)\n'
             r'  (%\d+) = load i32, ptr \2\n'
             r'  (%\d+) = icmp sgt i32 \3, (\d+)\n'
             r'  %\d+ = zext i1 \4 to i32\n'
             r'  br i1 \4, label %(bb\d+), label %(bb\d+)\n'
             r'\6:\n  store i32 \5, ptr \2\n  br label %\7\n'
             r'\7:\n  (%\d+) = load i32, ptr \2\n'
             r'  (%\d+) = sub i32 0, (\d+)\n'
             r'  (%\d+) = icmp slt i32 \8, \9\n'
             r'  %\d+ = zext i1 \11 to i32\n'
             r'  br i1 \11, label %(bb\d+), label %(bb\d+)\n'
             r'\12:\n  (%\d+) = sub i32 0, \10\n'
             r'  store i32 \14, ptr \2\n  br label %\13\n\13:')
    def uygula(m):
        yeni = f"""  %alt{m[6]} = call i32 @llvm.smax.i32(i32 {m[1]}, i32 -{m[10]})
  %ust{m[6]} = call i32 @llvm.smin.i32(i32 %alt{m[6]}, i32 {m[5]})
  store i32 %ust{m[6]}, ptr {m[2]}"""
        return yeni+'\n'+m[0].split('\n', 1)[1].replace(
            'br i1 '+m[4]+',', 'br i1 false,').replace('br i1 '+m[11]+',', 'br i1 false,')
    ir, adet = re.subn(desen, uygula, ir)
    if not adet:
        raise ValueError('Kırpma çifti yok')
    return ir+'\ndeclare i32 @llvm.smin.i32(i32,i32)\ndeclare i32 @llvm.smax.i32(i32,i32)\n'


def duzelt(ir, k):
    # Bu örneklerde işaretli aritmetik taşmıyor. Kaydırmalara bayrak ekleme.
    # Bölme ve kalan girdileri, ses karıştırmadaki işaretli /4 dışında pozitif veya sıfır.
    kurallar = {
        'S': (r'br i1 %u, label %ic, label %dis, !prof !905', 'br label %ic'),
        'G': (r'br i1 %k, label %hiz, label %genel, !prof !905', 'br label %hiz'),
        'V': (r'ret i1 %k$', 'ret i1 true'),
        'Z': (r'(?<!store )ptr (%a\d)(?=[,)])', r'ptr nonnull \1'),
        'D': (r' = add i32 (%\d+), 1$', r' = add nsw i32 \1, 1'),
        'E': (r' = sub i32 (%\d+), 1$', r' = sub nsw i32 \1, 1'),
        'B': (r'%x = zext i32 %i to i64', r'%x = sext i32 %i to i64'),
        'T': (r' = (add|mul|sub) i32 ', r' = \1 nsw i32 '),
        'U': (r' = s(div|rem) i32 (%\d+), (?!4$)', r' = u\1 i32 \2, '),
        'H': (r'(load (?:i32|ptr), ptr %\w+, !tbaa !903)$', r'\1, !invariant.load !915'),
        'I': (r'(@kdl\.(?:al|yaz)k?\.i\d+\(.*?\)) inlinehint \{', r'\1 alwaysinline {'),
        'F': (r'^(define void @\w+\(.*?\)) \{', r'\1 alwaysinline {'),
    }
    if k == 'M':
        return kirp(ir)
    if k in ('R', 'W'):
        isim = 'al' if k == 'R' else 'yaz'
        ir, adet = re.subn(r'^define internal [^@\n]+@kdl\.'+isim+r'k?\.i\d+\([^\n]+\{\n.*?^}',
                           lambda m: duzelt(m[0], 'S'), ir, flags=re.S | re.M)
        if not adet:
            raise ValueError(k)
        return ir
    if k in ('A', 'Y'):
        return ayrik(ir, k == 'Y')
    ir, adet = re.subn(*kurallar[k], ir, flags=re.M)
    if not adet:
        raise ValueError('Boş dönüşüm '+k)
    if k == 'H':
        ir += '\n!915 = !{}\n'
    return ir


def uret(d, kollar):
    ll = kem(d)
    kaynaklar = {'K': ll}
    for kol in kollar:
        s = oku(ll)
        for k in kol:
            s = duzelt(s, k)
        kaynaklar[kol] = d/(kol+'.ll')
        yaz(kaynaklar[kol], s)
    return kaynaklar


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--isler', nargs='+', choices=ISLER, default=ISLER)
    p.add_argument('--kollar', nargs='+', default='S G H T A U I F SGHTAUIF'.split())
    p.add_argument('--boy', nargs='+', type=int, choices=range(3), default=[0, 1, 2])
    p.add_argument('--tur', type=int, default=11)
    a = p.parse_args()
    d = Path(tempfile.mkdtemp(dir='build', prefix='deney217-'))
    hazirla(d, a.boy, a.isler)
    tablo(d, uret(d, a.kollar), a.isler, a.boy, a.tur)
