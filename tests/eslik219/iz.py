"""Kuralı program başına bir kez say. Kapıyı sınamak ile hızlı kola girmek ayrıdır."""
from collections import Counter
import re
import subprocess as sp

from dene import KOK, RUNTIME, cc, tablo, yaz
from hedef import KURALLAR

GOVDE = re.compile(r'^define i64 @ornek(\d+)\(.*?^}', re.M | re.S)
# İşaretin konacağı komutlar phi dizisinin dışında, hızlı yolun içindedir.
IZ = {
    'serit': r'%sr\d+\.v = add <\d+ x i32>',
    'maske': r'= (?:or|and) <4 x i1>',
    'tur': r'call void @kdl\.tur\(',
    'kalan': r'= and i64 %kl\d+\.0,',
    'secim': r'= select i1 %\S+, i32 %\S+, i32 %\S+\n  store i32 ',
    'ilerle': r'= load i32, ptr %\S+, !tbaa ',
    'kopya': r'= load <4 x i64>',
    'uyum': r'= call i64 @llvm\.cttz\.i64',
    'adim': r'= load (i32|i64), ptr \S+\n  \S+ = zext i1 \S+ to \1\n  \S+ = (?:add|sub) \1 ',
}
ONKOSUL = {
    'ilerle': r'icmp slt i64 \S+, 2147483\d{3}$',
    'maske': r'shufflevector <8 x i1>',
    'kalan': r'%kl\d+\.0 = phi i64',
    'serit': r'%sr\d+\.i = phi i32',
    'tur': r'call ptr @kdl_bolge_isaretle',
}


def isaretle(ir, ps):
    gorulen = set()
    izler = set()

    def govde(m):
        no = int(m[1])
        if no in gorulen:
            raise ValueError(('çift işlev', no))
        gorulen.add(no)
        kod = m[0]
        ekler = []
        for ad, desen in IZ.items():
            if ad in ONKOSUL and not re.search(ONKOSUL[ad], kod, re.M):
                continue
            for iz in re.finditer(desen, kod):
                izler.add((no, ad))
                bas = kod.rindex('\n', 0, iz.start()) + 1
                ekler.append((bas, f'  call void @iz219(i32 {no}, i32 {KURALLAR.index(ad)})\n'))
        for bas, ek in sorted(ekler, reverse=True):
            kod = kod[:bas] + ek + kod[bas:]
        return kod

    sonuc = GOVDE.sub(govde, ir)
    if not ps or len(ps) != len(gorulen) or gorulen != {p.no for p in ps}:
        raise ValueError(('işlev sayısı', len(gorulen), len(ps)))
    return izler, sonuc + '\ndeclare void @iz219(i32, i32)\n'


def canli(d, ir, ps):
    izler, sayacli = isaretle(ir, ps)
    if not izler:
        return set()
    yaz(d/'iz.ll', sayacli)
    yaz(d/'iz.c', tablo(ps) + '''
void iz219(int no, int kural) {
    fprintf(stderr, "%d %d\\n", no, kural);
}
''')
    exe = d/'iz'
    cc('-O0', d/'iz.ll', '-Iruntime', '-I', KOK, d/'iz.c', RUNTIME, '-lm', '-o', exe)
    p = sp.run([exe], capture_output=True, check=True, timeout=10)
    if len(p.stdout.splitlines()) != sum(not q.panik for q in ps):
        raise ValueError('Eksik sayaçlı koşum')
    canli_iz = set()
    for satir in p.stderr.splitlines():
        no, k = map(int, satir.split())
        canli_iz.add((no, KURALLAR[k]))
    if not canli_iz <= izler:
        raise ValueError(canli_iz - izler)
    return canli_iz


def say(izler):
    return Counter(ad for _, ad in izler)


def gerekli(ps, izler):
    eksik = {(p.no, p.kural) for p in ps if p.kural} - izler
    if eksik or set(KURALLAR) - say(izler).keys():
        raise ValueError(('ölçülmeyen kural', sorted(eksik), say(izler)))
