"""Düzenli ifade kâhini (H3, D-1322): rastgele desenleri kaba kuvvetle eşleyip `stdlib/regex.kem` ile karşılaştırır.

Kâhin bütün bitişleri küme olarak hesaplar; motorla ortak kodu yoktur. Yakalama grupları burada sorulmaz
(`test/stdlib/test_regex.kem`). python3 -B -X utf8 tools/derleme/regex_kahin.py [--tohum N] [--sayi N]
"""
import argparse
import random
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

A = 'abcş€'
R = random.Random()


def ag(d):
    k=R.random()
    if d==0 or k<.35:
        return R.choice([('k',R.choice(A))]*5+[('n',)]+[('s',R.random()<.3,R.sample(A,R.randint(1,3)))]*2+[('^',),('$',)]*(R.random()<.3))
    if k<.6: return ('+',[ag(d-1) for _ in range(R.randint(1,3))])
    if k<.75: return ('|',[ag(d-1) for _ in range(R.randint(2,3))])
    if k<.95: return (R.choice('*P?'),ag(d-1))
    n=R.randint(0,2); return ('{',n,R.choice([n,n+1,n+2,None]),ag(d-1))
def yz(t,ust=0):
    o=t[0]
    if o=='k': return t[1]
    if o=='n': return '.'
    if o in '^$': return o
    if o=='s': return '['+('^' if t[1] else '')+''.join(t[2])+']'
    if o=='+':
        return '('+''.join(yz(x) for x in t[1])+')'
    if o=='|': return '('+'|'.join(yz(x) for x in t[1])+')'
    if o=='{':
        a=t[3]; g=yz(a); g=g if a[0] in'kns+|' else '('+g+')'
        return g+'{%d%s}'%(t[1],'' if t[2]==t[1] else ',' if t[2] is None else ',%d'%t[2])
    a=t[1]; g=yz(a); g=g if a[0] in'kns+|' else '('+g+')'
    return g+{'*':'*','P':'+','?':'?'}[o]
def son(t,s,i,m):
    k=(id(t),i)
    if k in m: return m[k]
    o=t[0]; n=len(s)
    if o=='k': r={i+1} if i<n and s[i]==t[1] else set()
    elif o=='n': r={i+1} if i<n else set()
    elif o=='s': r={i+1} if i<n and (s[i] in t[2])!=t[1] else set()
    elif o=='^': r={i} if i==0 else set()
    elif o=='$': r={i} if i==n else set()
    elif o=='+':
        r={i}
        for x in t[1]: r=set().union(*[son(x,s,j,m) for j in r]) if r else r
    elif o=='|': r=set().union(*[son(x,s,i,m) for x in t[1]])
    elif o=='?': r={i}|son(t[1],s,i,m)
    else:
        a=t[1] if o in'*P' else t[3]; lo=0 if o=='*' else 1 if o=='P' else t[1]; hi=None if o in'*P' else t[2]
        r=set(); g={i}
        if lo==0: r|=g
        c=0; gor=set()
        while g and (hi is None or c<hi):
            g=set().union(*[son(a,s,j,m) for j in g]); c+=1
            if c>=lo:
                r|=g
                if hi is None:
                    g-=gor; gor|=g
    m[k]=r; return r


def bekle(t, s):
    """(tam eşleşir mi, bütün eşleşmeler [bayt başı, bayt boyu], değiştirilmiş metin)"""
    m, n, bo = {}, len(s), [0]
    for c in s:
        bo.append(bo[-1] + len(c.encode()))
    i, hepsi, cik, p = 0, [], '', 0
    while i <= n:
        for b in range(i, n + 1):
            r = son(t, s, b, m)
            if r:
                break
        else:
            break
        e = max(r)
        hepsi += [bo[b], bo[e] - bo[b]]
        cik += s[p:b] + '<é>'
        p = e
        i = e if e > b else e + 1
    r0 = son(t, s, 0, m)
    return bool(r0) and max(r0) == n, hepsi, cik + s[p:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tohum', type=int, default=1)
    ap.add_argument('--sayi', type=int, default=6000)
    a = ap.parse_args()
    R.seed(a.tohum)
    ornek = []
    for _ in range(a.sayi):
        t = ag(R.randint(1, 4))
        s = ''.join(R.choice(A) for _ in range(R.randint(1, 12)))
        ornek.append((yz(t), s, bekle(t, s)))
    with TemporaryDirectory(prefix='kemgu-regex-') as d:
        d = Path(d)
        (d/'girdi').write_text(''.join(f'{p}\n{s}\n' for p, s, _ in ornek), encoding='utf-8')
        kemgu = next(k for k in (Path('build/kemgu'), Path('build/kemgu.exe')) if k.exists())
        (d/'kosucu.kem').write_bytes(Path('test/regex_kahin/kosucu.kem.in').read_bytes())
        with (d/'k.ll').open('wb') as f:
            subprocess.run([kemgu, '--llvm', d/'kosucu.kem'], stdout=f, check=True)
        subprocess.run(['clang', '-w', '-O1', '-x', 'ir', d/'k.ll', '-x', 'none', 'runtime/kdl_runtime.c', '-lm',
                        '-lpthread', '-o', d/'k.exe'], check=True)
        r = subprocess.run([d/'k.exe', d/'girdi'], stdout=subprocess.PIPE, timeout=300)
    if r.returncode:
        sys.exit(f'regex_kahin: koşucu rc={r.returncode}')
    bloklar = r.stdout.decode().replace('\r\n', '\n').split('~~\n')[:-1]
    kotu = len(ornek) != len(bloklar)
    for (p, s, (tam, hepsi, cik)), b in zip(ornek, bloklar):
        k = b.split('\n')[:-1]
        x = [y.split() for y in ' '.join(z.strip() for z in k[:-1]).split('|')]
        ilk = [str(v) for v in hepsi[:2]] or ['yok']
        if x[0] != ['T' if tam else '-', *ilk] or x[1] != [str(v) for v in hepsi] or k[-1] != cik:
            kotu = True
            print(f'FARK desen={p!r} metin={s!r}\n  beklenen {tam} {hepsi} {cik!r}\n  çıkan    {k}')
            break
    if kotu:
        sys.exit(f'regex_kahin: KIRMIZI ({len(bloklar)}/{len(ornek)} blok)')
    print(f'regex_kahin: {len(ornek)} desen kâhinle aynı (tohum {a.tohum})')


if __name__ == '__main__':
    main()
